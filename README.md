# LOC_ID_Programmer - NRF52840 J-Link Programmer

برنامج احترافي لبرمجة شريحة NRF52840_xxAA_REV2 باستخدام مبرمجة J-Link

## المميزات

✅ واجهة رسومية سهلة الاستخدام (GUI)  
✅ برمجة احترافية وآمنة  
✅ دعم ملفات HEX و BIN  
✅ تحويل تلقائي إلى EXE  
✅ تسجيل العمليات في ملفات LOG  
✅ تحقق من الاتصال قبل البرمجة  

## المتطلبات

- Python 3.8+
- J-Link Software Suite
- NRF52840 Development Kit (اختياري)

## التثبيت

```bash
# تثبيت المتطلبات
pip install -r requirements.txt

# تشغيل البرنامج
python nrf52_programmer.py

# تحويل إلى EXE
python build_exe.py
```

## الاستخدام

1. افتح البرنامج
2. اختر ملف البرمجة (HEX أو BIN)
3. تأكد من توصيل الجهاز
4. اضغط "برمجة" (Program)
5. انتظر انتهاء العملية

## الملفات

- `nrf52_programmer.py` - البرنامج الرئيسي
- `jlink_interface.py` - واجهة J-Link
- `build_exe.py` - سكريبت بناء الـ EXE
- `requirements.txt` - المكتبات المطلوبة
- `config.json` - إعدادات البرنامج
- `scripts/` - سكريبتات J-Link

## الترخيص

MIT License
