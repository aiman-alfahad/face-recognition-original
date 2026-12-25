# Original Face Recognition Systems | 

[Windows releases](https://github.com/aiman-alfahad/face-recognition-original/releases) · [Separate redesigned desktop app](https://github.com/aiman-alfahad/face-recognition-desktop)

These are the two original Tkinter workflows, adapted from the Python scripts in FACE_RECOGNATION 2. The near-identical copies are represented once per application. Each uses its own local data directory. Personal photos, database credentials and trained classifiers are excluded.

## Face_Aiman_v1 — face_reco_.py

Run Face_Aiman_v1.exe. Enter a name and camera port (usually 0). Select **Generate dataset** to take a grayscale face crop. Enter saves early, Esc cancels. **Predict face** compares the live camera to saved images with face_recognition. Esc exits. A single JPEG is saved per name in %LOCALAPPDATA%/FaceRecognitionOriginal/Face_Aiman_v1/data.

## FACE_RECOGNATION_APP — FACRECOGNATION.py

Download [FACRECOGNATION.exe v1.1](https://github.com/aiman-alfahad/face-recognition-original/releases/download/v1.1.0/FACRECOGNATION.exe). The app creates profiles.sqlite3 in %LOCALAPPDATA%/FaceRecognitionOriginal/FACE_RECOGNATION_APP on startup. SQLite stores the profiles and JPEG samples locally. No server or credentials are needed.

If the original D:\programation\FACE_RECOGNATION 2 folder is present, the app reads its artwork and imports user.1.*.jpg once from FACE_RECOGNATION_APP2 or FACE_RECOGNATION_APP. Set FACE_ORIGINAL_DIR to a different source directory if needed. The imported profile is named Aiman by default. Select the profile and use **Update profile** to edit its details. The classifier trains automatically after import. A fresh installation starts empty.

Fill in **Name**, **Age** and **Address**. Click **Generate dataset** for up to 200 samples from camera 0. Press Enter to finish early or Esc to cancel. Click **Training** to build classifier.xml, then **Predict face from live video**. Enter or Esc stops recognition. The app displays personal details on screen. Use only with consent. The database and classifier are in %LOCALAPPDATA%/FaceRecognitionOriginal/FACE_RECOGNATION_APP.

## Python and packaging

Use Python 3.11 on Windows and a separate virtual environment per app. The Windows workflow documents the PyInstaller commands and checks GUI startup without a camera. For either app install:

~~~sh
python -m pip install "setuptools<81" numpy==1.26.4 opencv-contrib-python==4.11.0.86 Pillow==11.3.0 pyinstaller==6.15.0
~~~

For the first app:

~~~sh
python -m pip install dlib-bin click face-recognition-models==0.3.0
python -m pip install --no-deps face-recognition==1.3.0
python face_reco_.py
~~~

For the second app:

~~~sh
python FACRECOGNATION.py
~~~

The original artwork is read from the local source folder. Recognition thresholds are experimental and neither app verifies liveness. Do not use them for access control.

## التشغيل بالعربي

النسخة الأولى **Face_Aiman_v1** تحفظ صورة باسم الشخص. اختَر رقم الكاميرا واكتب الاسم ثم اضغط Generate dataset وبعدها Predict face. اضغط Esc للخروج.

النسخة الثانية **FACRECOGNATION** تنشئ قاعدة SQLite محلية تلقائيًا. عند وجود مجلد المشروع الأصلي، تظهر صور الواجهة وتُستورد صور التدريب مرة واحدة. اختَر الحساب واضغط Update profile لتعديل البيانات. لتسجيل شخص جديد، أدخل الاسم والعمر والعنوان واضغط Generate dataset ثم Training ثم Predict face from live video. اضغط Enter لإنهاء التسجيل أو Esc لإلغائه. الصور والبيانات تبقى محليًا. استخدم التطبيق بموافقة المشاركين فقط.
