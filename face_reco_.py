"""Face_Aiman_v1 — Aiman Al-Fahad, original name and camera-port application."""
import sys
import tkinter as tk
from tkinter import messagebox

import cv2
import face_recognition
import numpy as np

from common import ASSETS, HOME, action, camera, cascade, frame, header, info

DATA = HOME / 'Face_Aiman_v1' / 'data'


def generate_dataset():
    name = t1.get().strip()
    if not name or not name.isprintable() or any(c in name for c in '<>:"/\\|?*') or name in ('.', '..'):
        raise ValueError('Enter a valid name.')
    target = DATA / (name + '.jpeg')
    if target.exists() and not messagebox.askyesno('Replace', 'Replace this person’s saved photo?'):
        return
    face_classifier = cascade()
    cap = camera(int(t2.get()))
    img_id = 0
    try:
        while True:
            img = frame(cap)
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            faces = face_classifier.detectMultiScale(gray, 1.3, 5)
            preview = img
            if len(faces) == 1:
                x, y, w, h = faces[0]
                face = cv2.resize(gray[y:y+h, x:x+w], (200, 200))
                preview = face.copy()
                img_id += 1
                cv2.putText(preview, str(img_id), (50, 50), cv2.FONT_HERSHEY_COMPLEX, 1, 255, 2)
            cv2.imshow('Cropped face', preview)
            key = cv2.waitKey(1)
            if key == 27:
                return
            if key == 13 or img_id == 10:
                break
    finally:
        cap.release()
        cv2.destroyAllWindows()
    if not img_id:
        raise ValueError('No face captured.')
    if not cv2.imwrite(str(target), face):
        raise ValueError('Could not save image.')
    messagebox.showinfo('Result', 'Generating dataset is completed.')


def findEncodings():
    encodeList, classNames = [], []
    for path in sorted(DATA.iterdir()):
        if path.suffix.lower() not in ('.jpg', '.jpeg', '.png'):
            continue
        img = cv2.imread(str(path))
        if img is None:
            continue
        encodings = face_recognition.face_encodings(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
        if len(encodings) == 1:
            encodeList.append(encodings[0])
            classNames.append(path.stem)
    if not encodeList:
        raise ValueError('Generate a dataset first. Each photo must contain one detectable face.')
    return encodeList, classNames


def detect_face():
    cam2 = int(t2.get())
    encodeListKnown, classNames = findEncodings()
    cap = camera(cam2)
    try:
        while True:
            img = frame(cap)
            imgS = cv2.resize(img, (0, 0), fx=0.25, fy=0.25)
            imgS = cv2.cvtColor(imgS, cv2.COLOR_BGR2RGB)
            facesCurFrame = face_recognition.face_locations(imgS)
            encodesCurFrame = face_recognition.face_encodings(imgS, facesCurFrame)
            for encodeFace, faceLoc in zip(encodesCurFrame, facesCurFrame):
                matches = face_recognition.compare_faces(encodeListKnown, encodeFace)
                faceDis = face_recognition.face_distance(encodeListKnown, encodeFace)
                matchIndex = np.argmin(faceDis)
                name = classNames[matchIndex].upper() if matches[matchIndex] else 'UNKNOWN'
                y1, x2, y2, x1 = [value * 4 for value in faceLoc]
                cv2.rectangle(img, (x1, y1), (x2, y2), (0, 255, 0), 2)
                cv2.rectangle(img, (x1, y2-35), (x2, y2), (0, 255, 0), cv2.FILLED)
                cv2.putText(img, name, (x1+6, y2-6), cv2.FONT_HERSHEY_COMPLEX, 1, (255,255,255), 2)
            cv2.imshow('FaceRecognation', img)
            if cv2.waitKey(1) == 27:
                break
    finally:
        cap.release()
        cv2.destroyAllWindows()


def NEW():
    info(window, 'FACE RECOGNATION SYSTEM\n\nEnter the name and camera port (0 or 1). '
         'Click Generate dataset, then Predict face. Press ESC to stop.\n\nAiman AL-FAHAD')


if __name__ == '__main__':
    DATA.mkdir(parents=True, exist_ok=True)
    window = tk.Tk()
    window.title('Face Recognition System')
    window.resizable(0, 0)
    if (ASSETS / '1.ico').is_file():
        window.iconbitmap(str(ASSETS / '1.ico'))
    header(window, '1.png', 108)
    canvas0 = tk.Canvas(window, width=300, height=118, bg='black')
    canvas0.place(x=205, y=1)
    canvas0.create_text(150, 60, text='Face Recognition system', fill='white', font=('Franklin Gothic Demi', 19))
    canvas1 = tk.Canvas(window, width=500, height=310, bg='black')
    canvas1.place(x=5, y=120)
    for label, y in [('Name', 5), ('port', 50)]:
        tk.Button(canvas1, text=label, width=9, font=('Franklin Gothic Demi', 15)).place(x=5, y=y)
    t1 = tk.Entry(canvas1, width=50, bd=5)
    t1.place(x=150, y=10, height=30)
    t2 = tk.Entry(canvas1, width=50, bd=5)
    t2.place(x=150, y=55, height=30)
    t2.insert(0, '0')
    for label, callback, y in [('Generate dataset', generate_dataset, 100), ('Predict face', detect_face, 170), ('informations', NEW, 240)]:
        tk.Button(canvas1, text=label, font=('Franklin Gothic Demi', 20), width=15,
                  bg='silver', fg='black', command=action(callback)).place(x=150, y=y)
    window.geometry('510x430')
    if '--smoke-test' in sys.argv:
        window.update()
        cascade()
        window.destroy()
    else:
        window.mainloop()
