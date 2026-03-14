import sys
import requests
import time
import re
import logging
import os
import platform
import zipfile, io, shutil
import subprocess
import sqlite3
import pandas as pd
from urllib.parse import urlparse, parse_qs
from dotenv import load_dotenv
from random import randint
from pathlib import Path
import assemblyai as aai
from groq import Groq
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException

from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                             QHBoxLayout, QLabel, QLineEdit, QPushButton,
                             QTextEdit, QSpinBox, QProgressBar, QGroupBox,
                             QMessageBox, QFileDialog, QFrame, QTableWidget,
                             QTableWidgetItem, QHeaderView, QTabWidget, QScrollArea,
                             QDialog, QDialogButtonBox, QCheckBox, QStackedWidget,
                             QGraphicsDropShadowEffect, QSizePolicy)
from PyQt6.QtCore import (QThread, pyqtSignal, QTimer, Qt, QEvent, QPropertyAnimation,
                          QEasingCurve, QRect, QPoint, QSize, pyqtProperty, QSequentialAnimationGroup,
                          QParallelAnimationGroup)
from PyQt6.QtGui import (QIcon, QFont, QPalette, QColor, QTextCursor, QPainter,
                         QPen, QBrush, QLinearGradient, QRadialGradient, QConicalGradient,
                         QPixmap, QPainterPath, QPolygon, QFontDatabase)
from PyQt6.QtCore import QEventLoop
import hashlib
from supabase import create_client, Client
import secrets
import string
import webbrowser
from datetime import datetime, timedelta
import pyperclip
import math

# ================== LOGGING CONFIG ==================
logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] %(levelname)s: %(message)s",
    datefmt="%H:%M:%S"
)
logging.getLogger("assemblyai").setLevel(logging.ERROR)
logging.getLogger("google.genai").setLevel(logging.ERROR)
load_dotenv()

# ================== CONST ==================
BASE = "https://api-edu.go.vn/ioe-service/v2/game"
username_xpath = "/html/body/div[1]/div/div/div[2]/div/form/div[1]/div[1]/input"
password_xpath = "/html/body/div[1]/div/div/div[2]/div/form/div[1]/div[2]/div/input"
enter_xpath = "/html/body/div[1]/div/div/div[2]/div/form/div[1]/div[5]/button"
btn = [
    "/html/body/div[5]/div/div/div/div[1]/ul/li[5]/div/div/div[1]/div[2]/table/tbody/tr[2]/td[2]/a",
    "/html/body/div[5]/div/div/div/div[1]/ul/li[5]/div/div/div[1]/div[2]/table/tbody/tr[3]/td[2]/a",
    "/html/body/div[5]/div/div/div/div[1]/ul/li[5]/div/div/div[1]/div[2]/table/tbody/tr[4]/td[2]/a",
    "/html/body/div[5]/div/div/div/div[1]/ul/li[5]/div/div/div[1]/div[2]/table/tbody/tr[5]/td[2]/a"
]
btn_next = "/html/body/div[5]/div/div/div/div[1]/ul/li[5]/div/div/div[1]/div[1]/div/a[1]"
btn_remake = "/html/body/div[5]/div/div/div/div[1]/ul/li[5]/div/div/div[1]/div[1]/div/a[2]"
btn_confirm = "/html/body/div[5]/div/div/div/div[1]/ul/li[5]/div/div/div[1]/div[4]/div/div/div[3]/a[2]"
mark = "/html/body/div[5]/div/div/div/div[1]/ul/li[5]/div/div/div[1]/div[2]/table/tbody/tr[6]/td[4]"
close = "/html/body/div[8]/div/div/div[3]/div[2]/a"
os.environ["WDM_LOG_LEVEL"] = "0"

# ================== SUPABASE CONFIG ==================
SUPABASE_URL = "https://qxgrhqohuaxmlgyuxsgq.supabase.co"
SUPABASE_ANON_KEY = "sb_publishable_BD8PHyjJ6I6aUeKk6h5Ynw_P83GibWe"

# ================== DESIGN TOKENS ==================
class Colors:
    BG_DEEP       = "#080B0F"
    BG_BASE       = "#0D1117"
    BG_SURFACE    = "#161B22"
    BG_ELEVATED   = "#1C2128"
    BG_CARD       = "#21262D"
    BORDER        = "#30363D"
    BORDER_BRIGHT = "#58A6FF"

    NEON_GREEN    = "#39FF14"
    NEON_CYAN     = "#00F5FF"
    NEON_BLUE     = "#4FC3F7"
    NEON_ORANGE   = "#FF6D00"
    NEON_PINK     = "#FF006E"
    NEON_YELLOW   = "#FFD60A"

    ACCENT_PRIMARY   = "#39FF14"
    ACCENT_SECONDARY = "#00F5FF"
    ACCENT_DANGER    = "#FF006E"
    ACCENT_WARNING   = "#FF6D00"

    TEXT_PRIMARY  = "#E6EDF3"
    TEXT_SECONDARY = "#8B949E"
    TEXT_MUTED    = "#484F58"


# ================== ANIMATED WIDGETS ==================

class ParticleBackground(QWidget):
    """Animated particle background widget"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.setAttribute(Qt.WidgetAttribute.WA_NoSystemBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.particles = []
        self._init_particles()
        self._tick = 0
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._update)
        self.timer.start(50)

    def _init_particles(self):
        import random
        self.particles = []
        for _ in range(35):
            self.particles.append({
                'x': random.uniform(0, 1),
                'y': random.uniform(0, 1),
                'vx': random.uniform(-0.0008, 0.0008),
                'vy': random.uniform(-0.0006, 0.0006),
                'size': random.uniform(1, 3),
                'alpha': random.uniform(30, 130),
                'color': random.choice([
                    QColor(57, 255, 20),
                    QColor(0, 245, 255),
                    QColor(79, 195, 247),
                ])
            })

    def _update(self):
        self._tick += 1
        for p in self.particles:
            p['x'] += p['vx']
            p['y'] += p['vy']
            if p['x'] < 0: p['x'] = 1
            if p['x'] > 1: p['x'] = 0
            if p['y'] < 0: p['y'] = 1
            if p['y'] > 1: p['y'] = 0
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        # Draw connections between close particles
        for i, p1 in enumerate(self.particles):
            for p2 in self.particles[i+1:]:
                dx = (p1['x'] - p2['x']) * w
                dy = (p1['y'] - p2['y']) * h
                dist = math.sqrt(dx*dx + dy*dy)
                if dist < 120:
                    alpha = int(50 * (1 - dist / 120))
                    color = QColor(57, 255, 20, alpha)
                    painter.setPen(QPen(color, 0.5))
                    painter.drawLine(
                        int(p1['x']*w), int(p1['y']*h),
                        int(p2['x']*w), int(p2['y']*h)
                    )
        # Draw particles
        for p in self.particles:
            c = QColor(p['color'])
            c.setAlpha(int(p['alpha']))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QBrush(c))
            px, py = int(p['x']*w), int(p['y']*h)
            painter.drawEllipse(px - int(p['size']), py - int(p['size']),
                                int(p['size']*2), int(p['size']*2))
        painter.end()


class GlowLabel(QLabel):
    """Label with animated neon glow"""
    def __init__(self, text="", glow_color="#39FF14", parent=None):
        super().__init__(text, parent)
        self.glow_color = QColor(glow_color)
        self._glow_radius = 15
        self._setup_glow()

    def _setup_glow(self):
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(self._glow_radius)
        shadow.setColor(self.glow_color)
        shadow.setOffset(0, 0)
        self.setGraphicsEffect(shadow)
        # Pulse animation
        self._anim = QPropertyAnimation(shadow, b"blurRadius")
        self._anim.setDuration(1800)
        self._anim.setStartValue(8)
        self._anim.setEndValue(25)
        self._anim.setEasingCurve(QEasingCurve.Type.SineCurve)
        self._anim.setLoopCount(-1)
        self._anim.start()


class NeonButton(QPushButton):
    """Button with neon glow and hover animation"""
    def __init__(self, text="", color="#39FF14", parent=None):
        super().__init__(text, parent)
        self.neon_color = color
        self._base_color = color
        self._pressed = False
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self._setup_style()
        self._setup_glow()

    def _setup_glow(self):
        self._shadow = QGraphicsDropShadowEffect(self)
        self._shadow.setBlurRadius(10)
        self._shadow.setColor(QColor(self.neon_color))
        self._shadow.setOffset(0, 0)
        self.setGraphicsEffect(self._shadow)

    def _setup_style(self):
        c = QColor(self.neon_color)
        r, g, b = c.red(), c.green(), c.blue()
        self.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(x1:0,y1:0,x2:0,y2:1,
                    stop:0 rgba({r},{g},{b},40), stop:1 rgba({r},{g},{b},15));
                color: {self.neon_color};
                border: 1.5px solid {self.neon_color};
                border-radius: 8px;
                padding: 10px 22px;
                font-family: 'Courier New', monospace;
                font-size: 12px;
                font-weight: bold;
                letter-spacing: 1px;
                text-transform: uppercase;
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0,y1:0,x2:0,y2:1,
                    stop:0 rgba({r},{g},{b},90), stop:1 rgba({r},{g},{b},50));
                border: 1.5px solid white;
                color: white;
            }}
            QPushButton:pressed {{
                background: rgba({r},{g},{b},120);
            }}
            QPushButton:disabled {{
                background: rgba(50,50,50,80);
                color: #484F58;
                border: 1.5px solid #30363D;
            }}
        """)

    def enterEvent(self, event):
        if self.isEnabled():
            anim = QPropertyAnimation(self._shadow, b"blurRadius")
            anim.setDuration(200)
            anim.setStartValue(10)
            anim.setEndValue(28)
            anim.start()
            self._hover_anim = anim
        super().enterEvent(event)

    def leaveEvent(self, event):
        anim = QPropertyAnimation(self._shadow, b"blurRadius")
        anim.setDuration(300)
        anim.setStartValue(28)
        anim.setEndValue(10)
        anim.start()
        self._leave_anim = anim
        super().leaveEvent(event)


class AnimatedProgressBar(QWidget):
    """Custom neon progress bar with shimmer"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self._value = 0
        self._shimmer = 0
        self.setFixedHeight(14)
        self._shimmer_timer = QTimer(self)
        self._shimmer_timer.timeout.connect(self._tick_shimmer)
        self._shimmer_timer.start(30)

    def _tick_shimmer(self):
        self._shimmer = (self._shimmer + 3) % 200
        self.update()

    def setValue(self, v):
        self._value = max(0, min(100, v))
        self.update()

    def value(self):
        return self._value

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        # Background track
        painter.setBrush(QBrush(QColor(22, 27, 34)))
        painter.setPen(QPen(QColor(48, 54, 61), 1))
        painter.drawRoundedRect(0, 0, w, h, 7, 7)
        if self._value > 0:
            fill_w = int(w * self._value / 100)
            # Gradient fill
            grad = QLinearGradient(0, 0, fill_w, 0)
            grad.setColorAt(0.0, QColor(0, 180, 40))
            grad.setColorAt(0.5, QColor(57, 255, 20))
            grad.setColorAt(1.0, QColor(0, 245, 255))
            painter.setBrush(QBrush(grad))
            painter.setPen(Qt.PenStyle.NoPen)
            path = QPainterPath()
            path.addRoundedRect(1, 1, fill_w-2, h-2, 6, 6)
            painter.drawPath(path)
            # Shimmer overlay
            s_x = (self._shimmer / 200) * (fill_w + 80) - 40
            shimmer_grad = QLinearGradient(s_x - 30, 0, s_x + 30, 0)
            shimmer_grad.setColorAt(0.0, QColor(255, 255, 255, 0))
            shimmer_grad.setColorAt(0.5, QColor(255, 255, 255, 55))
            shimmer_grad.setColorAt(1.0, QColor(255, 255, 255, 0))
            painter.setBrush(QBrush(shimmer_grad))
            painter.drawPath(path)
            # Glow edge
            glow_grad = QLinearGradient(fill_w-6, 0, fill_w+6, 0)
            glow_grad.setColorAt(0, QColor(57, 255, 20, 180))
            glow_grad.setColorAt(1, QColor(57, 255, 20, 0))
            painter.setBrush(QBrush(glow_grad))
            painter.drawRect(max(0, fill_w-8), 0, 12, h)
        painter.end()


class CircularCountdown(QWidget):
    """Circular countdown timer with neon animation"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self._total = 60
        self._remaining = 0
        self._angle_offset = 0
        self.setFixedSize(120, 120)
        self.setVisible(False)
        self._spin_timer = QTimer(self)
        self._spin_timer.timeout.connect(self._spin)
        self._spin_timer.start(30)

    def _spin(self):
        self._angle_offset = (self._angle_offset + 2) % 360
        self.update()

    def setTime(self, remaining, total=None):
        self._remaining = remaining
        if total:
            self._total = total
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        cx, cy, r = w//2, h//2, min(w,h)//2 - 8
        # Background circle
        painter.setPen(QPen(QColor(48, 54, 61), 4))
        painter.setBrush(QBrush(QColor(22, 27, 34)))
        painter.drawEllipse(cx-r, cy-r, r*2, r*2)
        if self._total > 0 and self._remaining > 0:
            # Progress arc
            span = int(360 * self._remaining / self._total)
            grad = QConicalGradient(cx, cy, -90 + self._angle_offset)
            grad.setColorAt(0.0, QColor(57, 255, 20))
            grad.setColorAt(0.5, QColor(0, 245, 255))
            grad.setColorAt(1.0, QColor(57, 255, 20, 50))
            pen = QPen(QBrush(grad), 5)
            pen.setCapStyle(Qt.PenCapStyle.RoundCap)
            painter.setPen(pen)
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawArc(cx-r, cy-r, r*2, r*2, (90)*16, -span*16)
        # Center text
        painter.setPen(QPen(QColor(230, 237, 243)))
        painter.setFont(QFont("Courier New", 14, QFont.Weight.Bold))
        painter.drawText(QRect(0, 0, w, h), Qt.AlignmentFlag.AlignCenter,
                         str(self._remaining) if self._remaining > 0 else "")
        # Sub text
        painter.setFont(QFont("Courier New", 7))
        painter.setPen(QPen(QColor(139, 148, 158)))
        painter.drawText(QRect(0, cy+10, w, 20), Qt.AlignmentFlag.AlignCenter, "GIÂY")
        painter.end()


