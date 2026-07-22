#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Build EXE Script
سكريبت بناء ملف EXE من برنامج Python
"""

import subprocess
import sys
import os
from pathlib import Path


def build_exe():
    """بناء ملف EXE باستخدام PyInstaller"""
    
    print("🔨 جاري بناء ملف EXE...")
    print("-" * 50)
    
    # التحقق من وجود PyInstaller
    try:
        import PyInstaller
    except ImportError:
        print("❌ PyInstaller غير مثبت")
        print("تثبيت: pip install PyInstaller")
        return False
    
    # الأوامر
    cmd = [
        "pyinstaller",
        "--onefile",                    # ملف واحد فقط
        "--windowed",                   # بدون نافذة وحدة التحكم
        "--name=NRF52_Programmer",      # اسم البرنامج
        "--icon=icon.ico",              # أيقونة (اختياري)
        "--add-data=config.json:.",     # ملف الإعدادات
        "--collect-all=PyQt5",          # جميع ملفات PyQt5
        "--clean",                      # تنظيف الملفات المؤقتة
        "--distpath=dist",              # مجلد الإخراج
        "--buildpath=build",            # مجلد البناء
        "--specpath=.",                 # مسار spec file
        nrf52_programmer.py",           # ملف الدخول الرئيسي
    ]
    
    try:
        result = subprocess.run(cmd, check=True)
        
        print("\n" + "="*50)
        print("✅ تم بناء ملف EXE بنجاح!")
        print("="*50)
        print("\n📂 المسار: dist/NRF52_Programmer.exe")
        print("\n🚀 يمكنك الآن تشغيل البرنامج بشكل مستقل!")
        print("\n💡 تذكيرات مهمة:")
        print("  • تثبيت J-Link Software Suite")
        print("  • توصيل جهاز NRF52840 عبر J-Link")
        print("  • توفير ملف .HEX أو .BIN للبرمجة")
        
        return True
    
    except subprocess.CalledProcessError as e:
        print(f"\n❌ خطأ في البناء: {e}")
        return False
    except Exception as e:
        print(f"\n❌ خطأ غير متوقع: {e}")
        return False


if __name__ == "__main__":
    success = build_exe()
    sys.exit(0 if success else 1)
