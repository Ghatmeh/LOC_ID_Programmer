#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
J-Link Interface Module
واجهة للتحكم في مبرمجة J-Link
"""

import subprocess
import os
import platform
import logging
from pathlib import Path
from typing import Optional, Dict, List
import tempfile

logger = logging.getLogger(__name__)


class JLinkInterface:
    """واجهة التحكم في J-Link"""
    
    def __init__(self, device: str = "NRF52840_xxAA_REV2", speed: int = 4000):
        """
        تهيئة واجهة J-Link
        
        Args:
            device: اسم الجهاز (NRF52840_xxAA_REV2)
            speed: سرعة الاتصال بـ kHz (افتراضي: 4000)
        """
        self.device = device
        self.speed = speed
        self.jlink_exe = self.find_jlink()
        
    def find_jlink(self) -> Optional[str]:
        """البحث عن مسار تثبيت J-Link"""
        system = platform.system()
        
        if system == "Windows":
            possible_paths = [
                r"C:\Program Files\SEGGER\J-Link\JLinkExe.exe",
                r"C:\Program Files (x86)\SEGGER\J-Link\JLinkExe.exe",
            ]
        elif system == "Linux":
            possible_paths = [
                "/opt/SEGGER/J-Link/JLinkExe",
                "/usr/bin/JLinkExe",
            ]
        elif system == "Darwin":  # macOS
            possible_paths = [
                "/Applications/SEGGER/J-Link/JLinkExe",
            ]
        else:
            return None
        
        for path in possible_paths:
            if Path(path).exists():
                logger.info(f"وجد J-Link في: {path}")
                return path
        
        logger.warning("لم يتم العثور على J-Link. يرجى التثبيت من: https://www.segger.com/downloads/jlink")
        return None
    
    def is_connected(self) -> bool:
        """التحقق من اتصال J-Link"""
        if not self.jlink_exe:
            return False
        
        try:
            # إنشاء سكريبت للتحقق من الاتصال
            script = """connect
showdesc device
exit
"""
            
            result = self._run_jlink_script(script, timeout=5)
            return result and "connected" in result.lower()
        except Exception as e:
            logger.error(f"خطأ في التحقق من الاتصال: {e}")
            return False
    
    def get_device_info(self) -> str:
        """الحصول على معلومات الجهاز"""
        if not self.jlink_exe:
            return "J-Link غير مثبت"
        
        try:
            script = f"""device {self.device}
connect
showdesc device
exit
"""
            result = self._run_jlink_script(script, timeout=5)
            return result.split('\n')[0] if result else "معلومات غير متاحة"
        except Exception as e:
            return f"خطأ: {str(e)[:50]}"
    
    def erase_chip(self) -> bool:
        """مسح شريحة NRF52840"""
        logger.info("جاري مسح الشريحة...")
        
        script = f"""device {self.device}
speed {self.speed}
connect
erase
exit
"""
        
        try:
            result = self._run_jlink_script(script, timeout=30)
            success = result and ("erase" in result.lower() or "successful" in result.lower())
            if success:
                logger.info("✅ تم مسح الشريحة بنجاح")
            else:
                logger.error("❌ فشل مسح الشريحة")
            return success
        except Exception as e:
            logger.error(f"خطأ في المسح: {e}")
            return False
    
    def program_file(self, hex_file: str) -> bool:
        """برمجة ملف HEX أو BIN إلى الشريحة"""
        if not Path(hex_file).exists():
            logger.error(f"الملف غير موجود: {hex_file}")
            return False
        
        logger.info(f"جاري برمجة الملف: {hex_file}")
        
        script = f"""device {self.device}
speed {self.speed}
connect
loadfile {hex_file}
exit
"""
        
        try:
            result = self._run_jlink_script(script, timeout=60)
            success = result and ("loadfile" in result.lower() or "successful" in result.lower())
            if success:
                logger.info("✅ تم البرمجة بنجاح")
            else:
                logger.error("❌ فشلت البرمجة")
            return success
        except Exception as e:
            logger.error(f"خطأ في البرمجة: {e}")
            return False
    
    def verify_file(self, hex_file: str) -> bool:
        """التحقق من البيانات المبرمجة"""
        if not Path(hex_file).exists():
            logger.error(f"الملف غير موجود: {hex_file}")
            return False
        
        logger.info(f"جاري التحقق من الملف: {hex_file}")
        
        script = f"""device {self.device}
speed {self.speed}
connect
verifyfile {hex_file}
exit
"""
        
        try:
            result = self._run_jlink_script(script, timeout=60)
            success = result and ("verify" in result.lower() or "successful" in result.lower())
            if success:
                logger.info("✅ تم التحقق بنجاح")
            else:
                logger.error("❌ فشل التحقق")
            return success
        except Exception as e:
            logger.error(f"خطأ في التحقق: {e}")
            return False
    
    def read_memory(self, address: int, length: int) -> Optional[bytes]:
        """قراءة الذاكرة من الشريحة"""
        logger.info(f"جاري قراءة الذاكرة من 0x{address:X} بطول {length} بايت")
        
        script = f"""device {self.device}
speed {self.speed}
connect
savebinary memory.bin 0x{address:X} {length}
exit
"""
        
        try:
            self._run_jlink_script(script, timeout=30)
            if Path("memory.bin").exists():
                with open("memory.bin", "rb") as f:
                    data = f.read()
                Path("memory.bin").unlink()
                return data
        except Exception as e:
            logger.error(f"خطأ في القراءة: {e}")
        
        return None
    
    def reset_device(self) -> bool:
        """إعادة تشغيل الشريحة"""
        logger.info("جاري إعادة تشغيل الشريحة...")
        
        script = f"""device {self.device}
speed {self.speed}
connect
reset
exit
"""
        
        try:
            result = self._run_jlink_script(script, timeout=10)
            logger.info("✅ تم إعادة التشغيل")
            return True
        except Exception as e:
            logger.error(f"خطأ في إعادة التشغيل: {e}")
            return False
    
    def _run_jlink_script(self, script: str, timeout: int = 30) -> Optional[str]:
        """تشغيل سكريبت J-Link"""
        if not self.jlink_exe:
            raise RuntimeError("J-Link غير مثبت")
        
        try:
            # إنشاء ملف سكريبت مؤقت
            with tempfile.NamedTemporaryFile(
                mode='w',
                suffix='.jlink',
                delete=False,
                encoding='utf-8'
            ) as f:
                f.write(script)
                script_file = f.name
            
            # تشغيل J-Link
            cmd = [self.jlink_exe, "-CommanderScript", script_file]
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=timeout
            )
            
            # حذف الملف المؤقت
            Path(script_file).unlink()
            
            output = result.stdout + result.stderr
            logger.debug(f"خرج J-Link:\n{output}")
            
            return output
        
        except subprocess.TimeoutExpired:
            logger.error(f"انتهت مهلة الانتظار بعد {timeout} ثانية")
            raise
        except Exception as e:
            logger.error(f"خطأ في تشغيل السكريبت: {e}")
            raise


if __name__ == "__main__":
    # اختبار الواجهة
    jlink = JLinkInterface()
    print(f"J-Link متصل: {jlink.is_connected()}")
    print(f"معلومات الجهاز: {jlink.get_device_info()}")
