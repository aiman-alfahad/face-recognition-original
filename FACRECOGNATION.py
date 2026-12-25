"""FACRECOGNATION — Aiman Al-Fahad, original MySQL and LBPH application."""
import os
import sys
import tkinter as tk
from contextlib import closing
from tkinter import messagebox

import cv2
import mysql.connector
import numpy as np
from PIL import Image, ImageTk

from common import ASSETS, HOME, action, camera, cascade, frame, header, info

FOLDER = HOME / 'FACE_RECOGNATION_APP'
DATA = FOLDER / 'data'
MODEL = FOLDER / 'classifier.xml'


def connect():
    return mysql.connector.connect(host=os.getenv('FACE_DB_HOST', 'localhost'),
        user=os.getenv('FACE_DB_USER', 'faceapp'), password=os.getenv('FACE_DB_PASSWORD', ''),
        database=os.getenv('FACE_DB_NAME', 'face_recognition'), connection_timeout=5)


def train_classifier():
    faces, ids = [], []
    for path in sorted(DATA.glob('user.*.*.jpg')):
        parts = path.name.split('.')
        if len(parts) != 4 or not parts[1].isdigit() or not parts[2].isdigit():
            continue
        img = cv2.imread(str(path), cv2.IMREAD_GRAYSCALE)
        if img is not None:
            faces.append(cv2.resize(img, (200, 200)))
            ids.append(int(parts[1]))
    if not faces:
        raise ValueError('Generate a dataset before training.')
    clf = cv2.face.LBPHFaceRecognizer_create()
    clf.train(faces, np.array(ids, dtype=np.int32))
    clf.write(str(MODEL))
    messagebox.showinfo('Result', 'Model training completed.')


def generate_dataset():
    name, age, address = (entry.get().strip() for entry in (t1, t2, t3))
    if not name or not address or not age.isdecimal() or not 0 <= int(age) <= 120:
        raise ValueError('Enter a name, age (0–120) and address.')
    face_classifier = cascade()
    cap = camera(0)
    faces = []
    try:
        while True:
            img = frame(cap)
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            boxes = face_classifier.detectMultiScale(gray, 1.3, 5)
            preview = img
            if len(boxes) == 1:
                x, y, w, h = boxes[0]
                face = cv2.resize(gray[y:y+h, x:x+w], (200, 200))
                faces.append(face)
                preview = face.copy()
                cv2.putText(preview, str(len(faces)), (50,50), cv2.FONT_HERSHEY_COMPLEX, 1, 255, 2)
            cv2.imshow('Cropped face', preview)
            key = cv2.waitKey(1)
            if key == 27:
                return
            if key == 13 or len(faces) == 200:
                break
    finally:
        cap.release()
        cv2.destroyAllWindows()
    if not faces:
        raise ValueError('No face captured.')
    with closing(connect()) as db, closing(db.cursor()) as cursor:
        cursor.execute('INSERT INTO my_table(name,age,address) VALUES (%s,%s,%s)', (name, int(age), address))
        user_id = cursor.lastrowid
        saved = []
        try:
            for index, face in enumerate(faces, 1):
                path = DATA / f'user.{user_id}.{index}.jpg'
                if path.exists():
                    raise ValueError('Existing dataset ID. Check your database and data folder.')
                saved.append(path)
                if not cv2.imwrite(str(path), face):
                    raise ValueError('Unable to save a sample.')
            db.commit()
        except Exception:
            db.rollback()
            for path in saved:
                path.unlink(missing_ok=True)
            raise
    messagebox.showinfo('Result', 'Generating dataset is completed. Click Training.')


def detect_face():
    if not MODEL.is_file():
        raise ValueError('Train the model first.')
    clf = cv2.face.LBPHFaceRecognizer_create()
    clf.read(str(MODEL))
    faceCascade = cascade()
    with closing(connect()) as db, closing(db.cursor()) as cursor:
        cursor.execute('SELECT id, name, age, address FROM my_table')
        users = {row[0]: row[1:] for row in cursor}
    video_capture = camera(0)
    try:
        while True:
            img = frame(video_capture)
            gray_img = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            for x, y, w, h in faceCascade.detectMultiScale(gray_img, 1.3, 6):
                face = cv2.resize(gray_img[y:y+h, x:x+w], (200, 200))
                user_id, pred = clf.predict(face)
                confidence = int(100 * (1-pred/300))
                text = 'UNKNOWN'
                if confidence > 70 and user_id in users:
                    name, age, address = users[user_id]
                    text = f'Name:{name} AGE:{age} Address:{address}'
                cv2.rectangle(img, (x,y), (x+w,y+h), (255,255,255), 2)
                cv2.putText(img, text, (x,max(20,y-5)), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255,255,255), 1, cv2.LINE_AA)
            cv2.imshow('face Detection', img)
            if cv2.waitKey(1) in (13, 27):
                break
    finally:
        video_capture.release()
        cv2.destroyAllWindows()


def NEW():
    info(window, 'FACE RECOGNATION SYSTEM\n\nVERSION 1.00\n\nEnter Name, Age and Address. '
         'Click Generate dataset, Training and Predict face from live video.\n\nAIMAN AL-FAHAD')


def db_action(callback):
    def run():
        try:
            callback()
        except mysql.connector.Error as error:
            messagebox.showerror('MySQL', str(error))
    return action(run)


if __name__ == '__main__':
    DATA.mkdir(parents=True, exist_ok=True)
    window = tk.Tk()
    window.title('Face Recognition system')
    window.resizable(0,0)
    header(window, 'log.png', 115)
    canvas0 = tk.Canvas(window, width=690, height=118, bg='lavender')
    canvas0.place(x=205, y=0)
    canvas0.create_text(300, 50, text='Face Recognition system', fill='black', font=('Algerian',30))
    canvas1 = tk.Canvas(window, width=550, height=250, bg='lavender')
    canvas1.place(x=5, y=120)
    fields = []
    for label, y in [('Name', 5), ('Age', 50), ('Address', 100)]:
        tk.Button(canvas1, text=label, width=8, font=('Algerian',15)).place(x=5, y=y)
        field = tk.Entry(canvas1, width=50, bd=5)
        field.place(x=150, y=y+5)
        fields.append(field)
    t1, t2, t3 = fields
    for label, callback, x in [('Training', train_classifier, 10), ('Generate dataset', generate_dataset, 175)]:
        tk.Button(canvas1, text=label, font=('Algerian',20), bg='silver', fg='black',
                  command=db_action(callback)).place(x=x,y=180)
    canvas2 = tk.Canvas(window, width=600, height=600, bg='lavender')
    canvas2.place(x=5, y=370)
    tk.Button(canvas2, text='Predict face from live video', font=('Algerian',20), width=27,
              bg='silver', fg='black', command=db_action(detect_face)).place(x=5, y=0)
    window.pictures = []
    for filename, x, y in [('f1.jpeg', 5, 430), ('mg3.png', 515, 120)]:
        if (ASSETS / filename).is_file():
            photo = ImageTk.PhotoImage(Image.open(ASSETS / filename))
            window.pictures.append(photo)
            tk.Button(window, image=photo).place(x=x, y=y)
    tk.Button(window, text='informations', width=22, height=3, font=('Algerian',20),
              bg='silver', fg='black', command=NEW).place(x=515, y=578)
    window.geometry('900x690')
    if '--smoke-test' in sys.argv:
        window.update()
        cascade()
        cv2.face.LBPHFaceRecognizer_create()
        window.destroy()
    else:
        window.mainloop()
