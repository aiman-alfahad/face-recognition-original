# Original Face Recognition Systems | مشاريع أيمن الفهد الأصلية

[Windows releases](https://github.com/aiman-alfahad/face-recognition-original/releases) · [Separate redesigned desktop app](https://github.com/aiman-alfahad/face-recognition-desktop)

These are the two original Tkinter workflows, adapted from the Python scripts in FACE_RECOGNATION 2. The near-identical copies are represented once per application. Each uses its own local data directory. Personal photos, database credentials and trained classifiers are excluded.

## Face_Aiman_v1 — face_reco_.py

Run Face_Aiman_v1.exe. Enter a name and camera port (usually 0). Select **Generate dataset** to take a grayscale face crop. Enter saves early, Esc cancels. **Predict face** compares the live camera to saved images with face_recognition. Esc exits. A single JPEG is saved per name in %LOCALAPPDATA%/FaceRecognitionOriginal/Face_Aiman_v1/data.

## FACE_RECOGNATION_APP — FACRECOGNATION.py

Install MySQL and create a database and table as an administrator. Grant a dedicated local user SELECT and INSERT on the table. Do not use a root account in the app.

~~~sql
CREATE DATABASE IF NOT EXISTS face_recognition CHARACTER SET utf8mb4;
USE face_recognition;
CREATE TABLE IF NOT EXISTS my_table (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(100) NOT NULL,
  age INT NOT NULL,
  address VARCHAR(255) NOT NULL
);
~~~

Set FACE_DB_USER and FACE_DB_PASSWORD in the environment before starting FACRECOGNATION.exe. FACE_DB_HOST and FACE_DB_NAME default to localhost and face_recognition. The default username is faceapp. For example, in PowerShell:

~~~powershell
$env:FACE_DB_USER = 'faceapp'
$env:FACE_DB_PASSWORD = Read-Host 'MySQL password' -MaskInput
.\FACRECOGNATION.exe
~~~

Fill in **Name**, **Age** and **Address**. Click **Generate dataset** for up to 200 samples from camera 0. Press Enter to finish early or Esc to cancel. Click **Training** to build classifier.xml, then **Predict face from live video**. Enter or Esc stops recognition. The app displays personal details on screen. Use only with consent. Samples and classifier are in %LOCALAPPDATA%/FaceRecognitionOriginal/FACE_RECOGNATION_APP.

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
python -m pip install mysql-connector-python==9.3.0
python FACRECOGNATION.py
~~~

To restore the original artwork when running Python, place 1.png and 1.ico or log.png, f1.jpeg and mg3.png next to the corresponding script. Without these optional files, the apps use a text header. The public builds do not contain the personal artwork. Recognition thresholds are experimental and neither app verifies liveness. Do not use them for access control.

## التشغيل بالعربي

النسخة الأولى **Face_Aiman_v1** تحفظ صورة باسم الشخص. اختَر رقم الكاميرا واكتب الاسم ثم اضغط Generate dataset وبعدها Predict face. اضغط Esc للخروج.

النسخة الثانية **FACRECOGNATION** تحتاج MySQL. أنشئ الجدول بالأوامر أعلاه واضبط اسم المستخدم وكلمة المرور في متغيرات البيئة. أدخل الاسم والعمر والعنوان واضغط Generate dataset ثم Training ثم Predict face from live video. اضغط Enter لإنهاء التسجيل أو Esc لإلغائه. الصور والبيانات تبقى محليًا. استخدم التطبيق بموافقة المشاركين فقط.
