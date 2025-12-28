import cv2
import numpy as np
from djitellopy import tello
import time

me = tello.Tello()
me.connect()
print(me.get_battery())

me.streamon()
me.takeoff()
me.send_rc_control(0,0,35,0)
time.sleep(2.2)

w, h = 360, 240
fbRange = [6200, 6800]
pid = [1.0, 1.0, 0]  # Change a sensitivity
pError = 0


def findFace(img):
    faceCascade = cv2.CascadeClassifier("Resources/haarcascade_frontalface_default.xml")
    imgGray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    faces = faceCascade.detectMultiScale(imgGray, 1.2, 8)

    myFaceListC = []
    myFaceListArea = []

    for (x, y, w, h) in faces:
        cv2.rectangle(img, (x, y), (x + w, y + h), (0, 0, 255), 2)
        cx = x + w // 2  # Centre x
        cy = y + h // 2  # Centre y
        area = w * h
        cv2.circle(img, (cx, cy), 5, (0, 255, 0), cv2.FILLED)
        myFaceListC.append([cx, cy])
        myFaceListArea.append(area)
    if len(myFaceListC) != 0:
        i = myFaceListArea.index(max(myFaceListArea))
        return img, [myFaceListC[i], myFaceListArea[i]]
    else:
        return img, [[0, 0], 0]


def trackFace(info, w, pid, pError):
    area = info[1]
    x, y = info[0]
    fb = 0

    error = x - w // 2  # Calculate a deviation
    speed = pid[0] * error + pid[1] * (error - pError)
    speed = int(np.clip(speed, -100, 100))

    area = info[1]
    if area > fbRange[0] and area < fbRange[1]:  # Green Zone - Tello will not move
        fb = 0
    if area > fbRange[1]:  # Red Zone - Tello will move if the face is too close
        fb = -20
    elif area < fbRange[0] and area != 0:  # Red Zone - Tello will move if the face is too far
        fb = 20
    if x == 0:
        speed = 0
        error = 0

    #print(speed, fb)

    me.send_rc_control(0, fb, 0, speed)

    return error


#cap = cv2.VideoCapture(0)  # The number depends on a camera connected to your computer for testing
while True:
    #_, img = cap.read()
    img = me.get_frame_read().frame
    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB) #Convert from BGR to RGB as the image has a strong blue tint
    img = cv2.resize(img, (w, h))
    img, info = findFace(img)
    pError = trackFace(info, w, pid, pError)
    print("Center", info[0], "Area", info[1])
    cv2.imshow("Output", img)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        me.land()
        break
