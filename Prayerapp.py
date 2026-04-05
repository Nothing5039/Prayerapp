import sys
import json
import requests
import random
import math
from datetime import datetime, timedelta
from PyQt6.QtWidgets import *
from PyQt6.QtCore import *
from PyQt6.QtGui import *


# --- CONSTANTS & CONFIG ---
PRAYERS = ["Fajr", "Dhuhr", "Asr", "Maghrib", "Isha"]
PRAYER_EMOJIS = {"Fajr": "🌅", "Dhuhr": "☀️", "Asr": "🌤️", "Maghrib": "🌅", "Isha": "🌙"}
SUNAN_RAWATIB = {
    "Fajr": "2 Sunnah Before",
    "Dhuhr": "4 Before, 2 After",
    "Asr": "4 Sunnah Before (Optional)",
    "Maghrib": "2 Sunnah After",
    "Isha": "2 After + Witr"
}

HADITHS = {
    "Foundations of Faith": [
        {"title": "Intentions", "text": "Actions are but by intentions...", "source": "Bukhari"},
        {"title": "Faith", "text": "Belief in Allah, angels, books, messengers, resurrection, and predestination", "source": "Bukhari 50"},
        {"title": "Islam", "text": "Worshipping Allah, offering prayers, paying Zakat, and fasting Ramadan", "source": "Bukhari 50"},
        {"title": "Ihsan (Excellence)", "text": "Worship Allah as if you see Him", "source": "Bukhari 50"},
        {"title": "Perfection of Faith", "text": "None of you truly believes until he loves for his brother what he loves for himself", "source": "Bukhari & Muslim"},
        {"title": "Unity", "text": "The believer to the believer is like a solid structure, one part supporting the other", "source": "Bukhari"},
        {"title": "Sincerity", "text": "Religion is nasihah (sincerity/sincere advice)", "source": "Muslim"},
        {"title": "Signs of a Hypocrite", "text": "Lying, breaking promises, and betraying trust", "source": "Bukhari"},
        {"title": "Repentance", "text": "Sins are erased by sincere repentance and seeking forgiveness", "source": "Muslim"},
        {"title": "Allah's Mercy", "text": "Allah's mercy prevails over His wrath", "source": "Muslim"},
    ],
    "Virtues & Manners (Akhlaq)": [
        {"title": "Good Character", "text": "The best among you are those who have the best manners", "source": "Bukhari"},
        {"title": "Guarding the Tongue", "text": "Whoever believes in Allah and the Last Day should speak good or remain silent", "source": "Bukhari"},
        {"title": "Anger Management", "text": "Do not become angry", "source": "Bukhari"},
        {"title": "Kindness", "text": "Whoever does not show mercy will not be shown mercy", "source": "Bukhari/ZamZam"},
        {"title": "Respecting Parents", "text": "Paradise lies beneath the feet of mothers", "source": "Nasa'i"},
        {"title": "Helping Others", "text": "Allah helps the servant as long as the servant helps his brother", "source": "Muslim"},
        {"title": "Charity", "text": "Every act of goodness is charity", "source": "Bukhari"},
        {"title": "Smiling", "text": "Smiling in the face of your brother is charity", "source": "Tirmidhi"},
        {"title": "Hospitality", "text": "Whoever believes in Allah... should honor his neighbor/guest", "source": "Bukhari"},
        {"title": "Avoiding Suspicion", "text": "Beware of suspicion, for suspicion is the falsest of talk", "source": "Bukhari"},
    ],
    "Daily Life & Sunnah": [
        {"title": "Eating Manners", "text": "Eat with your right hand and eat from what is directly in front of you", "source": "Bukhari"},
        {"title": "Cleanliness", "text": "Cleanliness is half of faith", "source": "Muslim"},
        {"title": "Greeting", "text": "Spread the greeting of Salam", "source": "Muslim"},
        {"title": "Yawning", "text": "If one of you yawns, let him cover his mouth", "source": "Muslim"},
        {"title": "Sleeping Manners", "text": "Sleeping on the right side and reciting dhikr", "source": "Bukhari"},
        {"title": "Modesty", "text": "Modesty is part of faith", "source": "Bukhari"},
        {"title": "Moderation", "text": "Religion is easy... whoever overburdens himself... will not be able to continue", "source": "Bukhari/ZamZam"},
        {"title": "Good Habits", "text": "Trimming the mustache and growing the beard", "source": "Muslim"},
        {"title": "Respecting Food", "text": "Never criticizing food; if liking it, eat; otherwise, leave it", "source": "Bukhari"},
        {"title": "Water Rights", "text": "Not wasting water even if at a running river", "source": "Ibn Majah"},
    ],
    "Spirituality & Hereafter": [
        {"title": "Dhikr", "text": "The most beloved words to Allah are four: Subhanallah, Alhamdulillah, La ilaha illallah, Allahu Akbar", "source": "Muslim"},
        {"title": "Virtue of Knowledge", "text": "Whoever takes a path to seek knowledge, Allah makes easy for him a path to Paradise", "source": "Muslim"},
        {"title": "Remembering Death", "text": "Increase in remembering the destroyer of pleasures (death)", "source": "Tirmidhi"},
        {"title": "The Best People", "text": "The best of you are those who learn the Quran and teach it", "source": "Bukhari"},
        {"title": "Dua", "text": "Supplication (Dua) is worship", "source": "Tirmidhi"},
        {"title": "Value of Time", "text": "Take advantage of five, before five: youth before old age, health before sickness...", "source": "Hakim"},
        {"title": "Paradise & Hardship", "text": "Paradise is surrounded by hardships, and Hell is surrounded by desires", "source": "Muslim"},
        {"title": "Company", "text": "A person is on the religion of his companion", "source": "Tirmidhi"},
        {"title": "Reliance on Allah", "text": "If you were to rely on Allah as He should be relied on, He would provide for you", "source": "Tirmidhi"},
        {"title": "Good Deeds", "text": "The most beloved deeds to Allah are those that are most consistent, even if small", "source": "Bukhari"},
    ],
    "Rights & Social Justice": [
        {"title": "Rights of a Muslim", "text": "Returning salams, visiting the sick, attending funerals", "source": "Muslim"},
        {"title": "Oppression", "text": "Beware of injustice, for injustice will be darkness on the Day of Resurrection", "source": "Muslim"},
        {"title": "Helping the Oppressed", "text": "Help your brother, whether he is an oppressor or he is oppressed", "source": "Bukhari"},
        {"title": "Trustworthiness", "text": "There is no faith for one who has no trust", "source": "Ahmad"},
        {"title": "Rights of Widows/Poor", "text": "Taking care of them is like jihad", "source": "Bukhari"},
        {"title": "Protecting Reputation", "text": "Whoever defends the honor of his brother, Allah will protect his face from the fire", "source": "Tirmidhi"},
        {"title": "Generosity", "text": "The upper hand is better than the lower hand", "source": "Bukhari"},
        {"title": "Not Spying", "text": "Do not spy on one another", "source": "Muslim"},
        {"title": "Good Advice", "text": "Whoever guides someone to goodness will have a reward like the one who does it", "source": "Muslim"},
        {"title": "Finality of Knowledge", "text": "If you ask, then ask Allah [alone]... The pens have been lifted and the pages have dried", "source": "Tirmidhi"},
    ],
}

COLORS = {
    "bg_primary": "#0f172a",
    "bg_secondary": "#1e293b",
    "accent": "#2dd4bf",
    "accent_dark": "#0d9488",
    "text_primary": "#f8fafc",
    "text_secondary": "#94a3b8",
    "border": "#334155",
    "success": "#10b981",
    "warning": "#f59e0b",
    "danger": "#ef4444",
}

COLORS_LIGHT = {
    "bg_primary": "#ffffff",
    "bg_secondary": "#f8fafc",
    "accent": "#0ea5e9",
    "accent_dark": "#0284c7",
    "text_primary": "#0f172a",
    "text_secondary": "#64748b",
    "border": "#e2e8f0",
    "success": "#10b981",
    "warning": "#f59e0b",
    "danger": "#ef4444",
}


class DataManager:
    def __init__(self, filename="spiritual_log.json"):
        self.filename = filename
        self.data = self.load()

    def load(self):
        try:
            with open(self.filename, "r") as f:
                return json.load(f)
        except:
            return {
                "qaza": {p: 0 for p in PRAYERS},
                "tasbih": 0,
                "timings": {p: "--:--" for p in PRAYERS},
                "last_city": "London",
                "last_country": "UK",
                "last_update": "",
                "latitude": 51.5074,
                "longitude": -0.1278,
                "theme": "dark",  # Default to dark theme
                "notifications": True,
                "reminder_minutes": 10,
                "time_format": "12h"
            }

    def save(self):
        with open(self.filename, "w") as f:
            json.dump(self.data, f, indent=4)


