# سكريبتات J-Link

## معلومات عامة

تحتوي هذه المجلة على سكريبتات J-Link الجاهزة للاستخدام.

## الملفات

### program_nrf52840.jlink
سكريبت برمجة شريحة NRF52840 بصيغة اساسية.

### الاستخدام اليدوي

```bash
JLinkExe -CommanderScript program_nrf52840.jlink
```

### أوامر مهمة

| الأمر | الوصف |
|------|-------|
| `device NRF52840_xxAA_REV2` | تحديد الجهاز |
| `speed 4000` | سرعة الاتصال بـ kHz |
| `connect` | الاتصال بالجهاز |
| `erase` | مسح الشريحة بالكامل |
| `loadfile file.hex` | برمجة ملف HEX |
| `verifyfile file.hex` | التحقق من البيانات |
| `reset` | إعادة تشغيل الجهاز |
| `exit` | الخروج |

## مثال متقدم

```jlink
device NRF52840_xxAA_REV2
speed 4000
connect

# خيارات متقدمة
haltstyle reset
waittime 100

# العمليات
erase
loadfile application.hex
loadfile softdevice.hex
verifyfile application.hex

# قراءة معلومات
showdesc device

reset
exit
```

## المراجع

- [J-Link Commander Reference Manual](https://www.segger.com/downloads/jlink/)
- [NRF52840 Datasheet](https://infocenter.nordicsemi.com/)
