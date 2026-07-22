#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
NRF52840 J-Link Programmer
برنامج احترافي لبرمجة شريحة NRF52840 باستخدام مبرمجة J-Link
"""

import sys
import os
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Optional, Tuple

from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QLineEdit, QTextEdit, QFileDialog,
    QComboBox, QGroupBox, QFormLayout, QMessageBox, QProgressBar,
    QCheckBox, QSpinBox
)
from PyQt5.QtCore import Qt, QThread, pyqtSignal, QTimer
from PyQt5.QtGui import QIcon, QFont, QColor, QTextCursor
from colorama import Fore, Style, init

from jlink_interface import JLinkInterface
from logger_config import setup_logger

init(autoreset=True)

# إعداد المسجل
logger = setup_logger(__name__)


class ProgrammerThread(QThread):
    """Thread منفصل لعملية البرمجة"""
    progress = pyqtSignal(int)
    status = pyqtSignal(str)
    finished = pyqtSignal(bool, str)
    
    def __init__(self, jlink: JLinkInterface, hex_file: str, verify: bool = True):
        super().__init__()
        self.jlink = jlink
        self.hex_file = hex_file
        self.verify = verify
        self.running = True
    
    def run(self):
        """تشغيل عملية البرمجة"""
        try:
            self.status.emit("🔌 جاري التحقق من الاتصال...")
            self.progress.emit(10)
            
            if not self.jlink.is_connected():
                raise ConnectionError("الجهاز غير متصل")
            
            self.status.emit("📋 جاري قراءة معلومات الشريحة...")
            self.progress.emit(20)
            device_info = self.jlink.get_device_info()
            logger.info(f"معلومات الجهاز: {device_info}")
            
            self.status.emit("🗑️ جاري مسح الذاكرة...")
            self.progress.emit(30)
            if not self.jlink.erase_chip():
                raise RuntimeError("فشل مسح الشريحة")
            
            self.status.emit("📝 جاري البرمجة...")
            self.progress.emit(50)
            if not self.jlink.program_file(self.hex_file):
                raise RuntimeError("فشلت عملية البرمجة")
            
            if self.verify:
                self.status.emit("✅ جاري التحقق...")
                self.progress.emit(80)
                if not self.jlink.verify_file(self.hex_file):
                    raise RuntimeError("فشل التحقق من البيانات")
            
            self.status.emit("🎉 اكتملت البرمجة بنجاح!")
            self.progress.emit(100)
            self.finished.emit(True, "تم برمجة الشريحة بنجاح")
            
        except Exception as e:
            error_msg = f"خطأ: {str(e)}"
            self.status.emit(error_msg)
            logger.error(error_msg, exc_info=True)
            self.finished.emit(False, error_msg)
    
    def stop(self):
        """إيقاف العملية"""
        self.running = False


class NRF52ProgrammerGUI(QMainWindow):
    """الواجهة الرسومية الرئيسية"""
    
    def __init__(self):
        super().__init__()
        self.jlink = JLinkInterface()
        self.programmer_thread = None
        self.config = self.load_config()
        self.init_ui()
        self.check_jlink_connection()
    
    def init_ui(self):
        """تهيئة واجهة المستخدم"""
        self.setWindowTitle("NRF52840 J-Link Programmer")
        self.setGeometry(100, 100, 800, 700)
        self.setStyleSheet(self.get_stylesheet())
        
        # الودجات الرئيسية
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        
        # ====== مجموعة معلومات الجهاز ======
        device_group = QGroupBox("معلومات الجهاز 🖥️")
        device_layout = QFormLayout()
        
        self.device_status_label = QLabel("غير متصل ❌")
        self.device_status_label.setStyleSheet("color: red; font-weight: bold;")
        device_layout.addRow("حالة الاتصال:", self.device_status_label)
        
        self.device_info_label = QLabel("-")
        device_layout.addRow("معلومات:", self.device_info_label)
        
        device_group.setLayout(device_layout)
        main_layout.addWidget(device_group)
        
        # ====== مجموعة اختيار الملف ======
        file_group = QGroupBox("اختيار ملف البرمجة 📁")
        file_layout = QHBoxLayout()
        
        self.file_input = QLineEdit()
        self.file_input.setPlaceholderText("اختر ملف HEX أو BIN...")
        self.file_input.setReadOnly(True)
        file_layout.addWidget(self.file_input)
        
        browse_btn = QPushButton("استعراض...")
        browse_btn.clicked.connect(self.browse_file)
        file_layout.addWidget(browse_btn)
        
        file_group.setLayout(file_layout)
        main_layout.addWidget(file_group)
        
        # ====== مجموعة الخيارات ======
        options_group = QGroupBox("الخيارات ⚙️")
        options_layout = QFormLayout()
        
        # سرعة الاتصال
        self.speed_combo = QComboBox()
        self.speed_combo.addItems(["1000", "2000", "4000", "10000", "20000"])
        self.speed_combo.setCurrentText(str(self.config.get("jlink_speed", 4000)))
        options_layout.addRow("سرعة الاتصال (kHz):", self.speed_combo)
        
        # التحقق بعد البرمجة
        self.verify_checkbox = QCheckBox("التحقق من البيانات بعد البرمجة")
        self.verify_checkbox.setChecked(True)
        options_layout.addRow(self.verify_checkbox)
        
        # مسح الذاكرة
        self.erase_checkbox = QCheckBox("مسح الذاكرة قبل البرمجة")
        self.erase_checkbox.setChecked(True)
        options_layout.addRow(self.erase_checkbox)
        
        # عدد محاولات إعادة الاتصال
        self.retry_spinbox = QSpinBox()
        self.retry_spinbox.setValue(self.config.get("retry_count", 3))
        self.retry_spinbox.setMinimum(1)
        self.retry_spinbox.setMaximum(10)
        options_layout.addRow("عدد محاولات إعادة الاتصال:", self.retry_spinbox)
        
        options_group.setLayout(options_layout)
        main_layout.addWidget(options_group)
        
        # ====== شريط التقدم ======
        self.progress_bar = QProgressBar()
        self.progress_bar.setMinimum(0)
        self.progress_bar.setMaximum(100)
        self.progress_bar.setValue(0)
        main_layout.addWidget(self.progress_bar)
        
        # ====== الحالة ======
        self.status_label = QLabel("جاهز للبرمجة ✨")
        self.status_label.setStyleSheet("color: blue; font-weight: bold; padding: 10px;")
        main_layout.addWidget(self.status_label)
        
        # ====== منطقة السجلات ======
        log_group = QGroupBox("السجلات 📊")
        log_layout = QVBoxLayout()
        
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setMaximumHeight(150)
        log_layout.addWidget(self.log_text)
        
        clear_log_btn = QPushButton("مسح السجلات")
        clear_log_btn.clicked.connect(self.log_text.clear)
        log_layout.addWidget(clear_log_btn)
        
        log_group.setLayout(log_layout)
        main_layout.addWidget(log_group)
        
        # ====== أزرار التحكم ======
        buttons_layout = QHBoxLayout()
        
        self.program_btn = QPushButton("▶️ برمجة")
        self.program_btn.clicked.connect(self.start_programming)
        self.program_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                font-weight: bold;
                padding: 10px;
                border-radius: 5px;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
            QPushButton:pressed {
                background-color: #3d8b40;
            }
        """)
        buttons_layout.addWidget(self.program_btn)
        
        self.stop_btn = QPushButton("⏹️ إيقاف")
        self.stop_btn.clicked.connect(self.stop_programming)
        self.stop_btn.setEnabled(False)
        self.stop_btn.setStyleSheet("""
            QPushButton {
                background-color: #f44336;
                color: white;
                font-weight: bold;
                padding: 10px;
                border-radius: 5px;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #da190b;
            }
        """)
        buttons_layout.addWidget(self.stop_btn)
        
        self.refresh_btn = QPushButton("🔄 تحديث")
        self.refresh_btn.clicked.connect(self.refresh_device_info)
        buttons_layout.addWidget(self.refresh_btn)
        
        main_layout.addLayout(buttons_layout)
        
        # مؤقت للتحقق من الاتصال
        self.connection_timer = QTimer()
        self.connection_timer.timeout.connect(self.check_jlink_connection)
        self.connection_timer.start(2000)  # تحقق كل ثانيتين
    
    def get_stylesheet(self) -> str:
        """الأسلوب البصري للتطبيق"""
        return """
            QMainWindow {
                background-color: #f5f5f5;
            }
            QGroupBox {
                font-weight: bold;
                border: 2px solid #cccccc;
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 3px 0 3px;
            }
            QLineEdit, QComboBox, QSpinBox {
                padding: 5px;
                border: 1px solid #cccccc;
                border-radius: 4px;
                background-color: white;
            }
            QPushButton {
                padding: 8px;
                border-radius: 4px;
                font-weight: bold;
            }
            QTextEdit {
                background-color: #1e1e1e;
                color: #00ff00;
                font-family: Courier New;
                padding: 5px;
            }
        """
    
    def load_config(self) -> dict:
        """تحميل الإعدادات من ملف JSON"""
        config_file = Path("config.json")
        if config_file.exists():
            with open(config_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {}
    
    def save_config(self):
        """حفظ الإعدادات"""
        config = {
            "jlink_speed": int(self.speed_combo.currentText()),
            "retry_count": self.retry_spinbox.value()
        }
        with open("config.json", 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=4, ensure_ascii=False)
    
    def check_jlink_connection(self):
        """التحقق من اتصال J-Link"""
        try:
            if self.jlink.is_connected():
                self.device_status_label.setText("متصل ✅")
                self.device_status_label.setStyleSheet("color: green; font-weight: bold;")
                info = self.jlink.get_device_info()
                self.device_info_label.setText(info)
            else:
                self.device_status_label.setText("غير متصل ❌")
                self.device_status_label.setStyleSheet("color: red; font-weight: bold;")
                self.device_info_label.setText("-")
        except Exception as e:
            logger.error(f"خطأ في التحقق من الاتصال: {e}")
            self.device_status_label.setText(f"خطأ: {str(e)[:20]}")
            self.device_status_label.setStyleSheet("color: orange; font-weight: bold;")
    
    def refresh_device_info(self):
        """تحديث معلومات الجهاز يدويًا"""
        self.check_jlink_connection()
        self.add_log("🔄 تم تحديث معلومات الجهاز")
    
    def browse_file(self):
        """استعراض واختيار ملف البرمجة"""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "اختر ملف البرمجة",
            "",
            "Hex Files (*.hex);;Binary Files (*.bin);;All Files (*.*)"
        )
        if file_path:
            self.file_input.setText(file_path)
            self.add_log(f"✅ تم اختيار الملف: {Path(file_path).name}")
    
    def add_log(self, message: str):
        """إضافة رسالة إلى منطقة السجلات"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_message = f"[{timestamp}] {message}"
        self.log_text.append(log_message)
        self.log_text.moveCursor(QTextCursor.End)
        logger.info(message)
    
    def start_programming(self):
        """بدء عملية البرمجة"""
        hex_file = self.file_input.text()
        
        if not hex_file:
            QMessageBox.warning(self, "تحذير", "يرجى اختيار ملف برمجة أولاً")
            return
        
        if not Path(hex_file).exists():
            QMessageBox.warning(self, "خطأ", "الملف المحدد غير موجود")
            return
        
        if not self.jlink.is_connected():
            QMessageBox.warning(self, "خطأ", "الجهاز غير متصل. يرجى التحقق من الاتصال")
            return
        
        # تحديث الإعدادات
        self.jlink.speed = int(self.speed_combo.currentText())
        self.save_config()
        
        # تعطيل الأزرار
        self.program_btn.setEnabled(False)
        self.stop_btn.setEnabled(True)
        
        # إنشاء thread جديد
        self.programmer_thread = ProgrammerThread(
            self.jlink,
            hex_file,
            verify=self.verify_checkbox.isChecked()
        )
        self.programmer_thread.progress.connect(self.progress_bar.setValue)
        self.programmer_thread.status.connect(self.update_status)
        self.programmer_thread.finished.connect(self.on_programming_finished)
        self.programmer_thread.start()
        
        self.add_log("🚀 بدأت عملية البرمجة...")
    
    def stop_programming(self):
        """إيقاف عملية البرمجة"""
        if self.programmer_thread:
            self.programmer_thread.stop()
            self.add_log("⏹️ تم إيقاف البرمجة")
            self.program_btn.setEnabled(True)
            self.stop_btn.setEnabled(False)
    
    def update_status(self, message: str):
        """تحديث حالة التقدم"""
        self.status_label.setText(message)
        self.add_log(message)
    
    def on_programming_finished(self, success: bool, message: str):
        """عند انتهاء البرمجة"""
        self.program_btn.setEnabled(True)
        self.stop_btn.setEnabled(False)
        
        if success:
            QMessageBox.information(self, "نجاح", message)
            self.progress_bar.setValue(100)
        else:
            QMessageBox.critical(self, "خطأ", message)
            self.progress_bar.setValue(0)
    
    def closeEvent(self, event):
        """عند إغلاق النافذة"""
        if self.programmer_thread and self.programmer_thread.isRunning():
            self.programmer_thread.stop()
            self.programmer_thread.wait()
        self.connection_timer.stop()
        self.save_config()
        event.accept()


def main():
    app = QApplication(sys.argv)
    window = NRF52ProgrammerGUI()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
