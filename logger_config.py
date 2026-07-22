#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Logger Configuration Module
إعداد نظام التسجيل
"""

import logging
import logging.handlers
from pathlib import Path
from datetime import datetime


def setup_logger(name: str) -> logging.Logger:
    """إعداد نظام التسجيل"""
    
    # إنشاء مجلد السجلات
    logs_dir = Path("logs")
    logs_dir.mkdir(exist_ok=True)
    
    # اسم ملف السجل
    log_file = logs_dir / f"programmer_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
    
    # إنشاء logger
    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)
    
    # مسح المعالجات السابقة
    logger.handlers.clear()
    
    # صيغة السجل
    formatter = logging.Formatter(
        '[%(asctime)s] %(levelname)-8s | %(name)s | %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # معالج الملف
    file_handler = logging.handlers.RotatingFileHandler(
        log_file,
        maxBytes=10*1024*1024,  # 10 MB
        backupCount=5,
        encoding='utf-8'
    )
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
    
    # معالج وحدة التحكم
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_formatter = logging.Formatter('%(levelname)s: %(message)s')
    console_handler.setFormatter(console_formatter)
    logger.addHandler(console_handler)
    
    return logger
