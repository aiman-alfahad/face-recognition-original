import sys
from pathlib import Path
import os
import tkinter as tk
from tkinter import messagebox
import cv2
import numpy as np
from PIL import Image, ImageTk

ASSETS = Path(__file__).resolve().parent
HOME = Path(os.getenv('LOCALAPPDATA', Path.home())) / 'FaceRecognitionOriginal'


def header(window, filename, height):
    path = ASSETS / filename
    if path.is_file():
        window.photo = ImageTk.PhotoImage(Image.open(path))
        tk.Button(window, image=window.photo).place(x=5, y=5)
    else:
        tk.Label(window, text='FACE RECOGNITION', font=('Arial', 13, 'bold')).place(x=5, y=5, width=200, height=height)


def camera(index):
    cap = cv2.VideoCapture(index)
    if not cap.isOpened():
        cap.release()
        raise ValueError('Cannot open the camera. Check the port and permissions.')
    return cap


def frame(cap):
    ok, img = cap.read()
    if not ok:
        raise ValueError('Camera disconnected.')
    return img


def cascade():
    detector = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
    if detector.empty():
        raise ValueError('Could not load the face detector.')
    return detector


def action(callback):
    def run():
        try:
            callback()
        except (OSError, ValueError, cv2.error) as error:
            messagebox.showerror('Face Recognition', str(error))
    return run


def info(window, text):
    root = tk.Toplevel(window)
    root.geometry('400x400')
    root.title('FACE RECOGNATION')
    output = tk.Text(root, wrap='word', bg='light cyan')
    tk.Button(root, text='Show', command=lambda: output.replace('1.0', 'end', text)).pack()
    output.pack(fill='both', expand=True)
