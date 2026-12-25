"""Local profiles for FACRECOGNATION. No server or credentials required."""
import os
import sqlite3
import sys
from contextlib import closing
from pathlib import Path

from PIL import Image

HOME = Path(os.getenv('LOCALAPPDATA', Path.home())) / 'FaceRecognitionOriginal'
FOLDER = HOME / 'FACE_RECOGNATION_APP'
DATABASE = FOLDER / 'profiles.sqlite3'
MODEL = FOLDER / 'classifier.xml'


def original_folder():
    if '--smoke-test' in sys.argv:
        return None
    path = Path(os.getenv('FACE_ORIGINAL_DIR', r'D:\programation\FACE_RECOGNATION 2'))
    for candidate in (path / 'FACE_RECOGNATION_APP2', path / 'FACE_RECOGNATION_APP', path):
        if (candidate / 'data').is_dir():
            return candidate
    return None


def connect():
    db = sqlite3.connect(DATABASE)
    db.execute('PRAGMA foreign_keys = ON')
    return db


def initialize():
    FOLDER.mkdir(parents=True, exist_ok=True)
    with closing(connect()) as db, db:
        db.execute('CREATE TABLE IF NOT EXISTS my_table (id INTEGER PRIMARY KEY, name TEXT NOT NULL, age INTEGER, address TEXT)')
        db.execute('CREATE TABLE IF NOT EXISTS samples (profile INTEGER REFERENCES my_table(id), sample INTEGER, image BLOB NOT NULL, PRIMARY KEY(profile, sample))')
        db.execute('CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT)')
        if db.execute("SELECT 1 FROM settings WHERE key='imported'").fetchone():
            return
        source = original_folder()
        if not source:
            return
        images = []
        for path in sorted((source / 'data').glob('user.1.*.jpg')):
            number = path.stem.split('.')[-1]
            if not number.isdecimal():
                continue
            with Image.open(path) as img:
                img.verify()
            images.append((int(number), path.read_bytes()))
        if images:
            key = db.execute('INSERT INTO my_table(name) VALUES (?)', ('Aiman',)).lastrowid
            db.executemany('INSERT INTO samples VALUES (?, ?, ?)', [(key, i, data) for i, data in images])
            db.execute("INSERT INTO settings VALUES ('imported', ?)", (str(key),))
            db.execute("INSERT OR REPLACE INTO settings VALUES ('dirty', '1')")


def profiles():
    with closing(connect()) as db:
        return db.execute('SELECT id, name, age, address FROM my_table ORDER BY id').fetchall()


def save_profile(name, age, address, images):
    with closing(connect()) as db, db:
        key = db.execute('INSERT INTO my_table(name,age,address) VALUES (?,?,?)', (name, age, address)).lastrowid
        db.executemany('INSERT INTO samples VALUES (?,?,?)', [(key, i, data) for i, data in enumerate(images, 1)])
        db.execute("INSERT OR REPLACE INTO settings VALUES ('dirty','1')")


def update_profile(key, name, age, address):
    with closing(connect()) as db, db:
        db.execute('UPDATE my_table SET name=?,age=?,address=? WHERE id=?', (name, age, address, key))


def training_data():
    with closing(connect()) as db:
        return db.execute('SELECT profile, image FROM samples ORDER BY profile, sample').fetchall()


def needs_training():
    with closing(connect()) as db:
        return not MODEL.exists() or bool(db.execute("SELECT 1 FROM settings WHERE key='dirty'").fetchone())


def mark_trained():
    with closing(connect()) as db, db:
        db.execute("DELETE FROM settings WHERE key='dirty'")