class ApiWorker(QThread):
    finished = pyqtSignal(dict)
    error = pyqtSignal(str)
    progress = pyqtSignal(str)

    def __init__(self, city, country):
        super().__init__()
        self.city = city
        self.country = country

    def run(self):
        try:
            self.progress.emit("Connecting to prayer API...")
            url = "http://api.aladhan.com/v1/timingsByCity"
            params = {"city": self.city, "country": self.country, "method": 2}
            response = requests.get(url, params=params, timeout=12)
            response.raise_for_status()
            self.progress.emit("Processing prayer times...")
            self.finished.emit(response.json()["data"])
        except Exception as e:
            self.error.emit(str(e))


class IslamicCalendar:
    @staticmethod
    def gregorian_to_hijri(g_date):
        y = g_date.year
        m = g_date.month
        d = g_date.day

        if m <= 2:
            y -= 1
            m += 12

        a = y // 100
        b = 2 - a + (a // 4)
        jd = int(365.25 * (y + 4716)) + int(30.6001 * (m + 1)) + d + b - 1524.5

        l = int(jd + 68569)
        n = int((4 * l) / 146097)
        l = l - int((146097 * n + 3) / 4)
        i = int((4000 * (l + 1)) / 1461001)
        l = l - int((1461 * i) / 4) + 31
        j = int((80 * l) / 2447)
        d_h = l - int((2447 * j) / 80)
        l = int(j / 11)
        m_h = j + 2 - (12 * l)
        y_h = 100 * (n - 49) + i + l

        return int(y_h), int(m_h), int(d_h)

    @staticmethod
    def get_hijri_month_name(month):
        months = [
            "Muharram", "Safar", "Rabi' al-awwal", "Rabi' al-thani",
            "Jumada al-awwal", "Jumada al-thani", "Rajab", "Sha'ban",
            "Ramadan", "Shawwal", "Dhu al-Qi'dah", "Dhu al-Hijjah"
        ]
        return months[month - 1] if 1 <= month <= 12 else "Unknown"


class GradientButton(QPushButton):
    def __init__(self, text="", parent=None):
        super().__init__(text, parent)
        self.setMinimumHeight(45)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        rect = self.rect()
        gradient = QLinearGradient(0, 0, rect.width(), rect.height())
        gradient.setColorAt(0, QColor(COLORS["accent_dark"]))
        gradient.setColorAt(1, QColor(COLORS["accent"]))

        painter.fillRect(rect, gradient)
        painter.setPen(QPen(QColor(COLORS["text_primary"]), 1))
        painter.drawRoundedRect(rect, 8, 8)

        painter.setPen(QColor(COLORS["text_primary"]))
        painter.setFont(self.font())
        painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, self.text())


