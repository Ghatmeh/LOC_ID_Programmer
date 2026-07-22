# دليل التثبيت

## المتطلبات النظامية

### Windows
- Python 3.8 أو أحدث
- Visual C++ Runtime
- J-Link Software Suite

### Linux
- Python 3.8 أو أحدث
- build-essential
- J-Link Software Suite

### macOS
- Python 3.8 أو أحدث
- Xcode Command Line Tools
- J-Link Software Suite

## خطوات التثبيت

### 1️⃣ تثبيت Python

تحميل Python من [python.org](https://www.python.org/)

```bash
# التحقق من التثبيت
python --version
pip --version
```

### 2️⃣ تثبيت J-Link Software Suite

1. زيارة [موقع SEGGER](https://www.segger.com/downloads/jlink/)
2. تحميل النسخة المناسبة لنظام التشغيل
3. تثبيت البرنامج
4. التحقق من التثبيت:

```bash
JLinkExe -version
```

### 3️⃣ استنساخ المستودع

```bash
git clone https://github.com/Ghatmeh/LOC_ID_Programmer.git
cd LOC_ID_Programmer
```

### 4️⃣ تثبيت المكتبات المطلوبة

```bash
# على Windows
pip install -r requirements.txt

# على Linux/macOS
pip3 install -r requirements.txt
```

### 5️⃣ تشغيل البرنامج

```bash
# تشغيل مباشر
python nrf52_programmer.py

# أو
python3 nrf52_programmer.py
```

### 6️⃣ بناء ملف EXE (Windows)

```bash
# تثبيت PyInstaller إن لم يكن مثبتاً
pip install PyInstaller

# بناء EXE
python build_exe.py

# سيتم إنشاء الملف في dist/NRF52_Programmer.exe
```

## حل المشاكل

### مشكلة: "ModuleNotFoundError: No module named 'PyQt5'"

```bash
pip install PyQt5 PyQt5-sip
```

### مشكلة: "J-Link غير مثبت"

1. تأكد من تثبيت J-Link Software Suite
2. تحقق من المسار: `C:\Program Files\SEGGER\J-Link\`
3. أضف المسار إلى متغيرات البيئة (PATH)

### مشكلة: "الجهاز غير متصل"

1. تحقق من توصيل J-Link بالكمبيوتر عبر USB
2. تأكد من توصيل NRF52840 بـ J-Link
3. تحقق من تعريفات الأجهزة (Device Manager)

### مشكلة: "خطأ في البرمجة"

1. تأكد من صيغة ملف البرمجة (.HEX أو .BIN)
2. حاول مسح الشريحة أولاً
3. تحقق من سرعة الاتصال
4. جرّب إعادة التشغيل

## معلومات إضافية

### اختبار الاتصال

```bash
JLinkExe
# ثم اكتب:
device NRF52840_xxAA_REV2
speed 4000
connect
showdesc device
exit
```

### تعطيل وضع الحماية

إذا لم تتمكن من البرمجة، قد تحتاج إلى تعطيل الحماية:

```jlink
device NRF52840_xxAA_REV2
connect
swdp_readlonglong 0x10000ff8
swdp_writelonglong 0x40001908 0xDEADBEEF
erase
exit
```

## الدعم

للمساعدة والدعم:
- 📧 البريد الإلكتروني
- 🐛 فتح Issue على GitHub
- 💬 المنتديات
