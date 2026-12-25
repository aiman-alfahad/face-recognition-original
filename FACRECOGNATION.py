"""FACRECOGNATION — Aiman Al-Fahad, original SQLite and LBPH application."""
import sqlite3
import sys
import tkinter as tk
from tkinter import ttk
from tkinter import messagebox

import cv2
import local_store as store
import numpy as np
from PIL import Image, ImageTk

from common import ASSETS, action, camera, cascade, frame, header, info

MODEL = store.MODEL


def train_classifier():
    faces, ids = [], []
    for key, image in store.training_data():
        img = cv2.imdecode(np.frombuffer(image, np.uint8), cv2.IMREAD_GRAYSCALE)
        if img is None:
            raise ValueError('Unreadable training image.')
        faces.append(cv2.resize(img, (200, 200)))
        ids.append(key)
    if not faces:
        raise ValueError('Generate a dataset before training.')
    clf = cv2.face.LBPHFaceRecognizer_create()
    clf.train(faces, np.array(ids, dtype=np.int32))
    temporary = MODEL.with_suffix('.tmp.xml')
    clf.write(str(temporary))
    temporary.replace(MODEL)
    store.mark_trained()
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
    samples = [cv2.imencode('.jpg', face)[1].tobytes() for face in faces]
    store.save_profile(name, int(age), address, samples)
    refresh_profiles()
    messagebox.showinfo('Result', 'Generating dataset is completed. Click Training.')


def detect_face():
    if store.needs_training():
        raise ValueError('Train the model first.')
    clf = cv2.face.LBPHFaceRecognizer_create()
    clf.read(str(MODEL))
    faceCascade = cascade()
    users = {row[0]: row[1:] for row in store.profiles()}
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
                    text = f'Name:{name}'
                    if age is not None:
                        text += f' AGE:{age}'
                    if address:
                        text += f' Address:{address}'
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
        except sqlite3.Error as error:
            messagebox.showerror('SQLite', str(error))
    return action(run)


def refresh_profiles():
    global rows
    rows = store.profiles()
    saved_profiles.config(values=[f'{key} - {name}' for key, name, _, _ in rows])
    if rows:
        saved_profiles.current(0)
        select_profile()


def select_profile(event=None):
    index = saved_profiles.current()
    if index < 0:
        return
    for field, value in zip((t1, t2, t3), rows[index][1:]):
        field.delete(0, 'end')
        field.insert(0, '' if value is None else str(value))


def update_profile():
    index = saved_profiles.current()
    name, age, address = (field.get().strip() for field in (t1, t2, t3))
    if index < 0 or not name or (age and (not age.isdecimal() or int(age) > 120)):
        raise ValueError('Select a profile and enter a valid name and age.')
    store.update_profile(rows[index][0], name, int(age) if age else None, address or None)
    refresh_profiles()
    saved_profiles.current(index)
    select_profile()
    messagebox.showinfo('Result', 'Profile updated.')


if __name__ == '__main__':
    store.initialize()
    assets = store.original_folder() or ASSETS
    window = tk.Tk()
    window.title('Face Recognition system')
    window.resizable(0,0)
    if (assets / 'log.png').is_file():
        window.photo = ImageTk.PhotoImage(Image.open(assets / 'log.png'))
        tk.Button(window, image=window.photo).place(x=5, y=0)
    else:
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
    saved_profiles = ttk.Combobox(canvas1, state='readonly', width=28)
    saved_profiles.place(x=10, y=145)
    saved_profiles.bind('<<ComboboxSelected>>', select_profile)
    tk.Button(canvas1, text='Update profile', command=db_action(update_profile)).place(x=220, y=141)
    refresh_profiles()
    for label, callback, x in [('Training', train_classifier, 10), ('Generate dataset', generate_dataset, 175)]:
        tk.Button(canvas1, text=label, font=('Algerian',20), bg='silver', fg='black',
                  command=db_action(callback)).place(x=x,y=180)
    canvas2 = tk.Canvas(window, width=600, height=600, bg='lavender')
    canvas2.place(x=5, y=370)
    tk.Button(canvas2, text='Predict face from live video', font=('Algerian',20), width=27,
              bg='silver', fg='black', command=db_action(detect_face)).place(x=5, y=0)
    window.pictures = []
    for filename, x, y in [('f1.jpeg', 5, 430), ('mg3.png', 515, 120)]:
        if (assets / filename).is_file():
            photo = ImageTk.PhotoImage(Image.open(assets / filename))
            window.pictures.append(photo)
            if filename == 'f1.jpeg':
                tk.Button(window, image=photo, width=500, height=250).place(x=x, y=y)
            else:
                tk.Button(window, image=photo).place(x=x, y=y)
    tk.Button(window, text='informations', width=22, height=3, font=('Algerian',20),
              bg='silver', fg='black', command=NEW).place(x=515, y=578)
    window.geometry('900x690')
    if '--smoke-test' in sys.argv:
        window.update()
        cascade()
        cv2.face.LBPHFaceRecognizer_create()
        store.initialize()
        window.destroy()
    else:
        if store.needs_training() and store.training_data():
            window.after(100, db_action(train_classifier))
        window.mainloop()