class NeonGroupBox(QGroupBox):
    """Group box with animated neon border"""
    def __init__(self, title="", color="#39FF14", parent=None):
        super().__init__(title, parent)
        c = QColor(color)
        r, g, b = c.red(), c.green(), c.blue()
        self.setStyleSheet(f"""
            QGroupBox {{
                color: {color};
                border: 1px solid rgba({r},{g},{b},80);
                border-radius: 10px;
                margin-top: 14px;
                padding-top: 14px;
                background: qlineargradient(x1:0,y1:0,x2:0,y2:1,
                    stop:0 rgba(28,33,40,220), stop:1 rgba(13,17,23,220));
                font-family: 'Courier New';
                font-size: 12px;
                font-weight: bold;
                letter-spacing: 2px;
            }}
            QGroupBox::title {{
                subcontrol-origin: margin;
                subcontrol-position: top left;
                left: 14px;
                padding: 0 8px;
                color: {color};
                background: transparent;
            }}
        """)
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(18)
        shadow.setColor(QColor(r, g, b, 60))
        shadow.setOffset(0, 0)
        self.setGraphicsEffect(shadow)


class ScanlineWidget(QWidget):
    """CRT scanline overlay effect"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self._offset = 0
        t = QTimer(self)
        t.timeout.connect(self._tick)
        t.start(40)

    def _tick(self):
        self._offset = (self._offset + 1) % 4
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        painter.setPen(QPen(QColor(0, 0, 0, 18)))
        y = self._offset
        while y < h:
            painter.drawLine(0, y, w, y)
            y += 4
        # Vignette
        vign = QRadialGradient(w/2, h/2, max(w,h)*0.7)
        vign.setColorAt(0, QColor(0, 0, 0, 0))
        vign.setColorAt(1, QColor(0, 0, 0, 60))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(vign))
        painter.drawRect(0, 0, w, h)
        painter.end()


class AnimatedTabBar(QTabWidget):
    """QTabWidget with styled neon tabs"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet("""
            QTabWidget::pane {
                border: 1px solid rgba(57,255,20,30);
                border-radius: 10px;
                background: rgba(13,17,23,240);
                top: -1px;
            }
            QTabBar::tab {
                background: rgba(22,27,34,200);
                color: #8B949E;
                border: 1px solid rgba(48,54,61,150);
                border-bottom: none;
                border-radius: 8px 8px 0 0;
                padding: 10px 18px;
                margin-right: 3px;
                font-family: 'Courier New';
                font-size: 11px;
                font-weight: bold;
                letter-spacing: 1px;
                min-width: 130px;
            }
            QTabBar::tab:selected {
                background: qlineargradient(x1:0,y1:0,x2:0,y2:1,
                    stop:0 rgba(57,255,20,25), stop:1 rgba(13,17,23,240));
                color: #39FF14;
                border: 1px solid rgba(57,255,20,80);
                border-bottom: 1px solid rgba(13,17,23,240);
            }
            QTabBar::tab:hover:!selected {
                background: rgba(30,36,44,200);
                color: #E6EDF3;
                border-color: rgba(57,255,20,40);
            }
        """)


class StatusIndicator(QWidget):
    """Pulsing status dot"""
    def __init__(self, color="#39FF14", parent=None):
        super().__init__(parent)
        self.setFixedSize(12, 12)
        self._color = QColor(color)
        self._glow = 0
        self._dir = 1
        t = QTimer(self)
        t.timeout.connect(self._pulse)
        t.start(30)

    def _pulse(self):
        self._glow += self._dir * 3
        if self._glow >= 120: self._dir = -1
        if self._glow <= 0: self._dir = 1
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        c = QColor(self._color)
        c.setAlpha(60 + self._glow)
        painter.setBrush(QBrush(c))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(1, 1, 10, 10)
        c2 = QColor(self._color)
        painter.setBrush(QBrush(c2))
        painter.drawEllipse(3, 3, 6, 6)
        painter.end()


# ================== BACKEND (UNCHANGED) ==================

class SupabaseManager:
    def __init__(self):
        self.client = create_client(SUPABASE_URL, SUPABASE_ANON_KEY)
        self.supabase: Client = None
        self.connect()

    def connect(self):
        try:
            if SUPABASE_URL and SUPABASE_ANON_KEY:
                self.supabase = create_client(SUPABASE_URL, SUPABASE_ANON_KEY)
                return True
            return False
        except Exception:
            return False

    def ensure_connected(self) -> bool:
        if self.supabase is None:
            return bool(self.connect())
        return True

    def add_question(self, question_text, answer, question_type, confirmed_correct=False):
        try:
            question_hash = hashlib.md5(question_text.strip().lower().encode()).hexdigest()
            existing = self.supabase.table("questions").select("*").eq("question_hash", question_hash).eq("answer", answer).execute()
            if existing.data:
                self.supabase.table("questions").update({
                    "usage_count": existing.data[0]["usage_count"] + 1,
                    "last_used": time.strftime('%Y-%m-%d %H:%M:%S'),
                    "confirmed_correct": confirmed_correct or existing.data[0]["confirmed_correct"]
                }).eq("id", existing.data[0]["id"]).execute()
                return True
            else:
                question_data = {
                    "question_text": question_text,
                    "question_hash": question_hash,
                    "answer": answer,
                    "question_type": question_type,
                    "confirmed_correct": confirmed_correct,
                    "usage_count": 1,
                    "last_used": time.strftime('%Y-%m-%d %H:%M:%S'),
                    "created_at": time.strftime('%Y-%m-%d %H:%M:%S')
                }
                self.supabase.table("questions").insert(question_data).execute()
                return True
        except Exception:
            return False

    def get_answer(self, question_text, question_type):
        try:
            question_hash = hashlib.md5(question_text.strip().lower().encode()).hexdigest()
            result = self.supabase.table("questions").select("*").eq("question_hash", question_hash).eq("question_type", question_type).execute()
            if not result.data:
                result = self.supabase.table("questions").select("*").ilike("question_text", f"%{question_text}%").eq("question_type", question_type).execute()
            if result.data:
                questions = sorted(result.data, key=lambda x: (x["confirmed_correct"], x["usage_count"]), reverse=True)
                question = questions[0]
                try:
                    self.supabase.table("questions").update({
                        "usage_count": question["usage_count"] + 1,
                        "last_used": time.strftime('%Y-%m-%d %H:%M:%S')
                    }).eq("id", question["id"]).execute()
                except:
                    pass
                return question["answer"], question["confirmed_correct"]
            return None, False
        except Exception:
            return None, False

    def confirm_answer(self, question_text, answer):
        try:
            question_hash = hashlib.md5(question_text.strip().lower().encode()).hexdigest()
            result = self.supabase.table("questions").update({
                "confirmed_correct": True,
                "last_used": time.strftime('%Y-%m-%d %H:%M:%S')
            }).eq("question_hash", question_hash).eq("answer", answer).execute()
            return len(result.data) > 0
        except Exception:
            return False

    def delete_wrong_answer(self, question_text, wrong_answer):
        try:
            question_hash = hashlib.md5(question_text.strip().lower().encode()).hexdigest()
            result = self.supabase.table("questions").delete().eq("question_hash", question_hash).eq("answer", wrong_answer).eq("confirmed_correct", False).execute()
            if result.data:
                return True
            return False
        except Exception:
            return False


class ChromeDriverManager:
    def __init__(self):
        self.driver_dir = os.path.dirname(os.path.abspath(__file__))
        self.driver_path = os.path.join(self.driver_dir, "chromedriver.exe")

    def get_chrome_version(self):
        try:
            result = subprocess.run(
                ['reg', 'query', r'HKEY_CURRENT_USER\Software\Google\Chrome\BLBeacon', '/v', 'version'],
                capture_output=True, text=True, creationflags=subprocess.CREATE_NO_WINDOW
            )
            version = result.stdout.strip().split()[-1]
            return version
        except Exception:
            return None

    def get_major_version(self, version):
        return version.split('.')[0] if version else None

    def setup_driver(self):
        if os.path.exists(self.driver_path):
            return self.driver_path
        version = self.get_chrome_version()
        major = self.get_major_version(version)
        if not major:
            raise Exception("Không phát hiện được phiên bản Chrome.")
        url = f"https://googlechromelabs.github.io/chrome-for-testing/LATEST_RELEASE_{major}"
        driver_version = requests.get(url, timeout=10).text.strip()
        zip_url = f"https://edgedl.me.gvt1.com/edgedl/chrome/chrome-for-testing/{driver_version}/win32/chromedriver-win32.zip"
        print("📥 Đang tải ChromeDriver:", driver_version)
        r = requests.get(zip_url, timeout=20)
        temp_dir = os.path.join(self.driver_dir, "tmp_driver")
        os.makedirs(temp_dir, exist_ok=True)
        with zipfile.ZipFile(io.BytesIO(r.content)) as z:
            z.extractall(temp_dir)
        extracted_path = os.path.join(temp_dir, "chromedriver-win32", "chromedriver.exe")
        if not os.path.exists(extracted_path):
            raise Exception("Không tìm thấy file chromedriver.exe sau khi giải nén!")
        shutil.move(extracted_path, self.driver_path)
        shutil.rmtree(temp_dir, ignore_errors=True)
        return self.driver_path


# ================== IOE WORKER (UNCHANGED) ==================

class IOEWorker(QThread):
    log_signal = pyqtSignal(str, str)
    progress_signal = pyqtSignal(int)
    countdown_signal = pyqtSignal(int)
    round_progress_signal = pyqtSignal(int, int)
    finished_signal = pyqtSignal(bool)
    submit_now_signal = pyqtSignal()
    question_answer_signal = pyqtSignal(str, str, int)
    login_status_signal = pyqtSignal(bool, str)
    manual_login_required_signal = pyqtSignal()
    manual_login_completed_signal = pyqtSignal()

    def __init__(self, username, password, min_score, finish_delay_min, finish_delay_max, total_rounds, extra_exercises=0, user_groq_key=None, user_aai_key=None):
        super().__init__()
        self.username = username
        self.password = password
        self.min_score = min_score
        self.finish_delay_min = finish_delay_min
        self.finish_delay_max = finish_delay_max
        self.total_rounds = total_rounds
        self.extra_exercises = extra_exercises
        self.user_groq_key = user_groq_key
        self.user_aai_key = user_aai_key
        self._is_running = True
        self._submit_now = False
        self.current_answers = []
        self.current_tokenrq = None
        self.current_examKey = None
        self.supabase = SupabaseManager()
        self.driver = None

    def stop(self):
        self._is_running = False
        if self.driver:
            try:
                self.driver.quit()
            except:
                pass

    def submit_now(self):
        self._submit_now = True

    def log(self, message, color="#f8f8f2"):
        self.log_signal.emit(message, color)

    def setup_chrome_driver(self):
        try:
            driver_manager = ChromeDriverManager()
            final_driver_path = driver_manager.setup_driver()
            options = Options()
            options.add_argument('--disable-blink-features=AutomationControlled')
            options.add_experimental_option("excludeSwitches", ["enable-automation"])
            options.add_experimental_option('useAutomationExtension', False)
            options.add_argument('--disable-popup-blocking')
            options.add_argument('--disable-notifications')
            options.add_argument('--disable-extensions')
            options.add_argument('--window-size=1920,1080')
            service = Service(final_driver_path)
            driver = webdriver.Chrome(service=service, options=options)
            driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            self.log(f"✅ Thiết lập ChromeDriver thành công", "#39FF14")
            return driver
        except Exception as e:
            self.log(f"❌ Lỗi khi thiết lập ChromeDriver: {e}", "#FF006E")
            raise

    def handle_popups(self, driver):
        try:
            popup_selectors = [
                "div[class*='popup']", "div[class*='modal']", "div[class*='overlay']",
                "div[id*='popup']", "div[id*='modal']", "button[class*='close']",
                "span[class*='close']", "a[class*='close']"
            ]
            for selector in popup_selectors:
                try:
                    popups = driver.find_elements(By.CSS_SELECTOR, selector)
                    for popup in popups:
                        if popup.is_displayed():
                            driver.execute_script("arguments[0].style.display = 'none';", popup)
                except:
                    continue
        except Exception:
            pass

    def get_link_with_retry(self, driver, i, max_retries=3):
        for attempt in range(max_retries):
            try:
                link = self.get_link(driver, i)
                if link and "ioe.vn" in link:
                    return link
                else:
                    time.sleep(3)
            except Exception:
                time.sleep(3)
        return ""

    def audio_to_text(self, url: str) -> str:
        if self.user_aai_key:
            aai.settings.api_key = self.user_aai_key
        else:
            self.log("⚠️ Không có AssemblyAI API Key, bỏ qua câu hỏi nghe", "#FF6D00")
            return ""
        try:
            config = aai.TranscriptionConfig(speech_model=aai.SpeechModel.universal)
            transcriber = aai.Transcriber(config=config)
            transcript = transcriber.transcribe(url)
            while transcript.status in ["queued", "processing"] and self._is_running:
                time.sleep(1)
                transcript = transcriber.get_transcript(transcript.id)
            if transcript.status == "error":
                raise RuntimeError(f"Transcription failed: {transcript.error}")
            text = transcript.text.strip().lower()
            text = re.sub(r'[^\w\s]', '', text)
            return text
        except Exception as e:
            self.log(f"❌ Lỗi xử lý audio: {e}", "#FF006E")
            return ""
        finally:
            aai.settings.api_key = None

    def fill_mask_with_groq(self, masked_sentence: str, audio_transcript: str = "", retry_feedback: str = "") -> str:
        if not retry_feedback:
            cached_answer, confirmed = self.supabase.get_answer(masked_sentence, 2)
            if cached_answer and confirmed:
                return cached_answer
        if not self.user_groq_key:
            self.log("⚠️ Không có Groq API Key, bỏ qua câu hỏi fill-in-the-blank", "#FF6D00")
            return ""
        star_count = masked_sentence.count('*')
        if audio_transcript:
            system_prompt = (
                "You are an automatic answer generator for English listening fill-in-the-blank questions.\n"
                "You MUST strictly follow all rules below.\n\n"
                "RULES:\n"
                "- The transcript is the correct full sentence.\n"
                "- The question sentence contains '*' characters.\n"
                "- Your task is to extract ONLY the letters hidden by '*'.\n"
                "- Output ONLY letters (A-Z or a-z).\n"
                "- Do NOT repeat the transcript.\n"
                "- Do NOT repeat the question.\n"
                "- Do NOT explain.\n"
                "- Do NOT add spaces or punctuation.\n"
                "- The output length MUST equal the number of '*' characters.\n"
                "- Any extra character makes the answer WRONG.\n\n"
                "FINAL OUTPUT:\n"
                "Return ONLY the answer."
            )
            user_prompt = f"Original sentence: \"{masked_sentence}\"\nTranscript: \"{audio_transcript}\"\nRequired length: {star_count} characters"
        else:
            system_prompt = (
                "You are an automatic answer generator for English fill-in-the-blank questions.\n"
                "You MUST follow the rules strictly.\n\n"
                "RULES:\n"
                "- Output ONLY the missing characters that replace '*'.\n"
                "- Output ONLY letters (a-z or A-Z).\n"
                "- Do NOT repeat the question.\n"
                "- Do NOT explain.\n"
                "- Do NOT add spaces or punctuation.\n"
                "- The output length MUST equal the number of '*' characters.\n"
                "FINAL OUTPUT:\n"
                "Return ONLY the answer."
            )
            user_prompt = f"Sentence: \"{masked_sentence}\"\nRequired length: {star_count} characters"
        try:
            client = Groq(api_key=self.user_groq_key)
            chat_completion = client.chat.completions.create(
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                model="moonshotai/kimi-k2-instruct",
                temperature=0.2 if retry_feedback else 0.1,
                max_tokens=15,
                top_p=1,
                stream=False,
                stop=None,
            )
            ans = chat_completion.choices[0].message.content.strip().lower()
            return ans
        except Exception as e:
            self.log(f"❌ Lỗi Groq API: {e}", "#FF006E")
            return ""

    def fill_from_audio(self, masked_sentence: str, audio_transcript: str) -> str:
        return self.fill_mask_with_groq(masked_sentence, audio_transcript)

    def get_audio_url_from_question(self, q: dict) -> str | None:
        description_content = q.get("Description", {}).get("content")
        if description_content and isinstance(description_content, str) and (
                description_content.endswith(".mp3") or "audio" in description_content.lower()):
            return description_content
        for key in ["audio", "audioUrl", "soundUrl", "file_audio"]:
            if q.get(key):
                return q[key]
        return None

    def get_token_from_url(self, url: str) -> str:
        try:
            q = parse_qs(urlparse(url).query)
            return q.get("token", [None])[0]
        except Exception:
            return None

    def post_json(self, path: str, payload: dict) -> dict:
        url = f"{BASE}/{path}"
        r = requests.post(url, json=payload, timeout=15)
        try:
            return r.json()
        except:
            return {"raw": r.text, "status": r.status_code}

    def get_info(self, token: str) -> dict:
        payload = {"IPClient": "", "api_key": "gameioe", "deviceId": "",
                   "serviceCode": "IOE", "token": token}
        return self.post_json("getinfo", payload)

    def start_game(self, token: str, examKey: str) -> dict:
        payload = {"api_key": "gameioe", "serviceCode": "IOE", "token": token,
                   "gameId": 0, "examKey": examKey, "deviceId": "", "IPClient": ""}
        return self.post_json("startgame", payload)

    def answer_check(self, token: str, examKey: str, questId: int, point: int, ans_value: str) -> dict:
        payload = {"api_key": "gameioe", "serviceCode": "IOE", "token": token,
                   "examKey": examKey, "ans": {"questId": questId, "point": point, "ans": ans_value},
                   "IPClient": "", "deviceId": ""}
        return self.post_json("answercheck", payload)

    def finish_game(self, token: str, examKey: str, answers: list) -> dict:
        payload = {"api_key": "gameioe", "token": token, "serviceCode": "IOE",
                   "examKey": examKey, "ans": answers, "IPClient": "", "deviceId": ""}
        return requests.post(f"{BASE}/finishgame", json=payload, timeout=15).json()

    def join_order_true(self, arr):
        return " ".join([x.get("content", "") for x in sorted(arr, key=lambda a: a.get("orderTrue", 0))])

    def pipe_order_true(self, arr):
        sorted_arr = sorted(arr, key=lambda a: a.get("orderTrue", 0))
        if len(sorted_arr) > 10:
            sorted_arr = sorted_arr[:-1]
        return "|".join([x.get("content", "") for x in sorted_arr if x.get("content")])

    def pair_text_image(self, q):
        t = q.get("content", {}).get("content", "")
        img = q.get("ans", [{}])[0].get("content", "")
        return f"{t}|{img}"

    def build_bank(self, info):
        return [x.get("ans", "").lower() for x in (info.get("data", {}).get("game", {}).get("ans") or []) if x.get("ans")]

    def enhanced_build_bank(self, info):
        word_bank = []
        game_ans = info.get("data", {}).get("game", {}).get("ans") or []
        for x in game_ans:
            if x.get("ans"):
                word = x.get("ans", "").lower().strip()
                if word and word not in word_bank:
                    word_bank.append(word)
        questions = info.get("data", {}).get("game", {}).get("question") or []
        for q in questions:
            if q.get("type") == 2:
                ans_list = q.get("ans", [])
                for ans_item in ans_list:
                    content = ans_item.get("content", "").lower().strip()
                    if content and content not in word_bank:
                        word_bank.append(content)
        return word_bank

    def run_automation(self, link: str, delay: float = 0.6):
        if not self._is_running: return
        token = self.get_token_from_url(link)
        if not token: return
        info = self.get_info(token)
        if not info.get("IsSuccessed"): return
        self.current_tokenrq = info["data"]["token"]
        self.current_examKey = info["data"]["game"]["examKey"]
        questions = info["data"]["game"]["question"] or []
        sres = self.start_game(self.current_tokenrq, self.current_examKey)
        if not sres.get("IsSuccessed"): return
        word_bank = self.enhanced_build_bank(info)
        answers, TF = [], ["True", "False"]
        for idx, q in enumerate(questions):
            if not self._is_running: return
            qid, qtype, point = q["id"], q.get("type"), q.get("Point", 10)
            masked_raw = q.get("content", {}).get("content", "")
            chosen = ""
            cached_answer, confirmed = self.supabase.get_answer(masked_raw, qtype)
            if cached_answer:
                time.sleep(delay)
                resp = self.answer_check(self.current_tokenrq, self.current_examKey, qid, point, cached_answer)
                dp = resp.get("data", {}).get("point", 0)
                if dp >= point:
                    chosen = cached_answer
                    self.question_answer_signal.emit(masked_raw, chosen, dp)
                    if not confirmed:
                        self.supabase.confirm_answer(masked_raw, chosen)
                else:
                    self.supabase.delete_wrong_answer(masked_raw, cached_answer)
            if not chosen:
                if qtype == 5:
                    chosen = "|".join(list(self.join_order_true(q.get("ans", []))))
                    self.question_answer_signal.emit(masked_raw, chosen, 10)
                elif qtype == 7:
                    chosen = self.pair_text_image(q)
                    self.question_answer_signal.emit(masked_raw, chosen, 10)
                elif qtype == 3:
                    chosen = self.pipe_order_true(q.get("ans", []))
                    if masked_raw == "She didn't take an umbrella so she got wet.":
                        chosen = "because|she"
                    self.question_answer_signal.emit(masked_raw, chosen, 10)
                elif qtype == 2:
                    audio_url = self.get_audio_url_from_question(q)
                    if audio_url:
                        try:
                            transcript = self.audio_to_text(audio_url)
                            if transcript:
                                chosen = self.fill_from_audio(masked_raw, transcript)
                                if chosen:
                                    time.sleep(delay)
                                    resp = self.answer_check(self.current_tokenrq, self.current_examKey, qid, point, chosen)
                                    dp = resp.get("data", {}).get("point", 0)
                                    self.question_answer_signal.emit(masked_raw, chosen, dp)
                                    if dp >= point:
                                        self.supabase.add_question(masked_raw, chosen, qtype, confirmed_correct=True)
                            else:
                                self.question_answer_signal.emit(masked_raw, "[Bỏ qua - thiếu AAI key]", 0)
                        except Exception as e:
                            self.question_answer_signal.emit(masked_raw, f"[Lỗi audio: {e}]", 0)
                    else:
                        if len(word_bank) >= len(questions):
                            suitable_words = [w for w in word_bank if len(w) == q.get("numTChar", 0)]
                            found = False
                            for word in suitable_words:
                                if not self._is_running: return
                                time.sleep(delay)
                                resp = self.answer_check(self.current_tokenrq, self.current_examKey, qid, point, word)
                                dp = resp.get("data", {}).get("point", 0)
                                if dp >= point:
                                    chosen = word
                                    self.question_answer_signal.emit(masked_raw, chosen, dp)
                                    self.supabase.add_question(masked_raw, chosen, qtype, confirmed_correct=True)
                                    found = True
                                    break
                                else:
                                    self.question_answer_signal.emit(masked_raw, f"[Thử: {word}]", dp)
                            if not found and word_bank:
                                for word in word_bank:
                                    if not self._is_running: return
                                    if word in suitable_words: continue
                                    time.sleep(delay)
                                    resp = self.answer_check(self.current_tokenrq, self.current_examKey, qid, point, word)
                                    dp = resp.get("data", {}).get("point", 0)
                                    if dp >= point:
                                        chosen = word
                                        self.question_answer_signal.emit(masked_raw, chosen, dp)
                                        self.supabase.add_question(masked_raw, chosen, qtype, confirmed_correct=True)
                                        found = True
                                        break
                                    else:
                                        self.question_answer_signal.emit(masked_raw, f"[Thử: {word}]", dp)
                            if not found:
                                self.question_answer_signal.emit(masked_raw, "[Không tìm được đáp án]", 0)
                        else:
                            if self.user_groq_key:
                                groq_answer = self.fill_mask_with_groq(masked_raw)
                                if groq_answer:
                                    time.sleep(delay)
                                    resp = self.answer_check(self.current_tokenrq, self.current_examKey, qid, point, groq_answer)
                                    chosen = groq_answer
                                    dp = resp.get("data", {}).get("point", 0)
                                    self.question_answer_signal.emit(masked_raw, chosen, dp)
                                    if dp >= point:
                                        self.supabase.confirm_answer(masked_raw, chosen)
                                else:
                                    self.question_answer_signal.emit(masked_raw, "[Groq không trả lời]", 0)
                            else:
                                self.question_answer_signal.emit(masked_raw, "[Bỏ qua - thiếu Groq key]", 0)
                elif qtype == 8:
                    if self.user_groq_key:
                        chosen = self.fill_mask_with_groq(masked_raw)
                        if chosen:
                            time.sleep(delay)
                            resp = self.answer_check(self.current_tokenrq, self.current_examKey, qid, point, chosen)
                            dp = resp.get("data", {}).get("point", 0)
                            self.question_answer_signal.emit(masked_raw, chosen, dp)
                            if dp >= point:
                                self.supabase.confirm_answer(masked_raw, chosen)
                        else:
                            self.question_answer_signal.emit(masked_raw, "[Groq không trả lời]", 0)
                    else:
                        self.question_answer_signal.emit(masked_raw, "[Bỏ qua - thiếu Groq key]", 0)
                elif qtype in (1, 10):
                    opts = [o.get("content") for o in (q.get("ans") or []) if o.get("content")]
                    candidates = opts if opts else TF
                    found = False
                    for cand in candidates:
                        if not self._is_running: return
                        time.sleep(delay)
                        resp = self.answer_check(self.current_tokenrq, self.current_examKey, qid, point, cand)
                        dp = resp.get("data", {}).get("point", 0)
                        if dp >= point:
                            chosen = cand
                            self.question_answer_signal.emit(masked_raw, chosen, dp)
                            found = True
                            break
                        else:
                            self.question_answer_signal.emit(masked_raw, f"[Thử: {cand}]", dp)
                    if not found:
                        self.question_answer_signal.emit(masked_raw, "[Không tìm được đáp án]", 0)
            answers.append({"questId": qid, "ans": chosen, "Point": point})
        self.current_answers = [a for a in answers if a.get("ans")]
        wait_time = randint(self.finish_delay_min, self.finish_delay_max)
        for remaining in range(wait_time, 0, -1):
            if not self._is_running: return
            if self._submit_now:
                self._submit_now = False
                break
            self.countdown_signal.emit(remaining)
            time.sleep(1)
        self.countdown_signal.emit(0)
        self.submit_current_answers()

    def submit_current_answers(self):
        if self.current_tokenrq and self.current_examKey and self.current_answers:
            self.finish_game(self.current_tokenrq, self.current_examKey, self.current_answers)
            self.current_answers = []
            self.current_tokenrq = None
            self.current_examKey = None

    def login(self, driver):
        try:
            WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.XPATH, username_xpath)))
            driver.find_element(By.XPATH, username_xpath).send_keys(self.username)
            driver.find_element(By.XPATH, password_xpath).send_keys(self.password)
            driver.find_element(By.XPATH, enter_xpath).send_keys(Keys.RETURN)
            time.sleep(2)
            return True
        except TimeoutException:
            self.log("❌ Lỗi đăng nhập: Không tìm thấy trường nhập liệu", "#FF006E")
            return False

    def get_link(self, driver, i):
        try:
            self.handle_popups(driver)
            btn_element = WebDriverWait(driver, 20).until(
                EC.element_to_be_clickable((By.XPATH, btn[i]))
            )
            driver.execute_script("""
                arguments[0].scrollIntoView({behavior:'smooth',block:'center',inline:'center'});
            """, btn_element)
            time.sleep(2)
            driver.execute_script("arguments[0].click();", btn_element)
            WebDriverWait(driver, 20).until(
                lambda d: d.current_url != "https://ioe.vn/tu-luyen" and "ioe.vn" in d.current_url
            )
            link = driver.current_url
            driver.back()
            WebDriverWait(driver, 20).until(
                lambda d: d.current_url == "https://ioe.vn/tu-luyen"
            )
            time.sleep(3)
            return link
        except Exception:
            return ""

    def submit_task(self, driver):
        try:
            WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.XPATH, btn_next))).click()
            WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.XPATH, btn_confirm))).click()
            WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.XPATH, close))).click()
            time.sleep(1)
            try: driver.refresh()
            except: pass
            time.sleep(1)
            return self.get_point(driver)
        except Exception:
            return None

    def reset_task(self, driver):
        try:
            WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.XPATH, btn_remake))).click()
            WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.XPATH, btn_confirm))).click()
            WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.XPATH, close))).click()
            return True
        except:
            return False

    def get_point(self, driver):
        try:
            mark_search = WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.XPATH, mark)))
            return int(mark_search.text)
        except:
            return 0

    def continue_automation(self):
        try:
            total_exercises_to_do = self.total_rounds * 4
            if self.extra_exercises > 0:
                total_exercises_to_do += min(self.extra_exercises, 3)
            actual_rounds = total_exercises_to_do // 4
            actual_extra = total_exercises_to_do % 4
            for current_round in range(actual_rounds):
                self.log_signal.emit(f"🔄 Đang làm vòng {current_round + 1}/{actual_rounds}", "#00F5FF")
                if not self._is_running: break
                self.round_progress_signal.emit(current_round + 1, actual_rounds)
                self.driver.refresh()
                for i in range(4):
                    self.log_signal.emit(f"📝 Đang làm bài tập {i+1}/4 (Vòng {current_round+1}/{actual_rounds})", "#FFD60A")
                    if not self._is_running: break
                    self.driver.refresh()
                    WebDriverWait(self.driver, 15).until(lambda d: d.current_url == "https://ioe.vn/tu-luyen")
                    time.sleep(3)
                    link = self.get_link_with_retry(self.driver, i, max_retries=3)
                    if link and "ioe.vn" in link:
                        self.run_automation(link, delay=0.8)
                if not self._is_running: break
                self.driver.refresh()
                time.sleep(2)
                current_point = self.get_point(self.driver)
                self.log_signal.emit(f"📊 Điểm hiện tại: {current_point}", "#39FF14")
                if current_point >= self.min_score:
                    cnt = 0
                    while cnt < 2:
                        self.driver.refresh()
                        submit_score = self.submit_task(self.driver)
                        if submit_score is not None:
                            self.log_signal.emit(f"✅ Đã nộp bài. Điểm trả về: {submit_score}", "#39FF14")
                            break
                        else:
                            cnt += 1
                else:
                    cnt = 0
                    while cnt < 2:
                        self.driver.refresh()
                        if self.reset_task(self.driver):
                            self.log_signal.emit("↩️ Điểm chưa đủ, đã reset để làm lại.", "#FF006E")
                            break
                        else:
                            cnt += 1
            if actual_extra > 0 and self._is_running:
                for i in range(actual_extra):
                    if not self._is_running: break
                    self.driver.refresh()
                    WebDriverWait(self.driver, 15).until(lambda d: d.current_url == "https://ioe.vn/tu-luyen")
                    time.sleep(3)
                    link = self.get_link_with_retry(self.driver, i, max_retries=3)
                    if link and "ioe.vn" in link:
                        self.run_automation(link, delay=0.8)
            if self.driver:
                try:
                    self.driver.quit()
                    self.log_signal.emit("🌐 Đã đóng trình duyệt", "#00F5FF")
                except Exception:
                    pass
            self.finished_signal.emit(True)
        except Exception as e:
            self.log(f"❌ Lỗi trong quá trình automation: {e}", "#FF006E")
            if self.driver:
                try: self.driver.quit()
                except: pass
            self.finished_signal.emit(False)

    def run(self):
        try:
            self.driver = self.setup_chrome_driver()
            self.driver.get("https://ioe.vn/tu-luyen")
            self.login(self.driver)
            self.login_status_signal.emit(True, "Đăng nhập IOE thành công")
            self.continue_automation()
        except Exception as e:
            self.log(f"❌ Lỗi tổng quát: {e}", "#FF006E")
            if self.driver:
                try: self.driver.quit()
                except: pass
            self.finished_signal.emit(False)


# ================== REDESIGNED UI COMPONENTS ==================

GLOBAL_STYLESHEET = """
    QWidget {
        background-color: #0D1117;
        color: #E6EDF3;
        font-family: 'Courier New', monospace;
    }
    QScrollBar:vertical {
        background: #161B22;
        width: 8px;
        border-radius: 4px;
    }
    QScrollBar::handle:vertical {
        background: rgba(57,255,20,80);
        border-radius: 4px;
        min-height: 20px;
    }
    QScrollBar::handle:vertical:hover {
        background: rgba(57,255,20,150);
    }
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0px; }
    QScrollBar:horizontal {
        background: #161B22;
        height: 8px;
        border-radius: 4px;
    }
    QScrollBar::handle:horizontal {
        background: rgba(57,255,20,80);
        border-radius: 4px;
        min-width: 20px;
    }
    QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal { width: 0px; }
    QSpinBox {
        background: #161B22;
        color: #39FF14;
        border: 1px solid rgba(57,255,20,50);
        border-radius: 6px;
        padding: 6px 10px;
        font-family: 'Courier New';
        font-size: 13px;
        font-weight: bold;
        selection-background-color: rgba(57,255,20,40);
    }
    QSpinBox:hover {
        border: 1px solid rgba(57,255,20,120);
    }
    QSpinBox::up-button, QSpinBox::down-button {
        background: rgba(57,255,20,20);
        border: none;
        width: 18px;
    }
    QSpinBox::up-button:hover, QSpinBox::down-button:hover {
        background: rgba(57,255,20,50);
    }
    QLineEdit {
        background: #161B22;
        color: #E6EDF3;
        border: 1px solid #30363D;
        border-radius: 6px;
        padding: 8px 12px;
        font-family: 'Courier New';
        font-size: 12px;
        selection-background-color: rgba(57,255,20,40);
    }
    QLineEdit:focus {
        border: 1px solid rgba(57,255,20,100);
        background: #1C2128;
    }
    QLineEdit:hover {
        border: 1px solid rgba(57,255,20,60);
    }
    QTextEdit {
        background: #0D1117;
        color: #E6EDF3;
        border: 1px solid #30363D;
        border-radius: 8px;
        padding: 8px;
        font-family: 'Courier New';
        font-size: 12px;
        selection-background-color: rgba(57,255,20,40);
    }
    QMessageBox {
        background: #0D1117;
        color: #E6EDF3;
    }
    QMessageBox QLabel { color: #E6EDF3; font-family: 'Courier New'; }
    QMessageBox QPushButton {
        background: rgba(57,255,20,20);
        color: #39FF14;
        border: 1px solid rgba(57,255,20,80);
        border-radius: 6px;
        padding: 8px 20px;
        font-family: 'Courier New';
        font-weight: bold;
        min-width: 80px;
    }
    QMessageBox QPushButton:hover {
        background: rgba(57,255,20,50);
    }
    QLabel { color: #E6EDF3; }
    QHeaderView::section {
        background: #161B22;
        color: #39FF14;
        border: none;
        border-bottom: 1px solid rgba(57,255,20,40);
        padding: 8px;
        font-family: 'Courier New';
        font-weight: bold;
        font-size: 11px;
        letter-spacing: 1px;
    }
    QTableWidget {
        background: #0D1117;
        gridline-color: rgba(48,54,61,100);
        border: 1px solid #30363D;
        border-radius: 6px;
        color: #E6EDF3;
        font-family: 'Courier New';
        font-size: 12px;
        alternate-background-color: #161B22;
    }
    QTableWidget::item:selected {
        background: rgba(57,255,20,25);
        color: #39FF14;
    }
"""


class NeonSpinBox(QWidget):
    """Stylized spin box with label"""
    def __init__(self, label, min_val, max_val, default, suffix="", parent=None):
        super().__init__(parent)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)
        lbl = QLabel(label)
        lbl.setStyleSheet("color: #8B949E; font-size: 11px; letter-spacing: 1px; font-family: 'Courier New';")
        lbl.setMinimumWidth(180)
        self.spin = QSpinBox()
        self.spin.setRange(min_val, max_val)
        self.spin.setValue(default)
        if suffix:
            self.spin.setSuffix(f" {suffix}")
        self.spin.setMinimumHeight(34)
        self.spin.setMinimumWidth(110)
        layout.addWidget(lbl)
        layout.addWidget(self.spin)
        layout.addStretch()

    def value(self):
        return self.spin.value()

    def setValue(self, v):
        self.spin.setValue(v)

    def setEnabled(self, enabled):
        self.spin.setEnabled(enabled)
        super().setEnabled(enabled)


class AccountSettingsUI(QWidget):
    def __init__(self, user_data):
        super().__init__()
        self.user_data = user_data
        self.init_ui()

    def init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(30, 20, 30, 20)
        main_layout.setSpacing(20)

        # Title
        title_lbl = GlowLabel("⚙  CÀI ĐẶT TÀI KHOẢN", "#00F5FF")
        title_lbl.setFont(QFont("Courier New", 18, QFont.Weight.Bold))
        title_lbl.setStyleSheet("color: #00F5FF; letter-spacing: 4px; padding: 5px 0;")
        main_layout.addWidget(title_lbl)

        sub_lbl = QLabel("// Dữ liệu được lưu cục bộ trên máy tính của bạn")
        sub_lbl.setStyleSheet("color: #484F58; font-size: 11px; font-family: 'Courier New'; margin-bottom: 5px;")
        main_layout.addWidget(sub_lbl)

        # IOE Account
        ioe_group = NeonGroupBox("◈  TÀI KHOẢN IOE", "#00F5FF")
        ioe_layout = QVBoxLayout(ioe_group)
        ioe_layout.setSpacing(12)
        ioe_layout.setContentsMargins(20, 20, 20, 20)

        def make_field(label_text):
            row = QVBoxLayout()
            lbl = QLabel(label_text)
            lbl.setStyleSheet("color: #8B949E; font-size: 10px; letter-spacing: 2px; font-family: 'Courier New';")
            field = QLineEdit()
            field.setMinimumHeight(36)
            row.addWidget(lbl)
            row.addWidget(field)
            return row, field

        row1, self.username_ioe_input = make_field("USERNAME IOE")
        row2, self.password_ioe_input = make_field("PASSWORD IOE")
        self.password_ioe_input.setEchoMode(QLineEdit.EchoMode.Password)

        if self.user_data.get("username_ioe"):
            self.username_ioe_input.setText(self.user_data["username_ioe"])
        if self.user_data.get("password_ioe"):
            self.password_ioe_input.setText(self.user_data["password_ioe"])

        self.change_ioe_button = NeonButton("[ SAVE IOE INFO ]", "#00F5FF")
        self.change_ioe_button.clicked.connect(self.change_ioe_info)
        self.change_ioe_button.setMinimumHeight(40)

        ioe_layout.addLayout(row1)
        ioe_layout.addLayout(row2)
        ioe_layout.addWidget(self.change_ioe_button)
        main_layout.addWidget(ioe_group)

        # API Keys
        api_group = NeonGroupBox("◈  API KEYS", "#39FF14")
        api_layout = QVBoxLayout(api_group)
        api_layout.setSpacing(12)
        api_layout.setContentsMargins(20, 20, 20, 20)

        help_btn = NeonButton("📖  HƯỚNG DẪN LẤY API KEY", "#FFD60A")
        help_btn.clicked.connect(lambda: webbrowser.open("https://nguyenhohoangthai.github.io/ioetool.github.io/guide.html"))
        help_btn.setMinimumHeight(36)
        api_layout.addWidget(help_btn)

        row3, self.groq_key_input = make_field("GROQ API KEY")
        row4, self.aai_key_input = make_field("ASSEMBLYAI API KEY")

        if self.user_data.get("groq_key"):
            self.groq_key_input.setText(self.user_data["groq_key"])
        if self.user_data.get("aai_key"):
            self.aai_key_input.setText(self.user_data["aai_key"])

        self.save_api_keys_button = NeonButton("[ SAVE API KEYS ]", "#39FF14")
        self.save_api_keys_button.clicked.connect(self.save_api_keys)
        self.save_api_keys_button.setMinimumHeight(40)

        api_layout.addLayout(row3)
        api_layout.addLayout(row4)
        api_layout.addWidget(self.save_api_keys_button)
        main_layout.addWidget(api_group)
        main_layout.addStretch()

    def open_help_url(self, url):
        webbrowser.open(url)

    def change_ioe_info(self):
        username_ioe = self.username_ioe_input.text().strip()
        password_ioe = self.password_ioe_input.text().strip()
        if not username_ioe or not password_ioe:
            QMessageBox.warning(self, "Lỗi", "Vui lòng nhập đầy đủ thông tin IOE!")
            return
        self.user_data["username_ioe"] = username_ioe
        self.user_data["password_ioe"] = password_ioe
        QMessageBox.information(self, "Thành công", "✅ Đã lưu thông tin IOE.")

    def save_api_keys(self):
        self.user_data["groq_key"] = self.groq_key_input.text().strip()
        self.user_data["aai_key"] = self.aai_key_input.text().strip()
        QMessageBox.information(self, "Thành công", "✅ Đã lưu API Keys.")


class IOEAutomationUI(QWidget):
    automation_completed = pyqtSignal(bool)

    def __init__(self, user_data, supabase_manager):
        super().__init__()
        self.user_data = user_data
        self.supabase = supabase_manager
        self.worker = None
        self.settings_visible = True
        self._countdown_total = 60
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(16)
        layout.setContentsMargins(25, 18, 25, 18)

        # ── Header ──
        header_frame = QFrame()
        header_frame.setStyleSheet("""
            QFrame {
                background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                    stop:0 rgba(57,255,20,10), stop:0.5 rgba(0,245,255,8), stop:1 rgba(57,255,20,10));
                border: 1px solid rgba(57,255,20,30);
                border-radius: 10px;
            }
        """)
        header_layout = QHBoxLayout(header_frame)
        header_layout.setContentsMargins(16, 10, 16, 10)

        title_col = QVBoxLayout()
        self.title_label = GlowLabel("IOE AUTOMATION TOOL", "#39FF14")
        self.title_label.setFont(QFont("Courier New", 18, QFont.Weight.Bold))
        self.title_label.setStyleSheet("color: #39FF14; letter-spacing: 4px;")
        subtitle = QLabel("// FREE VERSION  ∙  NO LIMITS  ∙  POWERED BY AI")
        subtitle.setStyleSheet("color: #484F58; font-size: 10px; letter-spacing: 2px; font-family: 'Courier New';")
        title_col.addWidget(self.title_label)
        title_col.addWidget(subtitle)

        self.toggle_settings_button = NeonButton("▲ THU NHỎ", "#00F5FF")
        self.toggle_settings_button.setFont(QFont("Courier New", 9, QFont.Weight.Bold))
        self.toggle_settings_button.setFixedSize(110, 34)
        self.toggle_settings_button.clicked.connect(self.toggle_settings_visibility)

        header_layout.addLayout(title_col)
        header_layout.addStretch()
        header_layout.addWidget(self.toggle_settings_button)
        layout.addWidget(header_frame)

        # ── Settings Group ──
        self.settings_group = NeonGroupBox("◈  CÀI ĐẶT TỰ ĐỘNG HÓA", "#39FF14")
        sg_layout = QVBoxLayout(self.settings_group)
        sg_layout.setSpacing(10)
        sg_layout.setContentsMargins(20, 18, 20, 18)

        row1 = QHBoxLayout()
        self.min_score_widget   = NeonSpinBox("Điểm tối thiểu:", 270, 360, 300, "điểm")
        self.rounds_widget      = NeonSpinBox("Số vòng (mỗi vòng 4 bài):", 0, 100, 1, "vòng")
        row1.addWidget(self.min_score_widget)
        row1.addSpacing(30)
        row1.addWidget(self.rounds_widget)
        row1.addStretch()

        row2 = QHBoxLayout()
        self.extra_exercises_widget = NeonSpinBox("Số bài lẻ (0-3):", 0, 3, 0, "bài")
        self.delay_min_widget       = NeonSpinBox("Chờ tối thiểu:", 10, 300, 10, "s")
        self.delay_max_widget       = NeonSpinBox("Chờ tối đa:", 10, 300, 10, "s")
        row2.addWidget(self.extra_exercises_widget)
        row2.addSpacing(30)
        row2.addWidget(self.delay_min_widget)
        row2.addSpacing(30)
        row2.addWidget(self.delay_max_widget)
        row2.addStretch()

        sg_layout.addLayout(row1)
        sg_layout.addLayout(row2)
        layout.addWidget(self.settings_group)

        # ── Control Buttons ──
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(16)
        btn_layout.addStretch()

        self.start_button = NeonButton("▶  BẮT ĐẦU", "#39FF14")
        self.start_button.setMinimumSize(140, 44)
        self.start_button.clicked.connect(self.start_automation)

        self.stop_button = NeonButton("■  DỪNG LẠI", "#FF006E")
        self.stop_button.setMinimumSize(140, 44)
        self.stop_button.clicked.connect(self.stop_automation)
        self.stop_button.setEnabled(False)

        self.submit_now_button = NeonButton("⏩  NỘP NGAY", "#FF6D00")
        self.submit_now_button.setMinimumSize(140, 44)
        self.submit_now_button.clicked.connect(self.submit_now)
        self.submit_now_button.setEnabled(False)

        btn_layout.addWidget(self.start_button)
        btn_layout.addWidget(self.stop_button)
        btn_layout.addWidget(self.submit_now_button)
        btn_layout.addStretch()
        layout.addLayout(btn_layout)

        # ── Progress Area ──
        prog_group = NeonGroupBox("◈  TIẾN TRÌNH", "#00F5FF")
        prog_layout = QVBoxLayout(prog_group)
        prog_layout.setContentsMargins(20, 16, 20, 16)
        prog_layout.setSpacing(10)

        prog_top = QHBoxLayout()
        self.round_label = QLabel("VÒNG: 0 / 0")
        self.round_label.setFont(QFont("Courier New", 13, QFont.Weight.Bold))
        self.round_label.setStyleSheet("color: #00F5FF; letter-spacing: 2px;")

        self.progress_pct_label = QLabel("0%")
        self.progress_pct_label.setFont(QFont("Courier New", 13, QFont.Weight.Bold))
        self.progress_pct_label.setStyleSheet("color: #39FF14; letter-spacing: 2px;")
        self.progress_pct_label.setAlignment(Qt.AlignmentFlag.AlignRight)

        prog_top.addWidget(self.round_label)
        prog_top.addStretch()
        prog_top.addWidget(self.progress_pct_label)
        prog_layout.addLayout(prog_top)

        self.progress_bar = AnimatedProgressBar()
        self.progress_bar.setVisible(False)
        prog_layout.addWidget(self.progress_bar)

        # Countdown row
        countdown_row = QHBoxLayout()
        self.countdown_widget = CircularCountdown()
        self.countdown_widget.setVisible(False)
        self.countdown_label = QLabel("")
        self.countdown_label.setFont(QFont("Courier New", 12))
        self.countdown_label.setStyleSheet("""
            color: #FF6D00;
            background: rgba(255,109,0,10);
            border: 1px solid rgba(255,109,0,40);
            border-radius: 6px;
            padding: 8px 16px;
            letter-spacing: 1px;
        """)
        self.countdown_label.setVisible(False)
        countdown_row.addWidget(self.countdown_widget)
        countdown_row.addWidget(self.countdown_label)
        countdown_row.addStretch()
        prog_layout.addLayout(countdown_row)
        layout.addWidget(prog_group)

        # ── Log ──
        log_group = NeonGroupBox("◈  TERMINAL OUTPUT", "#39FF14")
        log_layout = QVBoxLayout(log_group)
        log_layout.setContentsMargins(14, 14, 14, 14)

        # Log toolbar
        log_tb = QHBoxLayout()
        log_tb.addStretch()
        clear_btn = NeonButton("CLR", "#484F58")
        clear_btn.setFixedSize(50, 26)
        clear_btn.clicked.connect(self.log_output.clear if hasattr(self, 'log_output') else lambda: None)
        log_tb.addWidget(clear_btn)
        log_layout.addLayout(log_tb)

        self.log_output = QTextEdit()
        self.log_output.setReadOnly(True)
        self.log_output.setMinimumHeight(200)
        self.log_output.setPlaceholderText("// Kết quả sẽ xuất hiện tại đây...")
        self.log_output.setStyleSheet("""
            QTextEdit {
                background: #080B0F;
                color: #E6EDF3;
                border: 1px solid rgba(57,255,20,25);
                border-radius: 8px;
                padding: 10px;
                font-family: 'Courier New';
                font-size: 12px;
                line-height: 1.6;
            }
        """)
        log_layout.addWidget(self.log_output)

        # Fix the clear button to reference the actual log output
        clear_btn.clicked.connect(self.log_output.clear)

        layout.addWidget(log_group)
        layout.setStretchFactor(log_group, 1)

    # ── Helpers ──
    @property
    def min_score_input(self): return self.min_score_widget.spin
    @property
    def rounds_input(self): return self.rounds_widget.spin
    @property
    def extra_exercises_input(self): return self.extra_exercises_widget.spin
    @property
    def delay_min_input(self): return self.delay_min_widget.spin
    @property
    def delay_max_input(self): return self.delay_max_widget.spin

    def calculate_total_exercises(self):
        return (self.rounds_input.value() * 4) + self.extra_exercises_input.value()

    def toggle_settings_visibility(self):
        self.settings_visible = not self.settings_visible
        if self.settings_visible:
            self.settings_group.show()
            self.toggle_settings_button.setText("▲ THU NHỎ")
        else:
            self.settings_group.hide()
            self.toggle_settings_button.setText("▼ MỞ RỘNG")

    def log_message(self, message, color="#E6EDF3"):
        ts = time.strftime("%H:%M:%S")
        html = (f'<span style="color:#484F58;">[{ts}]</span> '
                f'<span style="color:{color}; font-family:\'Courier New\'; font-size:12px;">{message}</span>')
        cursor = self.log_output.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.End)
        self.log_output.setTextCursor(cursor)
        self.log_output.insertHtml(html + "<br>")
        self.log_output.verticalScrollBar().setValue(self.log_output.verticalScrollBar().maximum())

    def update_progress(self, value):
        self.progress_bar.setValue(value)
        self.progress_pct_label.setText(f"{value}%")

    def update_round_progress(self, current_round, total_rounds):
        self.round_label.setText(f"VÒNG: {current_round} / {total_rounds}")
        pct = int((current_round / total_rounds) * 100) if total_rounds else 0
        self.progress_bar.setValue(pct)
        self.progress_pct_label.setText(f"{pct}%")

    def update_countdown(self, seconds):
        if seconds > 0:
            self.countdown_label.setText(f"⏱  ĐANG CHỜ NỘP BÀI: {seconds}s")
            self.countdown_label.setVisible(True)
            self.countdown_widget.setVisible(True)
            self.countdown_widget.setTime(seconds, self._countdown_total)
            self.submit_now_button.setEnabled(True)
        else:
            self.countdown_label.setVisible(False)
            self.countdown_widget.setVisible(False)
            self.submit_now_button.setEnabled(False)

    def update_question_answer(self, question, answer, score):
        color = "#39FF14" if score > 0 else "#FF006E"
        icon = "✓" if score > 0 else "✗"
        self.log_message(f"{icon}  Q: {question}  →  A: <b>{answer}</b>  [+{score}]", color)

    def update_ioe_info(self):
        pass

    def submit_now(self):
        if self.worker and self.worker.isRunning():
            self.worker.submit_now()
            self.submit_now_button.setEnabled(False)
            self.log_message("⚡ Đã yêu cầu nộp bài ngay lập tức!", "#FF6D00")
            self.countdown_label.setText("⚡ ĐANG NỘP BÀI...")
        else:
            self.log_message("✗ Không thể nộp bài (worker chưa chạy)", "#FF006E")

    def handle_login_status(self, success, message):
        if success:
            self.log_message(f"✅ {message}", "#39FF14")
        else:
            self.log_message(f"✗ {message}", "#FF006E")
            self._set_controls_enabled(True)
            self.automation_completed.emit(False)

    def _set_controls_enabled(self, enabled):
        self.min_score_widget.setEnabled(enabled)
        self.rounds_widget.setEnabled(enabled)
        self.extra_exercises_widget.setEnabled(enabled)
        self.delay_min_widget.setEnabled(enabled)
        self.delay_max_widget.setEnabled(enabled)
        self.start_button.setEnabled(enabled)
        self.stop_button.setEnabled(not enabled)
        self.submit_now_button.setEnabled(False)
        self.toggle_settings_button.setEnabled(enabled)

    def start_automation(self):
        if not self.user_data.get("username_ioe") or not self.user_data.get("password_ioe"):
            QMessageBox.warning(self, "Lỗi", "Vui lòng cập nhật đầy đủ thông tin tài khoản IOE trong tab Cài đặt!")
            return

        username = self.user_data["username_ioe"]
        password = self.user_data["password_ioe"]
        user_groq_key = self.user_data.get("groq_key")
        user_aai_key = self.user_data.get("aai_key")

        if not user_groq_key or not user_aai_key:
            reply = QMessageBox.question(
                self, "Thiếu API Keys",
                "Bạn chưa cung cấp đầy đủ API Keys.\nTool sẽ không thể xử lý câu điền từ và nghe.\nTiếp tục?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            if reply == QMessageBox.StandardButton.No:
                return

        total_exercises = self.calculate_total_exercises()
        reply = QMessageBox.question(
            self, "Xác nhận chạy",
            f"📊 Tổng số bài: {total_exercises} bài\n\nBắt đầu automation?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply != QMessageBox.StandardButton.Yes:
            return

        self._countdown_total = self.delay_max_input.value()
        self._set_controls_enabled(False)
        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(0)
        self.round_label.setText(f"VÒNG: 0 / {self.rounds_input.value()}")
        self.progress_pct_label.setText("0%")
        self.log_output.clear()
        self.log_message("⚡ Đang khởi động Chrome và đăng nhập IOE...", "#FFD60A")

        self.worker = IOEWorker(
            username=username, password=password,
            min_score=self.min_score_input.value(),
            finish_delay_min=self.delay_min_input.value(),
            finish_delay_max=self.delay_max_input.value(),
            total_rounds=self.rounds_input.value(),
            extra_exercises=self.extra_exercises_input.value(),
            user_groq_key=user_groq_key,
            user_aai_key=user_aai_key
        )
        self.worker.log_signal.connect(self.log_message)
        self.worker.progress_signal.connect(self.update_progress)
        self.worker.round_progress_signal.connect(self.update_round_progress)
        self.worker.countdown_signal.connect(self.update_countdown)
        self.worker.finished_signal.connect(self.automation_finished)
        self.worker.submit_now_signal.connect(self.submit_now)
        self.worker.question_answer_signal.connect(self.update_question_answer)
        self.worker.login_status_signal.connect(self.handle_login_status)
        self.worker.start()

    def stop_automation(self):
        if self.worker and self.worker.isRunning():
            self.worker.stop()
            self.worker.wait(1000)
        self.automation_finished(False)

    def automation_finished(self, success):
        self._set_controls_enabled(True)
        self.progress_bar.setVisible(False)
        self.countdown_label.setVisible(False)
        self.countdown_widget.setVisible(False)
        if success:
            self.log_message("✅ Automation hoàn thành thành công!", "#39FF14")
            self.automation_completed.emit(True)
            QMessageBox.information(self, "Hoàn thành", "✅ Automation hoàn thành!\nTrình duyệt đã được đóng.")
        else:
            self.log_message("✗ Automation đã dừng hoặc có lỗi.", "#FF006E")
            self.automation_completed.emit(False)
        self.worker = None


class AboutHelpUI(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 20, 30, 20)
        layout.setSpacing(16)

        title = GlowLabel("ℹ  GIỚI THIỆU & HƯỚNG DẪN", "#FFD60A")
        title.setFont(QFont("Courier New", 18, QFont.Weight.Bold))
        title.setStyleSheet("color: #FFD60A; letter-spacing: 4px;")
        layout.addWidget(title)

        info = QTextEdit()
        info.setReadOnly(True)
        info.setStyleSheet("""
            QTextEdit {
                background: #080B0F;
                color: #E6EDF3;
                border: 1px solid rgba(255,214,10,25);
                border-radius: 10px;
                padding: 16px;
                font-family: 'Courier New';
                font-size: 13px;
                line-height: 1.7;
            }
        """)
        info.setHtml("""
        <style>
            body { font-family: 'Courier New', monospace; color: #E6EDF3; }
            h3 { color: #FFD60A; letter-spacing: 2px; margin-top: 18px; }
            li { color: #8B949E; margin: 6px 0; }
            b { color: #39FF14; }
            .tag { color: #00F5FF; }
        </style>
        <h3>// TÁC GIẢ</h3>
        <ul><li><b>Phát triển bởi:</b> Phạm Quang Hưng</li></ul>

        <h3>// HƯỚNG DẪN NHANH</h3>
        <ol style="color:#8B949E;">
          <li>Vào tab <b>⚙️ Cài đặt tài khoản</b> → nhập username và password IOE.</li>
          <li>Thêm <span class='tag'>Groq API Key</span> và <span class='tag'>AssemblyAI API Key</span> để giải câu nghe & điền từ.</li>
          <li>Vào tab <b>🤖 Tự động hóa IOE</b> → chọn số vòng → nhấn <b>BẮT ĐẦU</b>.</li>
          <li>Theo dõi log ở bên dưới. Nhấn <b>NỘP NGAY</b> để bỏ qua thời gian chờ.</li>
        </ol>

        <h3>// LƯU Ý</h3>
        <ul>
          <li>Đảm bảo Chrome đã được cài đặt trên máy tính.</li>
          <li>ChromeDriver sẽ tự động tải về nếu chưa có.</li>
          <li>Dữ liệu câu hỏi được đồng bộ với ngân hàng câu hỏi dùng chung.</li>
        </ul>
        """)
        layout.addWidget(info)


class AccountRowWidget(QWidget):
    """Single account row with inline status + log"""
    remove_requested = pyqtSignal(object)

    def __init__(self, idx, user_data_shared, parent=None):
        super().__init__(parent)
        self.idx = idx
        self.user_data_shared = user_data_shared  # shared groq/aai keys
        self.worker = None
        self._running = False
        self._setup_ui()

    def _setup_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        card = QFrame()
        card.setStyleSheet("""
            QFrame {
                background: rgba(22,27,34,220);
                border: 1px solid rgba(57,255,20,30);
                border-radius: 8px;
            }
        """)
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(14, 10, 14, 10)
        card_layout.setSpacing(8)

        # ── Row 1: fields + controls ──
        top_row = QHBoxLayout()
        top_row.setSpacing(8)

        # Index badge
        badge = QLabel(f"#{self.idx+1:02d}")
        badge.setFixedWidth(36)
        badge.setStyleSheet("color: #484F58; font-family: 'Courier New'; font-size: 11px; font-weight: bold;")

        # Username
        self.username_edit = QLineEdit()
        self.username_edit.setPlaceholderText("Username IOE")
        self.username_edit.setMinimumHeight(32)
        self.username_edit.setMinimumWidth(150)

        # Password
        self.password_edit = QLineEdit()
        self.password_edit.setPlaceholderText("Password IOE")
        self.password_edit.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_edit.setMinimumHeight(32)
        self.password_edit.setMinimumWidth(150)

        # Rounds spin
        rounds_lbl = QLabel("Vòng:")
        rounds_lbl.setStyleSheet("color: #8B949E; font-size: 11px; font-family: 'Courier New';")
        self.rounds_spin = QSpinBox()
        self.rounds_spin.setRange(0, 100)
        self.rounds_spin.setValue(1)
        self.rounds_spin.setSuffix(" v")
        self.rounds_spin.setMinimumHeight(32)
        self.rounds_spin.setFixedWidth(75)

        # Min score spin
        score_lbl = QLabel("Min:")
        score_lbl.setStyleSheet("color: #8B949E; font-size: 11px; font-family: 'Courier New';")
        self.score_spin = QSpinBox()
        self.score_spin.setRange(270, 360)
        self.score_spin.setValue(300)
        self.score_spin.setMinimumHeight(32)
        self.score_spin.setFixedWidth(75)

        # Status indicator + label
        self.status_dot = StatusIndicator("#484F58")
        self.status_lbl = QLabel("IDLE")
        self.status_lbl.setStyleSheet("color: #484F58; font-family: 'Courier New'; font-size: 10px; letter-spacing:1px; min-width: 70px;")

        # Remove btn
        self.remove_btn = NeonButton("✕", "#FF006E")
        self.remove_btn.setFixedSize(36, 32)
        self.remove_btn.clicked.connect(lambda: self.remove_requested.emit(self))

        top_row.addWidget(badge)
        top_row.addWidget(self.username_edit, 2)
        top_row.addWidget(self.password_edit, 2)
        top_row.addWidget(rounds_lbl)
        top_row.addWidget(self.rounds_spin)
        top_row.addWidget(score_lbl)
        top_row.addWidget(self.score_spin)
        top_row.addWidget(self.status_dot)
        top_row.addWidget(self.status_lbl)
        top_row.addWidget(self.remove_btn)

        # ── Row 2: mini log ──
        self.mini_log = QTextEdit()
        self.mini_log.setReadOnly(True)
        self.mini_log.setFixedHeight(60)
        self.mini_log.setStyleSheet("""
            QTextEdit {
                background: #080B0F;
                color: #8B949E;
                border: 1px solid rgba(57,255,20,15);
                border-radius: 5px;
                padding: 4px 8px;
                font-family: 'Courier New';
                font-size: 11px;
            }
        """)
        self.mini_log.setPlaceholderText("// waiting...")

        card_layout.addLayout(top_row)
        card_layout.addWidget(self.mini_log)
        root.addWidget(card)

    def set_status(self, text, color="#39FF14"):
        self.status_lbl.setText(text)
        self.status_lbl.setStyleSheet(
            f"color: {color}; font-family: 'Courier New'; font-size: 10px; letter-spacing:1px; min-width:70px;")
        self.status_dot._color = QColor(color)

    def append_log(self, msg, color="#8B949E"):
        ts = time.strftime("%H:%M:%S")
        html = f'<span style="color:#484F58;">[{ts}]</span> <span style="color:{color};">{msg}</span>'
        cursor = self.mini_log.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.End)
        self.mini_log.setTextCursor(cursor)
        self.mini_log.insertHtml(html + "<br>")
        self.mini_log.verticalScrollBar().setValue(self.mini_log.verticalScrollBar().maximum())

    def start(self, global_settings, groq_key, aai_key):
        username = self.username_edit.text().strip()
        password = self.password_edit.text().strip()
        if not username or not password:
            self.set_status("NO CRED", "#FF006E")
            self.append_log("✗ Chưa nhập username/password", "#FF006E")
            return False

        self._running = True
        self.set_status("RUNNING", "#39FF14")
        self.append_log("⚡ Khởi động...", "#FFD60A")
        self.username_edit.setEnabled(False)
        self.password_edit.setEnabled(False)
        self.rounds_spin.setEnabled(False)
        self.score_spin.setEnabled(False)
        self.remove_btn.setEnabled(False)

        self.worker = IOEWorker(
            username=username,
            password=password,
            min_score=self.score_spin.value(),
            finish_delay_min=global_settings["delay_min"],
            finish_delay_max=global_settings["delay_max"],
            total_rounds=self.rounds_spin.value(),
            extra_exercises=global_settings.get("extra", 0),
            user_groq_key=groq_key,
            user_aai_key=aai_key,
        )
        self.worker.log_signal.connect(self.append_log)
        self.worker.login_status_signal.connect(self._on_login)
        self.worker.finished_signal.connect(self._on_finished)
        self.worker.question_answer_signal.connect(self._on_qa)
        self.worker.start()
        return True

    def stop(self):
        if self.worker and self.worker.isRunning():
            self.worker.stop()
        self._running = False

    def _on_login(self, ok, msg):
        if ok:
            self.set_status("LOGGED IN", "#39FF14")
            self.append_log(f"✅ {msg}", "#39FF14")
        else:
            self.set_status("LOGIN ERR", "#FF006E")
            self.append_log(f"✗ {msg}", "#FF006E")

    def _on_finished(self, ok):
        self._running = False
        self.username_edit.setEnabled(True)
        self.password_edit.setEnabled(True)
        self.rounds_spin.setEnabled(True)
        self.score_spin.setEnabled(True)
        self.remove_btn.setEnabled(True)
        if ok:
            self.set_status("DONE ✓", "#39FF14")
            self.append_log("✅ Hoàn thành!", "#39FF14")
        else:
            self.set_status("STOPPED", "#FF006E")
            self.append_log("■ Đã dừng.", "#FF006E")

    def _on_qa(self, q, a, score):
        color = "#39FF14" if score > 0 else "#FF006E"
        icon = "✓" if score > 0 else "✗"
        self.append_log(f"{icon} {q[:40]}... → {a} [+{score}]", color)

    def is_running(self):
        return self._running


class MultiAccountUI(QWidget):
    """Tab bypass nhiều tài khoản cùng lúc"""
    def __init__(self, user_data):
        super().__init__()
        self.user_data = user_data
        self.account_rows = []
        self._init_ui()

    def _init_ui(self):
        outer = QVBoxLayout(self)
        outer.setContentsMargins(25, 18, 25, 18)
        outer.setSpacing(14)

        # ── Header ──
        header = QFrame()
        header.setStyleSheet("""
            QFrame {
                background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                    stop:0 rgba(255,0,110,10), stop:0.5 rgba(0,245,255,8), stop:1 rgba(255,0,110,10));
                border: 1px solid rgba(255,0,110,30);
                border-radius: 10px;
            }
        """)
        h_layout = QHBoxLayout(header)
        h_layout.setContentsMargins(16, 10, 16, 10)

        title_col = QVBoxLayout()
        title_lbl = GlowLabel("MULTI-ACCOUNT BYPASS", "#FF006E")
        title_lbl.setFont(QFont("Courier New", 16, QFont.Weight.Bold))
        title_lbl.setStyleSheet("color: #FF006E; letter-spacing: 4px;")
        sub_lbl = QLabel("// Chạy nhiều tài khoản IOE song song cùng lúc")
        sub_lbl.setStyleSheet("color: #484F58; font-size: 10px; letter-spacing: 2px; font-family: 'Courier New';")
        title_col.addWidget(title_lbl)
        title_col.addWidget(sub_lbl)

        # Active count
        self.active_count_lbl = QLabel("0 ĐANG CHẠY")
        self.active_count_lbl.setFont(QFont("Courier New", 11, QFont.Weight.Bold))
        self.active_count_lbl.setStyleSheet("color: #00F5FF; letter-spacing: 2px;")
        self.active_count_lbl.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)

        h_layout.addLayout(title_col)
        h_layout.addStretch()
        h_layout.addWidget(self.active_count_lbl)
        outer.addWidget(header)

        # ── Global Settings ──
        gs_group = NeonGroupBox("◈  CÀI ĐẶT CHUNG", "#00F5FF")
        gs_layout = QHBoxLayout(gs_group)
        gs_layout.setContentsMargins(18, 16, 18, 16)
        gs_layout.setSpacing(24)

        self.g_delay_min = NeonSpinBox("Chờ tối thiểu:", 10, 300, 10, "s")
        self.g_delay_max = NeonSpinBox("Chờ tối đa:", 10, 300, 10, "s")
        self.g_extra     = NeonSpinBox("Bài lẻ (0-3):", 0, 3, 0, "bài")

        gs_layout.addWidget(self.g_delay_min)
        gs_layout.addWidget(self.g_delay_max)
        gs_layout.addWidget(self.g_extra)
        gs_layout.addStretch()
        outer.addWidget(gs_group)

        # ── Account list ──
        list_group = NeonGroupBox("◈  DANH SÁCH TÀI KHOẢN", "#FF006E")
        list_v = QVBoxLayout(list_group)
        list_v.setContentsMargins(14, 14, 14, 14)
        list_v.setSpacing(8)

        # Toolbar
        tb = QHBoxLayout()
        add_btn = NeonButton("＋  THÊM TÀI KHOẢN", "#39FF14")
        add_btn.setMinimumHeight(36)
        add_btn.clicked.connect(self.add_account)

        import_btn = NeonButton("📋  NHẬP HÀNG LOẠT", "#00F5FF")
        import_btn.setMinimumHeight(36)
        import_btn.clicked.connect(self.bulk_import)

        clear_btn = NeonButton("🗑  XÓA TẤT CẢ", "#484F58")
        clear_btn.setMinimumHeight(36)
        clear_btn.clicked.connect(self.clear_all)

        tb.addWidget(add_btn)
        tb.addWidget(import_btn)
        tb.addWidget(clear_btn)
        tb.addStretch()
        list_v.addLayout(tb)

        # Column headers
        col_hdr = QHBoxLayout()
        for txt, w in [("#", 36), ("USERNAME", 150), ("PASSWORD", 150),
                       ("VÒNG", 75), ("MIN SCORE", 75), ("TRẠNG THÁI", 140), ("", 36)]:
            lbl = QLabel(txt)
            lbl.setFixedWidth(w) if w else lbl.setMinimumWidth(w)
            lbl.setStyleSheet("color: #484F58; font-size: 10px; font-family: 'Courier New'; letter-spacing: 1px;")
            col_hdr.addWidget(lbl)
        col_hdr.addStretch()
        list_v.addLayout(col_hdr)

        # Scrollable account rows
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setStyleSheet("QScrollArea { background: transparent; border: none; }")
        self.rows_container = QWidget()
        self.rows_container.setStyleSheet("background: transparent;")
        self.rows_layout = QVBoxLayout(self.rows_container)
        self.rows_layout.setContentsMargins(0, 0, 0, 0)
        self.rows_layout.setSpacing(6)
        self.rows_layout.addStretch()
        scroll.setWidget(self.rows_container)
        scroll.setMinimumHeight(280)
        list_v.addWidget(scroll)
        outer.addWidget(list_group, 1)

        # ── Control Buttons ──
        btn_row = QHBoxLayout()
        btn_row.setSpacing(14)
        btn_row.addStretch()

        self.start_all_btn = NeonButton("▶▶  CHẠY TẤT CẢ", "#39FF14")
        self.start_all_btn.setMinimumSize(170, 46)
        self.start_all_btn.clicked.connect(self.start_all)

        self.stop_all_btn = NeonButton("■■  DỪNG TẤT CẢ", "#FF006E")
        self.stop_all_btn.setMinimumSize(170, 46)
        self.stop_all_btn.clicked.connect(self.stop_all)
        self.stop_all_btn.setEnabled(False)

        btn_row.addWidget(self.start_all_btn)
        btn_row.addWidget(self.stop_all_btn)
        btn_row.addStretch()
        outer.addLayout(btn_row)

        # Status update timer
        self._status_timer = QTimer(self)
        self._status_timer.timeout.connect(self._update_active_count)
        self._status_timer.start(1000)

        # Add 2 default rows
        self.add_account()
        self.add_account()

    def add_account(self):
        idx = len(self.account_rows)
        row = AccountRowWidget(idx, self.user_data)
        row.remove_requested.connect(self.remove_account)
        self.account_rows.append(row)
        # Insert before the stretch at end
        self.rows_layout.insertWidget(self.rows_layout.count() - 1, row)
        self._update_active_count()

    def remove_account(self, row_widget):
        if row_widget.is_running():
            QMessageBox.warning(self, "Cảnh báo", "Tài khoản đang chạy, hãy dừng trước!")
            return
        self.account_rows.remove(row_widget)
        self.rows_layout.removeWidget(row_widget)
        row_widget.deleteLater()
        # Re-index badges
        for i, r in enumerate(self.account_rows):
            r.idx = i
            # update badge label (first widget in top_row)
        self._update_active_count()

    def clear_all(self):
        running = [r for r in self.account_rows if r.is_running()]
        if running:
            QMessageBox.warning(self, "Cảnh báo", f"{len(running)} tài khoản đang chạy. Dừng tất cả trước!")
            return
        for r in list(self.account_rows):
            self.rows_layout.removeWidget(r)
            r.deleteLater()
        self.account_rows.clear()
        self._update_active_count()

    def bulk_import(self):
        """Import nhiều acc từ text: mỗi dòng user:pass hoặc user:pass:rounds"""
        dialog = QDialog(self)
        dialog.setWindowTitle("Nhập hàng loạt tài khoản")
        dialog.setMinimumSize(500, 360)
        dialog.setStyleSheet("""
            QDialog { background: #0D1117; color: #E6EDF3; }
            QLabel { color: #8B949E; font-family: 'Courier New'; font-size: 11px; }
            QPushButton {
                background: rgba(57,255,20,20); color: #39FF14;
                border: 1px solid rgba(57,255,20,60); border-radius: 6px;
                padding: 8px 20px; font-family: 'Courier New'; font-weight: bold;
            }
            QPushButton:hover { background: rgba(57,255,20,50); }
        """)
        dv = QVBoxLayout(dialog)
        dv.setContentsMargins(20, 16, 20, 16)
        dv.setSpacing(10)

        hint = QLabel("Mỗi dòng một tài khoản theo định dạng:\n"
                      "  username:password\n"
                      "  username:password:số_vòng\n"
                      "  username:password:số_vòng:min_score")
        hint.setStyleSheet("color: #484F58; font-family: 'Courier New'; font-size: 11px;")
        dv.addWidget(hint)

        text_edit = QTextEdit()
        text_edit.setPlaceholderText("student01:pass123:5\nstudent02:pass456:3:310\n...")
        text_edit.setStyleSheet("""
            QTextEdit {
                background: #080B0F; color: #39FF14;
                border: 1px solid rgba(57,255,20,30); border-radius: 6px;
                padding: 10px; font-family: 'Courier New'; font-size: 12px;
            }
        """)
        dv.addWidget(text_edit)

        btn_row = QHBoxLayout()
        ok_btn = QPushButton("✓  NHẬP")
        cancel_btn = QPushButton("✕  HỦY")
        cancel_btn.setStyleSheet("background: rgba(255,0,110,15); color: #FF006E; border-color: rgba(255,0,110,50); border-radius:6px; border:1px solid; padding:8px 20px; font-family:'Courier New'; font-weight:bold;")
        btn_row.addStretch()
        btn_row.addWidget(ok_btn)
        btn_row.addWidget(cancel_btn)
        dv.addLayout(btn_row)

        ok_btn.clicked.connect(dialog.accept)
        cancel_btn.clicked.connect(dialog.reject)

        if dialog.exec() == QDialog.DialogCode.Accepted:
            lines = text_edit.toPlainText().strip().splitlines()
            added = 0
            for line in lines:
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                parts = [p.strip() for p in line.split(":")]
                if len(parts) < 2:
                    continue
                idx = len(self.account_rows)
                row = AccountRowWidget(idx, self.user_data)
                row.remove_requested.connect(self.remove_account)
                row.username_edit.setText(parts[0])
                row.password_edit.setText(parts[1])
                if len(parts) >= 3:
                    try: row.rounds_spin.setValue(int(parts[2]))
                    except: pass
                if len(parts) >= 4:
                    try: row.score_spin.setValue(int(parts[3]))
                    except: pass
                self.account_rows.append(row)
                self.rows_layout.insertWidget(self.rows_layout.count() - 1, row)
                added += 1
            if added:
                QMessageBox.information(self, "Thành công", f"✅ Đã thêm {added} tài khoản.")
            self._update_active_count()

    def start_all(self):
        valid = [r for r in self.account_rows
                 if r.username_edit.text().strip() and r.password_edit.text().strip()]
        if not valid:
            QMessageBox.warning(self, "Lỗi", "Chưa có tài khoản nào hợp lệ!")
            return

        groq_key = self.user_data.get("groq_key", "")
        aai_key  = self.user_data.get("aai_key", "")
        global_settings = {
            "delay_min": self.g_delay_min.value(),
            "delay_max": self.g_delay_max.value(),
            "extra":     self.g_extra.value(),
        }

        reply = QMessageBox.question(
            self, "Xác nhận",
            f"Sẽ khởi động {len(valid)} trình duyệt Chrome cùng lúc.\nTiếp tục?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply != QMessageBox.StandardButton.Yes:
            return

        started = 0
        for row in valid:
            if not row.is_running():
                if row.start(global_settings, groq_key, aai_key):
                    started += 1

        self.start_all_btn.setEnabled(False)
        self.stop_all_btn.setEnabled(True)
        self._update_active_count()

    def stop_all(self):
        for row in self.account_rows:
            row.stop()
        self.start_all_btn.setEnabled(True)
        self.stop_all_btn.setEnabled(False)
        self._update_active_count()

    def _update_active_count(self):
        n = sum(1 for r in self.account_rows if r.is_running())
        self.active_count_lbl.setText(f"{n} ĐANG CHẠY")
        if n == 0 and not self.start_all_btn.isEnabled():
            self.start_all_btn.setEnabled(True)
            self.stop_all_btn.setEnabled(False)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("IOE Automation Tool — Free Version")
        self.setGeometry(100, 100, 1260, 780)
        self.setMinimumSize(860, 640)

        self.user_data = {
            "id": "local_user",
            "email": "Chế độ Free",
            "username_ioe": "",
            "password_ioe": "",
            "groq_key": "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",
            "aai_key": "5011fb5175d54db293ba2a106b5f8455"
        }

        self.supabase = SupabaseManager()
        self.set_application_icon()
        self.init_ui()

    def set_application_icon(self):
        try:
            for icon_path in ['logo.ico', 'logo.png', 'logo.jpg', 'icon.png', 'app.png']:
                if os.path.exists(icon_path):
                    icon = QIcon(icon_path)
                    self.setWindowIcon(icon)
                    QApplication.instance().setWindowIcon(icon)
                    return
        except Exception:
            pass

    def init_ui(self):
        # Root widget with particle background
        root = QWidget()
        root.setStyleSheet("background: #080B0F;")
        self.setCentralWidget(root)

        root_layout = QVBoxLayout(root)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        # Particle layer (behind everything)
        self.particle_bg = ParticleBackground(root)
        self.particle_bg.lower()
        self.particle_bg.resize(root.size())

        # ── Top Status Bar ──
        status_bar = QFrame()
        status_bar.setFixedHeight(40)
        status_bar.setStyleSheet("""
            QFrame {
                background: rgba(13,17,23,230);
                border-bottom: 1px solid rgba(57,255,20,25);
            }
        """)
        sb_layout = QHBoxLayout(status_bar)
        sb_layout.setContentsMargins(20, 0, 20, 0)
        sb_layout.setSpacing(10)

        dot = StatusIndicator("#39FF14")
        sb_layout.addWidget(dot)

        self.user_info_label = QLabel("CHẠY MIỄN PHÍ — KHÔNG GIỚI HẠN")
        self.user_info_label.setFont(QFont("Courier New", 10, QFont.Weight.Bold))
        self.user_info_label.setStyleSheet("color: #39FF14; letter-spacing: 3px; background: transparent;")
        sb_layout.addWidget(self.user_info_label)
        sb_layout.addStretch()

        clock_label = QLabel()
        clock_label.setFont(QFont("Courier New", 10))
        clock_label.setStyleSheet("color: #484F58; background: transparent;")
        sb_layout.addWidget(clock_label)

        def update_clock():
            clock_label.setText(datetime.now().strftime("[ %H:%M:%S  %d/%m/%Y ]"))
        clock_timer = QTimer(self)
        clock_timer.timeout.connect(update_clock)
        clock_timer.start(1000)
        update_clock()

        root_layout.addWidget(status_bar)

        # ── Main Content ──
        content = QWidget()
        content.setStyleSheet("background: transparent;")
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(0, 0, 0, 0)

        self.tabs = AnimatedTabBar()
        self.automation_ui = IOEAutomationUI(self.user_data, self.supabase)
        self.account_settings_ui = AccountSettingsUI(self.user_data)
        self.multi_account_ui = MultiAccountUI(self.user_data)
        self.about_ui = AboutHelpUI()
        self.notification_tab = QWidget()
        self.notification_tab.setStyleSheet("background: transparent;")
        self.setup_notification_tab()

        self.tabs.addTab(self.automation_ui,        "🤖  TỰ ĐỘNG HÓA IOE")
        self.tabs.addTab(self.multi_account_ui,     "👥  MULTI-ACCOUNT")
        self.tabs.addTab(self.account_settings_ui,  "⚙   CÀI ĐẶT TÀI KHOẢN")
        self.tabs.addTab(self.notification_tab,     "🔔  THÔNG BÁO")
        self.tabs.addTab(self.about_ui,             "ℹ   GIỚI THIỆU")
        self.tabs.setCurrentIndex(0)

        content_layout.addWidget(self.tabs)
        root_layout.addWidget(content)

        # ── Scanline overlay ──
        self.scanline = ScanlineWidget(root)
        self.scanline.lower()
        self.particle_bg.raise_()
        self.scanline.raise_()
        self.tabs.raise_()

    def setup_notification_tab(self):
        layout = QVBoxLayout(self.notification_tab)
        layout.setContentsMargins(30, 20, 30, 20)
        layout.setSpacing(16)

        title = GlowLabel("🔔  BẢNG TIN HỆ THỐNG", "#FF006E")
        title.setFont(QFont("Courier New", 18, QFont.Weight.Bold))
        title.setStyleSheet("color: #FF006E; letter-spacing: 4px;")
        layout.addWidget(title)

        self.notif_table = QTableWidget()
        self.notif_table.setColumnCount(2)
        self.notif_table.setHorizontalHeaderLabels(["NGÀY", "NỘI DUNG THÔNG BÁO"])
        self.notif_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.notif_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.notif_table.setAlternatingRowColors(True)
        self.notif_table.setShowGrid(False)
        self.notif_table.verticalHeader().setVisible(False)
        self.notif_table.setStyleSheet("""
            QTableWidget {
                background: #080B0F;
                border: 1px solid rgba(255,0,110,25);
                border-radius: 10px;
                color: #E6EDF3;
            }
            QTableWidget::item { padding: 10px; }
            QTableWidget::item:alternate { background: #0D1117; }
        """)
        layout.addWidget(self.notif_table)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if hasattr(self, 'particle_bg'):
            self.particle_bg.resize(self.centralWidget().size())
        if hasattr(self, 'scanline'):
            self.scanline.resize(self.centralWidget().size())


def main():
    app = QApplication(sys.argv)
    app.setStyleSheet(GLOBAL_STYLESHEET)
    app.setApplicationName("IOE Tool")
    app.setApplicationVersion("2.0")
    app.setFont(QFont("Courier New", 11))

    try:
        for icon_path in ['logo.ico', 'logo.png', 'logo.jpg', 'icon.png', 'app.png']:
            if os.path.exists(icon_path):
                app.setWindowIcon(QIcon(icon_path))
                break
    except Exception:
        pass

    window = MainWindow()
    window.showMaximized()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()