class MuslimHub(QMainWindow):
    prayer_notification = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.db = DataManager()
        self.prayer_widgets = {}
        self.prayer_end_widgets = {}
        self.detail_cards = {}
        self.qaza_labels = {}
        self.current_qibla_angle = 50
        self.last_prayer_notified = None

        self.init_ui()
        self.setup_tray()

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_live_clock)
        self.timer.start(1000)

        self.apply_timings(self.db.data.get("timings", {}))
        self.refresh_stats()
        self.fetch_new_data()

    def format_time(self, time_str):
        """Format time based on user preference (12h or 24h)"""
        if time_str == "--:--":
            return "--:--"
        try:
            time_format = self.db.data.get("time_format", "12h")
            if time_format == "24h":
                return time_str  # Return military time as-is (HH:MM)
            else:
                return datetime.strptime(time_str, "%H:%M").strftime("%I:%M %p")
        except Exception as e:
            print(f"Error in format_time: {e}")
            return time_str

    def init_ui(self):
        self.setWindowTitle("Muslim Hub Pro 🕌")
        screen = QGuiApplication.primaryScreen()
        if screen:
            available = screen.availableGeometry()
            self.resize(int(available.width() * 0.94), int(available.height() * 0.92))
            self.setMinimumSize(int(available.width() * 0.7), int(available.height() * 0.7))
        else:
            self.resize(1400, 950)
            self.setMinimumSize(1200, 800)
        self.setWindowIcon(QIcon())

        self.apply_stylesheet()

        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        sidebar = self.create_sidebar()
        main_layout.addWidget(sidebar)
        main_layout.addWidget(self.tabs, 4)

        self.setup_dashboard_tab()
        self.setup_prayer_times_tab()
        self.setup_qaza_tab()
        self.setup_tasbih_tab()
        self.setup_wudu_tab()
        self.setup_hadiths_tab()
        self.setup_settings_tab()

        self.set_active_nav(0)

    def apply_stylesheet(self):
        theme = self.db.data.get("theme", "dark")
        colors = COLORS_LIGHT if theme == "light" else COLORS
        
        stylesheet = f"""
            QMainWindow {{ background-color: {colors["bg_primary"]}; }}
            QFrame#Sidebar {{ background: linear-gradient(180deg, {colors["bg_secondary"]}, {colors["bg_primary"]}); border-radius: 0px; }}
            QLabel {{ font-family: 'Segoe UI'; color: {colors["text_primary"]}; }}
            QPushButton#NavBtn {{ 
                padding: 12px 15px; text-align: left; border: none; 
                font-weight: bold; color: {colors["text_secondary"]}; border-radius: 8px;
                background: transparent;
            }}
            QPushButton#NavBtn:hover {{ background-color: {colors["border"]}; color: {colors["text_primary"]}; }}
            QPushButton#NavBtn:pressed {{ background-color: {colors["accent_dark"]}; color: {colors["text_primary"]}; }}
            QFrame#PrayerCard {{ 
                background: {colors["bg_secondary"]}; border-radius: 12px; padding: 10px; 
                border: 1px solid {colors["border"]}; 
            }}
            QFrame#PrayerCard:hover {{ border: 1px solid {colors["accent"]}; }}
            QLineEdit {{ 
                background-color: {colors["border"]}; color: {colors["text_primary"]}; 
                border: 2px solid {colors["border"]}; border-radius: 8px; padding: 10px; 
                font-size: 12px;
            }}
            QLineEdit:focus {{ border: 2px solid {colors["accent"]}; }}
            QPushButton {{ 
                background: {colors["accent_dark"]}; color: {colors["text_primary"]}; 
                border: none; border-radius: 8px; padding: 10px 16px; font-weight: bold; 
                font-size: 12px;
            }}
            QPushButton:hover {{ background: {colors["accent"]}; }}
            QPushButton:pressed {{ background: #0d7472; }}
            QScrollArea {{ border: none; background: transparent; }}
            QScrollBar:vertical {{
                background: transparent;
                width: 8px;
            }}
            QScrollBar::handle:vertical {{
                background: {colors["accent"]};
                border-radius: 4px;
                min-height: 20px;
            }}
            QScrollBar::handle:vertical:hover {{
                background: {colors["text_secondary"]};
            }}
            QMessageBox QLabel {{ color: {colors["text_primary"]}; }}
            QMessageBox {{ background-color: {colors["bg_secondary"]}; }}
            QSpinBox {{ background-color: {colors["border"]}; color: {colors["text_primary"]}; border: 2px solid {colors["border"]}; border-radius: 6px; padding: 5px; }}
            QCheckBox {{ color: {colors["text_primary"]}; }}
            QComboBox {{ 
                background-color: {colors["border"]}; color: {colors["text_primary"]}; 
                border: 2px solid {colors["border"]}; border-radius: 8px; padding: 8px;
                font-size: 12px;
            }}
            QComboBox::drop-down {{ border: none; }}
            QComboBox::down-arrow {{ background: {colors["accent"]}; }}
        """
        self.setStyleSheet(stylesheet)

    def create_sidebar(self):
        sidebar = QFrame(objectName="Sidebar")
        sidebar.setFixedWidth(270)
        sidebar.setStyleSheet(f"QFrame#Sidebar {{ background: linear-gradient(180deg, {COLORS['bg_secondary']} 0%, {COLORS['bg_primary']} 100%); }}")
        side_lyt = QVBoxLayout(sidebar)
        side_lyt.setContentsMargins(15, 20, 15, 20)
        side_lyt.setSpacing(15)

        header = QLabel("🕌 MUSLIM HUB")
        header.setStyleSheet(f"font-size: 20px; font-weight: 900; color: {COLORS['accent']}; margin-bottom: 10px;")
        side_lyt.addWidget(header)

        divider = QFrame()
        divider.setFixedHeight(2)
        divider.setStyleSheet(f"background-color: {COLORS['border']};")
        side_lyt.addWidget(divider)

        self.tabs = QStackedWidget()
        nav_items = [
            ("🕌 Dashboard", 0),
            ("⏰ Prayer Times", 1),
            ("📉 Qaza Tracker", 2),
            ("📿 Tasbih", 3),
            ("🧼 Wudu", 4),
            ("📚 Hadiths", 5),
            ("⚙️ Settings", 6)
        ]

        self.nav_buttons = []
        for text, idx in nav_items:
            btn = QPushButton(text, objectName="NavBtn")
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.clicked.connect(lambda _, i=idx: self.set_active_nav(i))
            self.nav_buttons.append(btn)
            side_lyt.addWidget(btn)

        side_lyt.addStretch()

        status_title = QLabel("Status")
        status_title.setStyleSheet(f"font-size: 11px; font-weight: bold; color: {COLORS['text_secondary']};")
        side_lyt.addWidget(status_title)

        self.status_label = QLabel("✓ Ready")
        self.status_label.setStyleSheet(f"font-size: 12px; color: {COLORS['success']}; font-weight: bold;")
        side_lyt.addWidget(self.status_label)

        self.location_label = QLabel("📍 London, UK")
        self.location_label.setStyleSheet(f"font-size: 10px; color: {COLORS['text_secondary']};")
        side_lyt.addWidget(self.location_label)

        next_prayer_title = QLabel("Next Prayer")
        next_prayer_title.setStyleSheet(f"font-size: 10px; font-weight: bold; color: {COLORS['text_secondary']}; margin-top: 15px;")
        side_lyt.addWidget(next_prayer_title)

        self.next_prayer_display = QLabel("--:--")
        self.next_prayer_display.setStyleSheet(f"font-size: 14px; font-weight: 900; color: {COLORS['accent']};")
        side_lyt.addWidget(self.next_prayer_display)

        return sidebar

    def set_active_nav(self, idx):
        self.tabs.setCurrentIndex(idx)
        for i, btn in enumerate(self.nav_buttons):
            if i == idx:
                btn.setStyleSheet(f"""
                    QPushButton#NavBtn {{ 
                        padding: 12px 15px; text-align: left; border: none; 
                        font-weight: bold; color: white; border-radius: 8px;
                        background-color: {COLORS["accent_dark"]};
                    }}
                    QPushButton#NavBtn:hover {{ background-color: {COLORS["accent"]}; }}
                """)
            else:
                btn.setStyleSheet(f"""
                    QPushButton#NavBtn {{ 
                        padding: 12px 15px; text-align: left; border: none; 
                        font-weight: bold; color: {COLORS["text_secondary"]}; border-radius: 8px;
                        background: transparent;
                    }}
                    QPushButton#NavBtn:hover {{ background-color: {COLORS["border"]}; color: white; }}
                """)

    def setup_dashboard_tab(self):
        page = QWidget()
        page_lyt = QVBoxLayout(page)
        page_lyt.setContentsMargins(0, 0, 0, 0)
        page_lyt.setSpacing(0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        dashboard_container = QWidget()
        lyt = QVBoxLayout(dashboard_container)
        lyt.setContentsMargins(25, 25, 25, 25)
        lyt.setSpacing(20)

        hero = QFrame()
        hero.setFixedHeight(260)
        hero.setStyleSheet(f"""
            QFrame {{ 
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1, 
                    stop:0 {COLORS["accent_dark"]}, stop:1 {COLORS["accent"]}); 
                border-radius: 16px;
                border: 2px solid {COLORS["accent"]};
            }}
        """)
        hero_lyt = QVBoxLayout(hero)
        hero_lyt.setContentsMargins(30, 30, 30, 30)
        hero_lyt.setSpacing(10)

        self.lbl_clock = QLabel("00:00:00", alignment=Qt.AlignmentFlag.AlignCenter)
        self.lbl_clock.setStyleSheet(f"font-size: 72px; font-weight: 900; color: {COLORS['bg_primary']}; letter-spacing: 2px;")
        self.lbl_next_prayer = QLabel("Calculating next prayer...", alignment=Qt.AlignmentFlag.AlignCenter)
        self.lbl_next_prayer.setStyleSheet(f"font-size: 16px; color: rgba(15, 23, 42, 0.8); font-weight: 600;")
        self.lbl_gregorian = QLabel("📅 --")
        self.lbl_gregorian.setStyleSheet(f"font-size: 14px; color: {COLORS['text_primary']};")
        self.lbl_hijri = QLabel("🌙 --")
        self.lbl_hijri.setStyleSheet(f"font-size: 14px; color: {COLORS['text_primary']};")

        hero_lyt.addWidget(self.lbl_clock)
        hero_lyt.addWidget(self.lbl_next_prayer)
        hero_lyt.addWidget(self.lbl_gregorian)
        hero_lyt.addWidget(self.lbl_hijri)
        lyt.addWidget(hero)

        current_prayer_label = QLabel("🕐 Current Prayer")
        current_prayer_label.setStyleSheet(f"font-size: 16px; font-weight: bold; color: {COLORS['accent']};")
        lyt.addWidget(current_prayer_label)

        self.current_prayer_card = self.create_current_prayer_card()
        lyt.addWidget(self.current_prayer_card)

        stats_container = QWidget()
        stats_lyt = QHBoxLayout(stats_container)
        stats_lyt.setContentsMargins(0, 0, 0, 0)
        stats_lyt.setSpacing(15)
        stats_container.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        qaza_card = self.create_stat_card("📉 Total Qaza", "0")
        self.qaza_stat_label = qaza_card.findChild(QLabel, "stat_value")
        stats_lyt.addWidget(qaza_card)

        tasbih_card = self.create_stat_card("📿 Tasbih Today", "0")
        self.tasbih_stat_label = tasbih_card.findChild(QLabel, "stat_value")
        stats_lyt.addWidget(tasbih_card)

        prayers_today_card = self.create_stat_card("✅ Prayers Today", str(len(PRAYERS)))
        stats_lyt.addWidget(prayers_today_card)

        lyt.addWidget(stats_container)

        actions_card = self.create_quick_actions_card()
        lyt.addWidget(actions_card)

        inspire_card = self.create_inspire_card()
        lyt.addWidget(inspire_card)

        qibla_label = QLabel("🧭 Qibla Direction")
        qibla_label.setStyleSheet(f"font-size: 14px; font-weight: bold; color: {COLORS['accent']}; margin-top: 10px;")
        lyt.addWidget(qibla_label)

        q_frame = QFrame(objectName="PrayerCard")
        q_lyt = QHBoxLayout(q_frame)
        q_lyt.setContentsMargins(15, 15, 15, 15)
        q_lyt.setSpacing(15)

        self.qibla_compass = QLabel()
        self.qibla_compass.setFixedSize(180, 180)
        self.qibla_compass.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.draw_qibla_compass()

        q_info = QVBoxLayout()
        q_info.setSpacing(10)

        q_deg = QLabel(f"🧭 Qibla Bearing: ~{self.current_qibla_angle}°")
        q_deg.setStyleSheet(f"font-size: 13px; font-weight: bold; color: {COLORS['accent']};")
        q_info.addWidget(q_deg)

        q_desc = QLabel("Face the golden needle towards Mecca for prayer\nFind North and adjust accordingly", alignment=Qt.AlignmentFlag.AlignLeft)
        q_desc.setStyleSheet(f"font-size: 11px; color: {COLORS['text_secondary']}; line-height: 1.6;")
        q_desc.setWordWrap(True)
        q_info.addWidget(q_desc)

        q_info.addStretch()

        q_lyt.addWidget(self.qibla_compass)
        q_lyt.addLayout(q_info)

        lyt.addWidget(q_frame)

        scroll.setWidget(dashboard_container)
        page_lyt.addWidget(scroll)
        self.tabs.addWidget(page)

    def create_stat_card(self, title, value):
        card = QFrame(objectName="PrayerCard")
        card.setFixedHeight(100)
        c_lyt = QVBoxLayout(card)
        c_lyt.setContentsMargins(12, 12, 12, 12)
        c_lyt.setSpacing(8)

        title_lbl = QLabel(title)
        title_lbl.setStyleSheet(f"font-size: 11px; font-weight: bold; color: {COLORS['text_secondary']};")

        value_lbl = QLabel(value)
        value_lbl.setObjectName("stat_value")
        value_lbl.setStyleSheet(f"font-size: 28px; font-weight: 900; color: {COLORS['accent']};")

        c_lyt.addWidget(title_lbl)
        c_lyt.addWidget(value_lbl)
        c_lyt.addStretch()

        return card

    def create_quick_actions_card(self):
        card = QFrame(objectName="PrayerCard")
        c_lyt = QVBoxLayout(card)
        c_lyt.setContentsMargins(15, 15, 15, 15)
        c_lyt.setSpacing(12)

        title = QLabel("⚡ Quick Actions")
        title.setStyleSheet(f"font-size: 14px; font-weight: bold; color: {COLORS['accent']};")
        c_lyt.addWidget(title)

        btn_lyt = QHBoxLayout()
        btn_lyt.setSpacing(10)

        btn_times = QPushButton("⏰ View All Times")
        btn_times.setFixedHeight(38)
        btn_times.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_times.clicked.connect(lambda: self.set_active_nav(1))
        btn_lyt.addWidget(btn_times)

        btn_qaza = QPushButton("📉 Track Qaza")
        btn_qaza.setFixedHeight(38)
        btn_qaza.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_qaza.clicked.connect(lambda: self.set_active_nav(2))
        btn_lyt.addWidget(btn_qaza)

        btn_tasbih = QPushButton("📿 Open Tasbih")
        btn_tasbih.setFixedHeight(38)
        btn_tasbih.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_tasbih.clicked.connect(lambda: self.set_active_nav(3))
        btn_lyt.addWidget(btn_tasbih)

        c_lyt.addLayout(btn_lyt)

        return card

    def create_current_prayer_card(self):
        card = QFrame(objectName="PrayerCard")
        c_lyt = QVBoxLayout(card)
        c_lyt.setContentsMargins(20, 20, 20, 20)
        c_lyt.setSpacing(12)

        self.current_prayer_name = QLabel("Awaiting next prayer...")
        self.current_prayer_name.setStyleSheet(f"font-weight: bold; color: {COLORS['accent']}; font-size: 18px;")

        self.current_prayer_time = QLabel("--:--")
        self.current_prayer_time.setStyleSheet(f"font-size: 48px; font-weight: 900; color: {COLORS['text_primary']}; letter-spacing: 2px;")

        self.current_prayer_details = QLabel()
        self.current_prayer_details.setStyleSheet(f"font-size: 12px; color: {COLORS['text_secondary']}; line-height: 1.6;")
        self.current_prayer_details.setWordWrap(True)

        self.current_prayer_sunnah = QLabel()
        self.current_prayer_sunnah.setStyleSheet(f"font-size: 11px; color: {COLORS['accent']}; font-weight: 600;")
        self.current_prayer_sunnah.setWordWrap(True)

        c_lyt.addWidget(self.current_prayer_name)
        c_lyt.addWidget(self.current_prayer_time)
        c_lyt.addWidget(self.current_prayer_details)
        c_lyt.addWidget(self.current_prayer_sunnah)

        return card

    def create_inspire_card(self):
        card = QFrame(objectName="PrayerCard")
        c_lyt = QVBoxLayout(card)
        c_lyt.setContentsMargins(15, 15, 15, 15)
        c_lyt.setSpacing(10)

        title = QLabel("✨ Daily Reminder")
        title.setStyleSheet(f"font-size: 14px; font-weight: bold; color: {COLORS['accent']};")
        c_lyt.addWidget(title)

        quotes = [
            "\"Indeed, with hardship comes ease.\" - Quran 94:5",
            "\"The best of you are those who are best to their families.\" - Prophet Muhammad ﷺ",
            "\"Verily in the remembrance of Allah do hearts find rest.\" - Quran 13:28",
            "\"Fear Allah and you will find no one more worthy of blame.\" - Prophet Muhammad ﷺ",
            "\"Allah does not burden a soul beyond that it can bear.\" - Quran 2:286",
            "\"And We have already created man, and We know what his soul whispers to him.\" - Quran 50:16"
        ]

        quote_lbl = QLabel(f"💭 {random.choice(quotes)}")
        quote_lbl.setStyleSheet(f"font-size: 11px; color: {COLORS['text_secondary']}; line-height: 1.8; font-style: italic;")
        quote_lbl.setWordWrap(True)
        c_lyt.addWidget(quote_lbl)

        return card

    def setup_prayer_times_tab(self):
        page = QWidget()
        lyt = QVBoxLayout(page)
        lyt.setContentsMargins(25, 25, 25, 25)
        lyt.setSpacing(20)

        date_frame = QFrame(objectName="PrayerCard")
        date_lyt = QVBoxLayout(date_frame)
        date_lyt.setContentsMargins(20, 20, 20, 20)
        date_lyt.setSpacing(10)

        self.lbl_gregorian = QLabel("📅 Gregorian: --")
        self.lbl_gregorian.setStyleSheet(f"font-size: 14px; font-weight: bold; color: {COLORS['accent']};")
        date_lyt.addWidget(self.lbl_gregorian)

        self.lbl_hijri = QLabel("🌙 Hijri: --")
        self.lbl_hijri.setStyleSheet(f"font-size: 14px; font-weight: bold; color: {COLORS['accent']};")
        date_lyt.addWidget(self.lbl_hijri)

        self.lbl_time_now = QLabel("🕐 Current Time: --:--:--")
        self.lbl_time_now.setStyleSheet(f"font-size: 13px; color: {COLORS['text_secondary']};")
        date_lyt.addWidget(self.lbl_time_now)

        lyt.addWidget(date_frame)

        prayers_title = QLabel("⏰ Detailed Prayer Times")
        prayers_title.setStyleSheet(f"font-size: 18px; font-weight: bold; color: {COLORS['accent']};")
        lyt.addWidget(prayers_title)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll_widget = QWidget()
        scroll_lyt = QVBoxLayout(scroll_widget)
        scroll_lyt.setSpacing(12)

        for p in PRAYERS:
            prayer_card = self.create_detailed_prayer_card(p)
            scroll_lyt.addWidget(prayer_card)

        scroll_lyt.addStretch()
        scroll.setWidget(scroll_widget)
        lyt.addWidget(scroll)

        self.tabs.addWidget(page)

    def create_detailed_prayer_card(self, prayer):
        card = QFrame(objectName="PrayerCard")
        c_lyt = QVBoxLayout(card)
        c_lyt.setContentsMargins(20, 20, 20, 20)
        c_lyt.setSpacing(12)

        header = QLabel(f"{PRAYER_EMOJIS[prayer]} {prayer.upper()}")
        header.setStyleSheet(f"font-size: 16px; font-weight: bold; color: {COLORS['accent']};")
        c_lyt.addWidget(header)

        start_layout = QHBoxLayout()
        start_lbl = QLabel("⏱️ Start Time:")
        start_lbl.setStyleSheet(f"font-size: 12px; color: {COLORS['text_secondary']}; min-width: 120px;")
        start_time = QLabel("--:--")
        start_time.setStyleSheet(f"font-size: 18px; font-weight: bold; color: {COLORS['accent']};")
        self.prayer_widgets[f"{prayer}_start"] = start_time
        start_layout.addWidget(start_lbl)
        start_layout.addWidget(start_time)
        start_layout.addStretch()
        c_lyt.addLayout(start_layout)

        end_layout = QHBoxLayout()
        end_lbl = QLabel("⏹️ End Time:")
        end_lbl.setStyleSheet(f"font-size: 12px; color: {COLORS['text_secondary']}; min-width: 120px;")
        end_time = QLabel("--:--")
        end_time.setStyleSheet(f"font-size: 18px; font-weight: bold; color: {COLORS['danger']};")
        self.prayer_end_widgets[prayer] = end_time
        end_layout.addWidget(end_lbl)
        end_layout.addWidget(end_time)
        end_layout.addStretch()
        c_lyt.addLayout(end_layout)

        sunnah = QLabel(SUNAN_RAWATIB[prayer])
        sunnah.setStyleSheet(f"font-size: 11px; color: {COLORS['text_secondary']}; font-style: italic;")
        sunnah.setWordWrap(True)
        c_lyt.addWidget(sunnah)

        divider = QFrame()
        divider.setFixedHeight(1)
        divider.setStyleSheet(f"background-color: {COLORS['border']};")
        c_lyt.addWidget(divider)

        self.detail_cards[prayer] = card
        return card

    def draw_qibla_compass(self):
        pixmap = QPixmap(240, 240)
        pixmap.fill(QColor(COLORS["bg_secondary"]))

        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        center = 120

        gradient = QRadialGradient(center, center, 110)
        gradient.setColorAt(0, QColor(COLORS["bg_secondary"]))
        gradient.setColorAt(1, QColor(COLORS["border"]))
        painter.setBrush(gradient)
        painter.setPen(QPen(QColor(COLORS["accent"]), 3))
        painter.drawEllipse(center - 105, center - 105, 210, 210)

        painter.setPen(QPen(QColor(COLORS["border"]), 1))
        painter.setBrush(QColor(COLORS["bg_primary"]))
        painter.drawEllipse(center - 75, center - 75, 150, 150)

        painter.setPen(QPen(QColor(COLORS["text_primary"]), 2))
        painter.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        directions = [("N", 0), ("E", 90), ("S", 180), ("W", 270)]
        for text, angle in directions:
            rad = math.radians(angle)
            x = center + 88 * math.sin(rad)
            y = center - 88 * math.cos(rad)
            painter.drawText(int(x) - 8, int(y) - 8, 16, 20, Qt.AlignmentFlag.AlignCenter, text)

        painter.setPen(QPen(QColor(COLORS["border"]), 1))
        for angle in range(0, 360, 10):
            rad = math.radians(angle)
            x1 = center + 70 * math.sin(rad)
            y1 = center - 70 * math.cos(rad)
            x2 = center + 80 * math.sin(rad)
            y2 = center - 80 * math.cos(rad)
            painter.drawLine(int(x1), int(y1), int(x2), int(y2))

        angle = self.current_qibla_angle
        rad = math.radians(angle)
        end_x = center + 85 * math.sin(rad)
        end_y = center - 85 * math.cos(rad)

        painter.setPen(QPen(QColor("#fbbf24"), 5))
        painter.drawLine(center, center, int(end_x), int(end_y))

        painter.setBrush(QColor("#fbbf24"))
        arrow_size = 14
        angle1 = rad + math.pi / 6
        angle2 = rad - math.pi / 6
        p1 = QPointF(end_x - arrow_size * math.cos(angle1), end_y - arrow_size * math.sin(angle1))
        p2 = QPointF(end_x - arrow_size * math.cos(angle2), end_y - arrow_size * math.sin(angle2))
        painter.drawPolygon([QPointF(end_x, end_y), p1, p2])

        painter.setPen(QPen(QColor(COLORS["bg_primary"]), 2))
        painter.setBrush(QColor(COLORS["accent"]))
        painter.drawEllipse(center - 7, center - 7, 14, 14)

        painter.end()
        self.qibla_compass.setPixmap(pixmap)

    def setup_qaza_tab(self):
        page = QWidget()
        lyt = QVBoxLayout(page)
        lyt.setContentsMargins(25, 25, 25, 25)
        lyt.setSpacing(15)

        title = QLabel("📉 Missed Prayers Tracker")
        title.setStyleSheet(f"font-size: 24px; font-weight: bold; color: {COLORS['accent']};")
        lyt.addWidget(title)

        subtitle = QLabel("Track and manage your qaza prayers")
        subtitle.setStyleSheet(f"font-size: 12px; color: {COLORS['text_secondary']}; margin-bottom: 10px;")
        lyt.addWidget(subtitle)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll_widget = QWidget()
        scroll_lyt = QVBoxLayout(scroll_widget)
        scroll_lyt.setSpacing(12)

        for p in PRAYERS:
            row = self.create_qaza_row(p)
            scroll_lyt.addWidget(row)

        scroll_lyt.addStretch()
        scroll.setWidget(scroll_widget)
        lyt.addWidget(scroll)
        self.tabs.addWidget(page)

    def create_qaza_row(self, prayer):
        row = QFrame(objectName="PrayerCard")
        r_lyt = QHBoxLayout(row)
        r_lyt.setContentsMargins(15, 15, 15, 15)
        r_lyt.setSpacing(15)

        prayer_lbl = QLabel(f"{PRAYER_EMOJIS[prayer]} {prayer}")
        prayer_lbl.setStyleSheet(f"font-size: 14px; font-weight: bold; color: {COLORS['accent']}; min-width: 100px;")

        count_lbl = QLabel(f"{self.db.data['qaza'][prayer]}")
        count_lbl.setStyleSheet(f"font-size: 20px; font-weight: 900; color: {COLORS['text_primary']}; min-width: 50px; text-align: center;")
        self.qaza_labels[prayer] = count_lbl

        btn_min = QPushButton("−")
        btn_add = QPushButton("+")
        btn_reset = QPushButton("Reset")

        for b in [btn_min, btn_add, btn_reset]:
            b.setFixedHeight(35)
            b.setMinimumWidth(50)
            b.setCursor(Qt.CursorShape.PointingHandCursor)

        btn_add.clicked.connect(lambda _, x=prayer: self.update_qaza(x, 1))
        btn_min.clicked.connect(lambda _, x=prayer: self.update_qaza(x, -1))
        btn_reset.clicked.connect(lambda _, x=prayer: self.reset_qaza(x))

        r_lyt.addWidget(prayer_lbl)
        r_lyt.addWidget(count_lbl)
        r_lyt.addStretch()
        r_lyt.addWidget(btn_min)
        r_lyt.addWidget(btn_add)
        r_lyt.addWidget(btn_reset)

        return row

    def setup_tasbih_tab(self):
        page = QWidget()
        page_lyt = QVBoxLayout(page)
        page_lyt.setContentsMargins(0, 0, 0, 0)
        page_lyt.setSpacing(0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll_widget = QWidget()
        lyt = QVBoxLayout(scroll_widget)
        lyt.setContentsMargins(25, 25, 25, 25)
        lyt.setSpacing(20)

        # Add date labels
        self.lbl_gregorian_tasbih = QLabel("📅 Gregorian: --")
        self.lbl_gregorian_tasbih.setStyleSheet(f"font-size: 14px; font-weight: bold; color: {COLORS['accent']};")
        lyt.addWidget(self.lbl_gregorian_tasbih)

        self.lbl_hijri_tasbih = QLabel("🌙 Hijri: --")
        self.lbl_hijri_tasbih.setStyleSheet(f"font-size: 14px; font-weight: bold; color: {COLORS['accent']};")
        lyt.addWidget(self.lbl_hijri_tasbih)

        title = QLabel("📿 Tasbih Counter")
        title.setStyleSheet(f"font-size: 24px; font-weight: bold; color: {COLORS['accent']};")
        lyt.addWidget(title)

        subtitle = QLabel("Glorify Allah - SubhanAllah, Alhamdulillah, Allahu Akbar")
        subtitle.setStyleSheet(f"font-size: 12px; color: {COLORS['text_secondary']}; margin-bottom: 20px;")
        lyt.addWidget(subtitle)

        self.btn_tasbih = QPushButton(str(self.db.data["tasbih"]))
        self.btn_tasbih.setFixedSize(300, 300)
        self.btn_tasbih.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_tasbih.setStyleSheet(f"""
            QPushButton {{
                border-radius: 150px; 
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1, 
                    stop:0 {COLORS["accent_dark"]}, stop:1 {COLORS["accent"]});
                color: {COLORS["bg_primary"]}; 
                font-size: 80px; font-weight: bold; 
                border: 5px solid {COLORS["accent_dark"]};
            }}
            QPushButton:hover {{
                border: 5px solid {COLORS["text_primary"]};
            }}
            QPushButton:pressed {{ 
                background: {COLORS["accent_dark"]};
            }}
        """)
        self.btn_tasbih.clicked.connect(self.increment_tasbih)

        button_container = QWidget()
        button_lyt = QHBoxLayout(button_container)
        button_lyt.addStretch()
        button_lyt.addWidget(self.btn_tasbih)
        button_lyt.addStretch()

        lyt.addWidget(button_container)

        btn_reset = QPushButton("🔄 Reset Counter")
        btn_reset.setFixedHeight(45)
        btn_reset.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_reset.setStyleSheet(f"font-size: 14px; font-weight: bold; padding: 10px;")
        btn_reset.clicked.connect(self.reset_tasbih)
        lyt.addWidget(btn_reset)

        lyt.addWidget(self.create_tasbih_info_card(
            "Core Tasbih Phrases (After Prayer)",
            [
                "• SubhanAllah (سُبْحَانَ اللّٰه): \"Glory be to Allah\" - 33 times.",
                "• Alhamdulillah (الْـحَمْـدُ للهِ): \"All praise is due to Allah\" - 33 times.",
                "• Allahu Akbar (اللّٰهُ أَكْبَرُ): \"Allah is the Greatest\" - 33 or 34 times.",
                "• Tahlil: \"La ilaha ill-Allah wahdahu la sharika lah, lahu'l-mulk wa lahu'l-hamd wa huwa 'ala kulli shay-in qadir\" - complete the 100th."
            ]
        ))

        lyt.addWidget(self.create_tasbih_info_card(
            "Other Common Daily Dhikr/Tasbih",
            [
                "• Astaghfirullah (أَسْتَغْفِرُ ٱللَّٰهَ): \"I seek forgiveness from Allah.\"",
                "• SubhanAllahi wa bihamdihi (سُبْحَانَ اللهِ وَبِحَمْدِهِ): \"Glory is to Allah and praise is to Him\" (100 times wipes away sins).",
                "• La hawla wa la quwwata illa billah (لَا حَوْلَ وَلَا قُوَّةَ إِلَّا بِٱللَّٰهِ): \"There is no power or might except with Allah.\"",
                "• SubhanAllahi wa bihamdihi, Subhan-Allahil-Azim (سُبْحَانَ اللهِ وَبِحَمْدِهِ ، سُبْحَانَ اللهِ الْعَظِيمِ): \"Glory is to Allah and praise is to Him, Glory is to Allah the Supreme.\""
            ]
        ))

        lyt.addWidget(self.create_tasbih_info_card(
            "Recommended Daily Remembrances",
            [
                "• SubhanAllah (33 times), Alhamdulillah (33 times), Allahu Akbar (34 times).",
                "• Saying \"SubhanAllahi wa bihamdihi\" 100 times daily removes sins.",
                "• Reciting \"La ilaha illallahu wahdahu la sharika lahu, lahul-mulku, wa lahul-hamdu, wa Huwa 'ala kulli shai'in Qadir\" 100 times brings immense reward and protection."
            ]
        ))

        

        

        lyt.addStretch()
        scroll.setWidget(scroll_widget)
        page_lyt.addWidget(scroll)
        self.tabs.addWidget(page)

    def create_tasbih_info_card(self, title, lines):
        card = QFrame(objectName="PrayerCard")
        c_lyt = QVBoxLayout(card)
        c_lyt.setContentsMargins(15, 15, 15, 15)
        c_lyt.setSpacing(10)

        title_lbl = QLabel(title)
        title_lbl.setStyleSheet(f"font-size: 14px; font-weight: bold; color: {COLORS['accent']};")
        c_lyt.addWidget(title_lbl)

        for line in lines:
            txt = QLabel(line)
            txt.setWordWrap(True)
            txt.setStyleSheet(f"font-size: 11px; color: {COLORS['text_secondary']}; line-height: 1.6;")
            c_lyt.addWidget(txt)

        return card

    def setup_wudu_tab(self):
        page = QWidget()
        lyt = QVBoxLayout(page)
        lyt.setContentsMargins(25, 25, 25, 25)
        lyt.setSpacing(20)

        # Add date labels
        self.lbl_gregorian_wudu = QLabel("📅 Gregorian: --")
        self.lbl_gregorian_wudu.setStyleSheet(f"font-size: 14px; font-weight: bold; color: {COLORS['accent']};")
        lyt.addWidget(self.lbl_gregorian_wudu)

        self.lbl_hijri_wudu = QLabel("🌙 Hijri: --")
        self.lbl_hijri_wudu.setStyleSheet(f"font-size: 14px; font-weight: bold; color: {COLORS['accent']};")
        lyt.addWidget(self.lbl_hijri_wudu)

        title = QLabel("🧼 Wudu Guide")
        title.setStyleSheet(f"font-size: 24px; font-weight: bold; color: {COLORS['accent']};")
        lyt.addWidget(title)

        subtitle = QLabel("Step-by-step ablution instructions and related notes.")
        subtitle.setWordWrap(True)
        subtitle.setStyleSheet(f"font-size: 12px; color: {COLORS['text_secondary']}; margin-bottom: 10px;")
        lyt.addWidget(subtitle)

        lyt.addWidget(self.create_tasbih_info_card(
            "Step-by-Step Wudu Guide",
            [
                "• Intention & Basmala: Make the intention in your heart and say Bismillah.",
                "• Wash Hands: Wash both hands up to the wrists three times.",
                "• Rinse Mouth: Rinse your mouth three times using your right hand.",
                "• Rinse Nose: Sniff water into your nostrils three times and expel it with the left hand.",
                "• Wash Face: Wash your entire face three times, from hairline to chin and ear to ear.",
                "• Wash Arms: Wash your right arm thoroughly to the elbow three times, then the left arm.",
                "• Wipe Head (Mash): Wet your hands and wipe your head once from front to back.",
                "• Wipe Ears: Clean your ears once with index fingers inside and thumbs behind the earlobes.",
                "• Wash Feet: Wash your right foot up to the ankle three times, then the left foot.",
                "• Order & Sequence: Do the steps in order without long pauses."
            ]
        ))

        lyt.addWidget(self.create_tasbih_info_card(
            "Important Wudu Notes",
            [
                "• Obligatory Steps (Fard): face, arms, head, and feet.",
                "• Wiping Socks: Allowed if socks were put on after full wudu.",
                "• Dua After Wudu: It is sunnah to recite the Shahadah after completion."
            ]
        ))

        lyt.addStretch()
        self.tabs.addWidget(page)

    def setup_hadiths_tab(self):
        page = QWidget()
        lyt = QVBoxLayout(page)
        lyt.setContentsMargins(25, 25, 25, 25)
        lyt.setSpacing(15)

        # Add date labels
        self.lbl_gregorian_hadiths = QLabel("📅 Gregorian: --")
        self.lbl_gregorian_hadiths.setStyleSheet(f"font-size: 14px; font-weight: bold; color: {COLORS['accent']};")
        lyt.addWidget(self.lbl_gregorian_hadiths)

        self.lbl_hijri_hadiths = QLabel("🌙 Hijri: --")
        self.lbl_hijri_hadiths.setStyleSheet(f"font-size: 14px; font-weight: bold; color: {COLORS['accent']};")
        lyt.addWidget(self.lbl_hijri_hadiths)

        title = QLabel("📚 Hadith Collection")
        title.setStyleSheet(f"font-size: 24px; font-weight: bold; color: {COLORS['accent']};")
        lyt.addWidget(title)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll_widget = QWidget()
        scroll_lyt = QVBoxLayout(scroll_widget)
        scroll_lyt.setContentsMargins(0, 0, 0, 0)
        scroll_lyt.setSpacing(12)

        for category, hadith_list in HADITHS.items():
            section = QFrame(objectName="PrayerCard")
            sec_lyt = QVBoxLayout(section)
            sec_lyt.setContentsMargins(15, 15, 15, 15)
            sec_lyt.setSpacing(12)

            cat_lbl = QLabel(category)
            cat_lbl.setStyleSheet(f"font-size: 16px; font-weight: bold; color: {COLORS['accent']};")
            sec_lyt.addWidget(cat_lbl)

            divider = QFrame()
            divider.setFixedHeight(1)
            divider.setStyleSheet(f"background-color: {COLORS['border']};")
            sec_lyt.addWidget(divider)

            for hadith in hadith_list:
                item_layout = QVBoxLayout()
                item_layout.setSpacing(4)

                title_lbl = QLabel(f"• {hadith['title']}")
                title_lbl.setStyleSheet(f"font-size: 12px; font-weight: 600; color: {COLORS['accent']};")
                item_layout.addWidget(title_lbl)

                text_lbl = QLabel(hadith['text'])
                text_lbl.setWordWrap(True)
                text_lbl.setStyleSheet(f"font-size: 11px; color: {COLORS['text_secondary']}; line-height: 1.6; margin-left: 15px;")
                item_layout.addWidget(text_lbl)

                source_lbl = QLabel(f"— {hadith['source']}")
                source_lbl.setWordWrap(True)
                source_lbl.setStyleSheet(f"font-size: 10px; color: {COLORS['text_secondary']}; font-style: italic; margin-left: 15px; margin-top: 4px;")
                item_layout.addWidget(source_lbl)

                item_widget = QWidget()
                item_widget.setLayout(item_layout)
                sec_lyt.addWidget(item_widget)

            scroll_lyt.addWidget(section)

        scroll_lyt.addStretch()
        scroll.setWidget(scroll_widget)
        lyt.addWidget(scroll)
        self.tabs.addWidget(page)

    def setup_settings_tab(self):
        page = QWidget()
        lyt = QVBoxLayout(page)
        lyt.setContentsMargins(25, 25, 25, 25)
        lyt.setSpacing(15)

        title = QLabel("⚙️ Settings & Configuration")
        title.setStyleSheet(f"font-size: 24px; font-weight: bold; color: {COLORS['accent']};")
        lyt.addWidget(title)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll_widget = QWidget()
        scroll_lyt = QVBoxLayout(scroll_widget)
        scroll_lyt.setSpacing(20)

        loc_section = QFrame(objectName="PrayerCard")
        loc_lyt = QVBoxLayout(loc_section)
        loc_lyt.setContentsMargins(15, 15, 15, 15)
        loc_lyt.setSpacing(12)

        loc_title = QLabel("📍 Location Configuration")
        loc_title.setStyleSheet(f"font-size: 14px; font-weight: bold; color: {COLORS['accent']};")
        loc_lyt.addWidget(loc_title)

        loc_lyt.addWidget(QLabel("City:"))
        self.city_input = QLineEdit(self.db.data.get("last_city", "London"))
        self.city_input.setPlaceholderText("Enter city name...")
        self.city_input.setFixedHeight(40)
        loc_lyt.addWidget(self.city_input)

        loc_lyt.addWidget(QLabel("Country:"))
        self.country_input = QLineEdit(self.db.data.get("last_country", "UK"))
        self.country_input.setPlaceholderText("Enter country name...")
        self.country_input.setFixedHeight(40)
        loc_lyt.addWidget(self.country_input)

        btn_save = QPushButton("💾 Save & Update Prayer Times")
        btn_save.setFixedHeight(45)
        btn_save.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_save.clicked.connect(self.save_settings)
        loc_lyt.addWidget(btn_save)

        scroll_lyt.addWidget(loc_section)

        time_section = QFrame(objectName="PrayerCard")
        time_lyt = QVBoxLayout(time_section)
        time_lyt.setContentsMargins(15, 15, 15, 15)
        time_lyt.setSpacing(12)

        time_title = QLabel("🕐 Time Format")
        time_title.setStyleSheet(f"font-size: 14px; font-weight: bold; color: {COLORS['accent']};")
        time_lyt.addWidget(time_title)

        time_format_layout = QHBoxLayout()
        time_format_lbl = QLabel("Display Format:")
        time_format_lbl.setStyleSheet(f"font-size: 12px; color: {COLORS['text_primary']};")

        self.time_format_combo = QComboBox()
        self.time_format_combo.addItem("12-Hour (AM/PM)", "12h")
        self.time_format_combo.addItem("24-Hour (Military)", "24h")
        current_format = self.db.data.get("time_format", "12h")
        self.time_format_combo.setCurrentIndex(0 if current_format == "12h" else 1)
        self.time_format_combo.setFixedWidth(200)

        time_format_layout.addWidget(time_format_lbl)
        time_format_layout.addWidget(self.time_format_combo)
        time_format_layout.addStretch()
        time_lyt.addLayout(time_format_layout)

        btn_save_time = QPushButton("💾 Save Time Format")
        btn_save_time.setFixedHeight(40)
        btn_save_time.clicked.connect(self.save_time_format)
        time_lyt.addWidget(btn_save_time)

        scroll_lyt.addWidget(time_section)

        notif_section = QFrame(objectName="PrayerCard")
        notif_lyt = QVBoxLayout(notif_section)
        notif_lyt.setContentsMargins(15, 15, 15, 15)
        notif_lyt.setSpacing(12)

        notif_title = QLabel("🔔 Notification Settings")
        notif_title.setStyleSheet(f"font-size: 14px; font-weight: bold; color: {COLORS['accent']};")
        notif_lyt.addWidget(notif_title)

        self.notif_checkbox = QCheckBox("Enable Prayer Notifications")
        self.notif_checkbox.setChecked(self.db.data.get("notifications", True))
        notif_lyt.addWidget(self.notif_checkbox)

        reminder_layout = QHBoxLayout()
        reminder_lbl = QLabel("Reminder (minutes before):")
        reminder_lbl.setStyleSheet(f"font-size: 12px; color: {COLORS['text_primary']};")
        self.reminder_spinbox = QSpinBox()
        self.reminder_spinbox.setRange(1, 60)
        self.reminder_spinbox.setValue(self.db.data.get("reminder_minutes", 10))
        self.reminder_spinbox.setFixedWidth(80)
        reminder_layout.addWidget(reminder_lbl)
        reminder_layout.addWidget(self.reminder_spinbox)
        reminder_layout.addStretch()
        notif_lyt.addLayout(reminder_layout)

        btn_save_notif = QPushButton("💾 Save Notification Settings")
        btn_save_notif.setFixedHeight(40)
        btn_save_notif.clicked.connect(self.save_notification_settings)
        notif_lyt.addWidget(btn_save_notif)

        scroll_lyt.addWidget(notif_section)

        status_section = QFrame(objectName="PrayerCard")
        status_lyt = QVBoxLayout(status_section)
        status_lyt.setContentsMargins(15, 15, 15, 15)
        status_lyt.setSpacing(12)

        status_title = QLabel("ℹ️ App Information")
        status_title.setStyleSheet(f"font-size: 14px; font-weight: bold; color: {COLORS['accent']};")
        status_lyt.addWidget(status_title)

        self.last_update_label = QLabel(f"🔄 Last Updated: {self.db.data.get('last_update', 'Never')}")
        self.last_update_label.setStyleSheet(f"font-size: 12px; color: {COLORS['text_secondary']};")
        status_lyt.addWidget(self.last_update_label)

        version_lbl = QLabel("📌 Version: 2.3 Pro | Made with ❤️")
        version_lbl.setStyleSheet(f"font-size: 12px; color: {COLORS['text_secondary']}; margin-top: 10px;")
        status_lyt.addWidget(version_lbl)

        scroll_lyt.addWidget(status_section)
        scroll_lyt.addStretch()
        scroll.setWidget(scroll_widget)
        lyt.addWidget(scroll)
        self.tabs.addWidget(page)

    def save_time_format(self):
        self.db.data["time_format"] = self.time_format_combo.currentData()
        self.db.save()
        self.apply_timings(self.db.data.get("timings", {}))
        QMessageBox.information(self, "Success", "Time format updated!")


    def fetch_new_data(self):
        city = self.db.data.get("last_city", "London")
        country = self.db.data.get("last_country", "UK")
        self.set_status_text("⏳ Syncing...")
        self.location_label.setText(f"📍 {city}, {country}")

        self.worker = ApiWorker(city, country)
        self.worker.finished.connect(self.on_api_success)
        self.worker.error.connect(self.on_api_error)
        self.worker.progress.connect(self.set_status_text)
        self.worker.start()

    def on_api_success(self, data):
        timings = {p: data["timings"][p] for p in PRAYERS}
        self.db.data["timings"] = timings
        self.db.data["last_update"] = datetime.now().strftime("%Y-%m-%d %H:%M")
        self.db.save()
        self.apply_timings(timings)
        self.refresh_stats()
        self.set_status_text("✓ Synced", COLORS["success"])
        self.last_update_label.setText(f"🔄 Last Updated: {self.db.data['last_update']}")
        self.show_tray_message("✓ Sync Complete", "Prayer times updated!")

    def on_api_error(self, error):
        self.set_status_text("✗ Offline", COLORS["danger"])
        QMessageBox.critical(self, "API Error", f"Failed to fetch prayer times:\n{error}\n\nUsing cached data.")

    def apply_timings(self, timings):
        for p, t in timings.items():
            if t != "--:--":
                try:
                    formatted = self.format_time(t)
                    if f"{p}_start" in self.prayer_widgets:
                        self.prayer_widgets[f"{p}_start"].setText(formatted)
                    self.prayer_widgets[p].setText(formatted)

                    prayer_time = datetime.strptime(t, "%H:%M")
                    idx = PRAYERS.index(p)
                    if idx < len(PRAYERS) - 1 and timings.get(PRAYERS[idx + 1], "--:--") != "--:--":
                        next_prayer_time = datetime.strptime(timings[PRAYERS[idx + 1]], "%H:%M")
                        end_time = next_prayer_time - timedelta(minutes=1)
                    else:
                        end_time = prayer_time + timedelta(hours=7)
                    end_formatted = end_time.strftime("%I:%M %p")
                    if p in self.prayer_end_widgets:
                        self.prayer_end_widgets[p].setText(end_formatted)

                except Exception as e:
                    print(f"Error formatting time: {e}")

    def update_live_clock(self):
        now = datetime.now()
        
        # Format time based on user preference
        time_format = self.db.data.get("time_format", "12h")
        if time_format == "12h":
            formatted_time = now.strftime("%I:%M:%S %p")
        else:
            formatted_time = now.strftime("%H:%M:%S")
        
        self.lbl_clock.setText(formatted_time)
        gregorian_text = f"📅 {now.strftime('%A, %B %d, %Y')}"
        hijri_date = IslamicCalendar.gregorian_to_hijri(now.date())
        hijri_month = IslamicCalendar.get_hijri_month_name(hijri_date[1])
        hijri_text = f"🌙 {hijri_date[2]} {hijri_month} {hijri_date[0]} AH"
        
        # Update all date labels across tabs
        self.lbl_gregorian.setText(gregorian_text)
        self.lbl_hijri.setText(hijri_text)
        if hasattr(self, 'lbl_gregorian_qaza'):
            self.lbl_gregorian_qaza.setText(gregorian_text)
        if hasattr(self, 'lbl_hijri_qaza'):
            self.lbl_hijri_qaza.setText(hijri_text)
        if hasattr(self, 'lbl_gregorian_tasbih'):
            self.lbl_gregorian_tasbih.setText(gregorian_text)
        if hasattr(self, 'lbl_hijri_tasbih'):
            self.lbl_hijri_tasbih.setText(hijri_text)
        if hasattr(self, 'lbl_gregorian_wudu'):
            self.lbl_gregorian_wudu.setText(gregorian_text)
        if hasattr(self, 'lbl_hijri_wudu'):
            self.lbl_hijri_wudu.setText(hijri_text)
        if hasattr(self, 'lbl_gregorian_hadiths'):
            self.lbl_gregorian_hadiths.setText(gregorian_text)
        if hasattr(self, 'lbl_hijri_hadiths'):
            self.lbl_hijri_hadiths.setText(hijri_text)
        
        self.lbl_time_now.setText(f"🕐 Current Time: {formatted_time}")

        schedule = self.get_prayer_schedule()
        status = self.get_current_or_next_prayer(schedule)

        if status["type"] == "current":
            remaining = status["end"] - now
            mins, secs = divmod(int(remaining.total_seconds()), 60)
            hours, mins = divmod(mins, 60)
            self.lbl_next_prayer.setText(f"Now: {status['prayer']} ends in {hours:02d}:{mins:02d}:{secs:02d}")
            self.next_prayer_display.setText(f"{status['prayer']}\nEnds in {hours:02d}:{mins:02d}")
            self.update_current_prayer_card(status["prayer"], status["type"], remaining)
        elif status["type"] == "next":
            until = status["start"] - now
            mins, secs = divmod(int(until.total_seconds()), 60)
            hours, mins = divmod(mins, 60)
            self.lbl_next_prayer.setText(f"Next: {status['prayer']} in {hours:02d}:{mins:02d}:{secs:02d}")
            self.next_prayer_display.setText(f"{status['prayer']}\nStarts in {hours:02d}:{mins:02d}")
            self.update_current_prayer_card(status["prayer"], status["type"], until)
        else:
            self.lbl_next_prayer.setText("✨ All prayers completed today")
            self.next_prayer_display.setText("Done\nToday")
            self.update_current_prayer_card(None, "none", None)

        if status["type"] == "next" and self.db.data.get("notifications", True):
            reminder_seconds = self.db.data.get("reminder_minutes", 10) * 60
            if status["until_seconds"] <= reminder_seconds and self.last_prayer_notified != status["prayer"]:
                self.show_tray_message(f"⏰ {status['prayer']} Reminder", f"{status['prayer']} starts in {int(status['until_seconds'] // 60)} minutes.")
                self.last_prayer_notified = status["prayer"]

    def set_status_text(self, text, color=None):
        self.status_label.setText(text)
        if color:
            self.status_label.setStyleSheet(f"font-size: 12px; color: {color}; font-weight: bold;")
        else:
            self.status_label.setStyleSheet(f"font-size: 12px; color: {COLORS['text_secondary']}; font-weight: bold;")

    def get_prayer_schedule(self):
        schedule = []
        today = datetime.today()
        for p in PRAYERS:
            t_str = self.db.data["timings"].get(p, "--:--")
            if t_str == "--:--":
                continue
            try:
                start = datetime.combine(today.date(), datetime.strptime(t_str, "%H:%M").time())
                schedule.append({"prayer": p, "start": start})
            except:
                continue

        for idx, item in enumerate(schedule):
            if idx < len(schedule) - 1:
                item["end"] = schedule[idx + 1]["start"] - timedelta(minutes=1)
            else:
                item["end"] = item["start"] + timedelta(hours=7)
        return schedule

    def get_current_or_next_prayer(self, schedule):
        now = datetime.now()
        for item in schedule:
            if item["start"] <= now <= item["end"]:
                return {"type": "current", "prayer": item["prayer"], "start": item["start"], "end": item["end"], "until_seconds": int((item["end"] - now).total_seconds())}

        for item in schedule:
            if item["start"] > now:
                return {"type": "next", "prayer": item["prayer"], "start": item["start"], "end": item["end"], "until_seconds": int((item["start"] - now).total_seconds())}

        if schedule:
            tomorrow = schedule[0]["start"] + timedelta(days=1)
            return {"type": "next", "prayer": schedule[0]["prayer"], "start": tomorrow, "end": tomorrow + timedelta(hours=7), "until_seconds": int((tomorrow - now).total_seconds())}
        return {"type": "none", "prayer": None, "start": None, "end": None, "until_seconds": 0}

    def update_current_prayer_card(self, prayer_name, state, duration):
        if prayer_name:
            info = {
                "Fajr": {"emoji": "🌅", "rakahs": "2 Rakahs", "desc": "Performed at dawn before sunrise.", "sunnah": "2 Sunnah Before"},
                "Dhuhr": {"emoji": "☀️", "rakahs": "4 Rakahs", "desc": "Performed after the sun passes its zenith.", "sunnah": "4 Before, 2 After"},
                "Asr": {"emoji": "🌤️", "rakahs": "4 Rakahs", "desc": "Performed in the late afternoon, before sunset.", "sunnah": "4 Sunnah Before (Optional)"},
                "Maghrib": {"emoji": "🌅", "rakahs": "3 Rakahs", "desc": "Performed immediately after sunset.", "sunnah": "2 Sunnah After"},
                "Isha": {"emoji": "🌙", "rakahs": "4 Rakahs", "desc": "Performed at night, from darkness until before dawn.", "sunnah": "2 After + Witr"}
            }[prayer_name]

            self.current_prayer_name.setText(f"{info['emoji']} {prayer_name.upper()}")
            prayer_time = self.db.data["timings"].get(prayer_name, "--:--")
            try:
                self.current_prayer_time.setText(datetime.strptime(prayer_time, "%H:%M").strftime("%I:%M %p"))
            except:
                self.current_prayer_time.setText(prayer_time)

            if state == "current":
                remaining = duration
                hours, remainder = divmod(int(remaining.total_seconds()), 3600)
                minutes, seconds = divmod(remainder, 60)
                self.current_prayer_details.setText(f"Current prayer is active. Ends in {hours:02d}:{minutes:02d}:{seconds:02d}.")
            else:
                until = duration
                hours, remainder = divmod(int(until.total_seconds()), 3600)
                minutes, seconds = divmod(remainder, 60)
                self.current_prayer_details.setText(f"Next prayer begins in {hours:02d}:{minutes:02d}:{seconds:02d}.")

            self.current_prayer_sunnah.setText(f"📖 Sunnah: {info['sunnah']} | {info['rakahs']}")
        else:
            self.current_prayer_name.setText("All prayer times complete")
            self.current_prayer_time.setText("--:--")
            self.current_prayer_details.setText("The prayer cycle for today is complete.")
            self.current_prayer_sunnah.setText("")

        for p, card in self.detail_cards.items():
            if prayer_name == p:
                card.setStyleSheet(f"background: #122437; border: 1px solid {COLORS['accent']};")
            else:
                card.setStyleSheet("background: " + COLORS["bg_secondary"] + "; border: 1px solid " + COLORS["border"] + ";")

    def refresh_stats(self):
        self.qaza_stat_label.setText(str(sum(self.db.data["qaza"].values())))
        self.tasbih_stat_label.setText(str(self.db.data["tasbih"]))
        self.location_label.setText(f"📍 {self.db.data.get('last_city', 'London')}, {self.db.data.get('last_country', 'UK')}")
        self.set_status_text("✓ Ready", COLORS["success"])

    def update_qaza(self, prayer, val):
        self.db.data["qaza"][prayer] = max(0, self.db.data["qaza"][prayer] + val)
        self.qaza_labels[prayer].setText(str(self.db.data["qaza"][prayer]))
        self.qaza_stat_label.setText(str(sum(self.db.data["qaza"].values())))
        self.db.save()

    def reset_qaza(self, prayer):
        reply = QMessageBox.question(
            self, "Reset Qaza",
            f"Reset {prayer} qaza count to 0?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            self.db.data["qaza"][prayer] = 0
            self.qaza_labels[prayer].setText("0")
            self.qaza_stat_label.setText(str(sum(self.db.data["qaza"].values())))
            self.db.save()

    def increment_tasbih(self):
        self.db.data["tasbih"] += 1
        self.btn_tasbih.setText(str(self.db.data["tasbih"]))
        self.tasbih_stat_label.setText(str(self.db.data["tasbih"]))
        self.db.save()

    def reset_tasbih(self):
        reply = QMessageBox.question(
            self, "Reset Tasbih",
            "Reset the counter to 0?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            self.db.data["tasbih"] = 0
            self.btn_tasbih.setText("0")
            self.tasbih_stat_label.setText("0")
            self.db.save()

    def save_settings(self):
        city = self.city_input.text().strip()
        country = self.country_input.text().strip()

        if not city or not country:
            QMessageBox.warning(self, "Input Error", "Please enter both city and country.")
            return

        self.db.data["last_city"] = city
        self.db.data["last_country"] = country
        self.db.save()
        self.fetch_new_data()

    def save_notification_settings(self):
        self.db.data["notifications"] = self.notif_checkbox.isChecked()
        self.db.data["reminder_minutes"] = self.reminder_spinbox.value()
        self.db.save()
        QMessageBox.information(self, "Success", "Notification settings saved!")

    def setup_tray(self):
        self.tray = QSystemTrayIcon(self)
        self.tray.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_ComputerIcon))
        menu = QMenu()
        menu.addAction("🕌 Show Hub", self.showNormal)
        menu.addAction("⏰ Prayer Times", lambda: self.set_active_nav(1))
        menu.addAction("📉 Qaza Tracker", lambda: self.set_active_nav(2))
        menu.addAction("📿 Tasbih", lambda: self.set_active_nav(3))
        menu.addAction("📚 Hadiths", lambda: self.set_active_nav(4))
        menu.addSeparator()
        menu.addAction("❌ Exit", QApplication.instance().quit)
        self.tray.setContextMenu(menu)
        self.tray.show()

    def show_tray_message(self, title, msg):
        self.tray.showMessage(title, msg, QSystemTrayIcon.MessageIcon.Information, 4000)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    hub = MuslimHub()
    hub.show()
    sys.exit(app.exec())