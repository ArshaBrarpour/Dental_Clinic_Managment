import sys
import sqlite3
import os
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QStackedWidget, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QFrame, QTableWidget, QTableWidgetItem,
    QHeaderView, QAbstractItemView, QDateEdit, QRadioButton, QButtonGroup,
    QCheckBox, QComboBox, QMessageBox, QFormLayout, QGroupBox, QMenuBar, QMenu, QAction,
    QScrollArea, QTextEdit, QDialog, QDialogButtonBox, QStatusBar, QFileDialog,
    QGridLayout, QCalendarWidget, QTimeEdit, QListWidget, QListWidgetItem, QSplitter,
    QTabWidget, QToolButton, QSizePolicy, QSpacerItem, QDoubleSpinBox,
    QSpinBox, QAbstractSpinBox
)
from PyQt5.QtCore import Qt, QDate, QTime, QRectF, QPointF, QTimer, QLocale
from PyQt5.QtGui import QFont, QColor, QIcon, QPixmap, QPainter, QPen, QPolygonF
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import jdatetime
from datetime import datetime, timedelta
import random
import re


# ============================================================
#  ثابت‌های فونت برای یکسان‌سازی
# ============================================================
FONT_FAMILY = "B Nazanin"
FONT_SIZE_SMALL = 11
FONT_SIZE_NORMAL = 13
FONT_SIZE_MEDIUM = 14
FONT_SIZE_LARGE = 16
FONT_SIZE_TITLE = 18
# ===========================================================
#  ماه‌های شمسی برای استفاده در ویجت تاریخ
# ===========================================================
JALALI_MONTHS = [
    "فروردین", "اردیبهشت", "خرداد", "تیر", "مرداد", "شهریور",
    "مهر", "آبان", "آذر", "دی", "بهمن", "اسفند"
]


def make_font(size=FONT_SIZE_NORMAL, bold=False):
    """ساخت فونت یکسان برای کل برنامه"""
    f = QFont(FONT_FAMILY, size)
    if bold:
        f.setBold(True)
    return f


# ============================================================
#  ویجت تاریخ شمسی - بازنویسی شده با QSpinBox/QComboBox
#     حالا دقیقاً تاریخ شمسی نمایش می‌دهد (نه میلادی)
# ============================================================
class JalaliDateEdit(QWidget):
    """ویجت تاریخ شمسی - با سال شمسی، ماه فارسی و روز"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFont(make_font(FONT_SIZE_NORMAL))

        # ===========================================================
        #  ظاهر شفاف تا استایل والد اعمال شود
        # ===========================================================
        self.setStyleSheet("background-color: transparent; border: none;")

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(5)

        # ===========================================================
        #  سال شمسی
        # ===========================================================
        self.year_spin = QSpinBox()
        self.year_spin.setRange(1390, 1420)
        self.year_spin.setButtonSymbols(QAbstractSpinBox.NoButtons)
        self.year_spin.setMinimumWidth(75)
        self.year_spin.setAlignment(Qt.AlignCenter)
        self.year_spin.setFont(make_font(FONT_SIZE_NORMAL))

        # ===========================================================
        #  ماه شمسی (فارسی)
        # ===========================================================
        self.month_combo = QComboBox()
        self.month_combo.addItems(JALALI_MONTHS)
        self.month_combo.setMinimumWidth(100)
        self.month_combo.setFont(make_font(FONT_SIZE_NORMAL))

        # ===========================================================
        #  روز
        # ===========================================================
        self.day_spin = QSpinBox()
        self.day_spin.setRange(1, 31)
        self.day_spin.setButtonSymbols(QAbstractSpinBox.NoButtons)
        self.day_spin.setMinimumWidth(60)
        self.day_spin.setAlignment(Qt.AlignCenter)
        self.day_spin.setFont(make_font(FONT_SIZE_NORMAL))

        layout.addWidget(self.year_spin)
        layout.addWidget(self.month_combo)
        layout.addWidget(self.day_spin)
        layout.addStretch()

        # ===========================================================
        #  تنظیم به امروز (شمسی)
        # ===========================================================
        try:
            today = jdatetime.date.today()
            self.setJalaliDate(today.year, today.month, today.day)
        except:
            self.setJalaliDate(1403, 1, 1)

        # ===========================================================
        #  اتصال سیگنال‌ها
        # ===========================================================
        self.month_combo.currentIndexChanged.connect(self._update_day_range)
        self.year_spin.valueChanged.connect(self._update_day_range)

    def _days_in_month(self, year, month):
        """محاسبه تعداد روزهای هر ماه شمسی"""
        if 1 <= month <= 6:
            return 31
        elif 7 <= month <= 11:
            return 30
        else:  # اسفند
            try:
                jdatetime.date(int(year), 12, 30)
                return 30
            except:
                return 29

    def _update_day_range(self):
        """به‌روزرسانی محدوده روز بر اساس ماه"""
        try:
            year = self.year_spin.value()
            month = self.month_combo.currentIndex() + 1
            max_day = self._days_in_month(year, month)
            current_day = self.day_spin.value()
            self.day_spin.setRange(1, max_day)
            if current_day > max_day:
                self.day_spin.setValue(max_day)
        except:
            pass

    def getJalaliDate(self):
        """بازگرداندن تاریخ به عنوان شیء jdatetime.date"""
        try:
            return jdatetime.date(
                self.year_spin.value(),
                self.month_combo.currentIndex() + 1,
                self.day_spin.value()
            )
        except:
            return jdatetime.date.today()

    def setJalaliDate(self, year, month, day):
        """تنظیم تاریخ با استفاده از مقادیر شمسی"""
        try:
            year = int(year)
            month = int(month)
            day = int(day)

            self.year_spin.blockSignals(True)
            self.month_combo.blockSignals(True)
            self.day_spin.blockSignals(True)

            self.year_spin.setValue(year)
            self.month_combo.setCurrentIndex(month - 1)

            max_day = self._days_in_month(year, month)
            self.day_spin.setRange(1, max_day)
            if day > max_day:
                day = max_day
            if day < 1:
                day = 1
            self.day_spin.setValue(day)

            self.year_spin.blockSignals(False)
            self.month_combo.blockSignals(False)
            self.day_spin.blockSignals(False)
        except:
            try:
                today = jdatetime.date.today()
                self.year_spin.setValue(today.year)
                self.month_combo.setCurrentIndex(today.month - 1)
                self.day_spin.setValue(today.day)
            except:
                pass

    def date(self):
        """بازگرداندن QDate (میلادی) برای سازگاری با کد موجود"""
        try:
            j = self.getJalaliDate()
            g = j.togregorian()
            return QDate(g.year, g.month, g.day)
        except:
            return QDate.currentDate()

    def setDate(self, qdate):
        """تنظیم از QDate (میلادی) - برای سازگاری با کد موجود"""
        try:
            j = jdatetime.date.fromgregorian(
                year=qdate.year(), month=qdate.month(), day=qdate.day()
            )
            self.setJalaliDate(j.year, j.month, j.day)
        except:
            pass


# ============================================================
# ویجت چارت دندان
# ============================================================
class AdvancedDentalChart(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(800, 500)
        self.treatments = {}
        self.colors = {
            "عصب کشی": QColor("#FF6B6B"),
            "پرکردن": QColor("#4ECDC4"),
            "روکش": QColor("#45B7D1"),
            "کشیدن": QColor("#96CEB4"),
            "ایمپلنت": QColor("#FECA57"),
            "جرم گیری": QColor("#FF9FF3"),
            "لمینت": QColor("#54A0FF"),
            "ارتودنسی": QColor("#5F27CD"),
            "بیلیچینگ": QColor("#00D2D3"),
            "عصب‌کشی مجدد": QColor("#FF9F43")
        }

    def setTreatments(self, treatments):
        self.treatments = treatments
        self.update()

    def paintEvent(self, event):
        try:
            painter = QPainter(self)
            painter.setRenderHint(QPainter.Antialiasing)
            painter.fillRect(self.rect(), QColor(250, 250, 250))
            width = self.width()
            height = self.height()
            upper_jaw = QRectF(width * 0.1, height * 0.2, width * 0.8, height * 0.3)
            painter.drawRoundedRect(upper_jaw, 10, 10)
            lower_jaw = QRectF(width * 0.1, height * 0.5, width * 0.8, height * 0.3)
            painter.drawRoundedRect(lower_jaw, 10, 10)
            tooth_width = width * 0.04
            tooth_height = height * 0.08
            for i in range(16):
                x = width * 0.9 - (i * tooth_width * 1.2)
                y = height * 0.25
                tooth_id = f"{16-i} بالا"
                color = QColor("#FFFFFF")
                if tooth_id in self.treatments:
                    color = self.colors.get(self.treatments[tooth_id], QColor("#FFFFFF"))
                painter.setBrush(color)
                painter.setPen(QPen(Qt.black, 1))
                path = QPolygonF()
                path.append(QPointF(x, y))
                path.append(QPointF(x + tooth_width, y))
                path.append(QPointF(x + tooth_width, y + tooth_height))
                path.append(QPointF(x, y + tooth_height))
                painter.drawPolygon(path)
                painter.drawText(int(x + tooth_width/2 - 5), int(y + tooth_height/2 + 5), str(16-i))
            for i in range(16):
                x = width * 0.9 - (i * tooth_width * 1.2)
                y = height * 0.65
                tooth_id = f"{16-i} پایین"
                color = QColor("#FFFFFF")
                if tooth_id in self.treatments:
                    color = self.colors.get(self.treatments[tooth_id], QColor("#FFFFFF"))
                painter.setBrush(color)
                painter.setPen(QPen(Qt.black, 1))
                path = QPolygonF()
                path.append(QPointF(x, y))
                path.append(QPointF(x + tooth_width, y))
                path.append(QPointF(x + tooth_width, y + tooth_height))
                path.append(QPointF(x, y + tooth_height))
                painter.drawPolygon(path)
                painter.drawText(int(x + tooth_width/2 - 5), int(y + tooth_height/2 + 5), str(16-i))
            legend_y = height * 0.85
            legend_x = width * 0.1
            for i, (treatment, color) in enumerate(list(self.colors.items())[:5]):
                painter.setBrush(color)
                painter.drawRect(int(legend_x + i * 120), int(legend_y), 15, 15)
                painter.drawText(int(legend_x + i * 120 + 20), int(legend_y + 12), treatment)
        except Exception as e:
            print(f"Error in paintEvent: {e}")


# ============================================================
# صفحه لاگین
# ============================================================
class LoginWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("ورود به سیستم مدیریت کلینیک")
        self.setStyleSheet("""
            background-color: #f0f7ff;
            font-size: 14px;
        """)
        self.setFont(make_font(FONT_SIZE_NORMAL))
        self.setMinimumSize(1950, 1000)

        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignCenter)

        title = QLabel("سیستم مدیریت کلینیک دندانپزشکی")
        title.setFont(make_font(30, True))
        title.setStyleSheet("color: #1e3c72; margin-bottom: 50px;")
        layout.addWidget(title, alignment=Qt.AlignCenter)

        login_frame = QFrame()
        login_frame.setStyleSheet("""
            background-color: white;
            border-radius: 20px;
            padding: 30px;
        """)
        login_frame.setFixedSize(750, 600)

        form_layout = QVBoxLayout(login_frame)
        form_layout.setSpacing(25)
        form_layout.setContentsMargins(70, 70, 70, 70)

        login_title = QLabel("ورود به سیستم")
        login_title.setFont(make_font(FONT_SIZE_LARGE + 2, True))
        login_title.setStyleSheet("color: #1e3c72; margin-bottom: 20px;")
        form_layout.addWidget(login_title, alignment=Qt.AlignCenter)

        self.username = QLineEdit()
        self.username.setPlaceholderText("نام کاربری")
        self.username.setMinimumHeight(60)
        self.username.setFont(make_font(FONT_SIZE_LARGE))
        self.username.setStyleSheet("""
            QLineEdit {
                padding: 14px 18px;
                border: 2px solid #d0d0d0;
                border-radius: 10px;
                background-color: #f8fbff;
            }
            QLineEdit:focus { border: 2px solid #1e3c72; }
        """)

        self.password = QLineEdit()
        self.password.setPlaceholderText("رمز عبور")
        self.password.setEchoMode(QLineEdit.Password)
        self.password.setMinimumHeight(60)
        self.password.setFont(make_font(FONT_SIZE_LARGE))
        self.password.setStyleSheet("""
            QLineEdit {
                padding: 14px 18px;
                border: 2px solid #d0d0d0;
                border-radius: 10px;
                background-color: #f8fbff;
            }
            QLineEdit:focus { border: 2px solid #1e3c72; }
        """)
        self.password.returnPressed.connect(self.authenticate)

        self.login_btn = QPushButton("ورود به سیستم")
        self.login_btn.setMinimumHeight(65)
        self.login_btn.setFont(make_font(FONT_SIZE_LARGE + 1, True))
        self.login_btn.setStyleSheet("""
            QPushButton {
                background-color: #1e3c72;
                color: white;
                padding: 14px;
                border-radius: 10px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #2a5298; }
        """)
        self.login_btn.setCursor(Qt.PointingHandCursor)
        self.login_btn.setDefault(True)

        form_layout.addWidget(self.username)
        form_layout.addWidget(self.password)
        form_layout.addSpacing(15)
        form_layout.addWidget(self.login_btn)

        layout.addWidget(login_frame, alignment=Qt.AlignCenter)
        self.setLayout(layout)

        self.login_btn.clicked.connect(self.authenticate)
        self.username.returnPressed.connect(self.password.setFocus)
        self.password.returnPressed.connect(self.authenticate)

    def authenticate(self):
        username = self.username.text().strip()
        password = self.password.text().strip()
        valid_users = {"admin": "admin", "user": "user123"}
        if username in valid_users and valid_users[username] == password:
            try:
                self.main_app = MainApplication(username=username)
                self.main_app.showMaximized()
                self.close()
            except Exception as e:
                QMessageBox.critical(self, "خطا", f"خطا در باز کردن برنامه اصلی: {str(e)}")
        else:
            QMessageBox.warning(self, "خطا", "نام کاربری یا رمز عبور اشتباه است")


# ============================================================
# برنامه اصلی
# ============================================================
class MainApplication(QMainWindow):
    def __init__(self, username="user"):
        super().__init__()
        self.username = username
        self.is_admin = (username.strip().lower() == "admin")

        self.setWindowTitle(f"سیستم مدیریت کلینیک دندانپزشکی - کاربر: {username} ({'ادمین' if self.is_admin else 'کاربر عادی'})")
        self.setGeometry(100, 50, 1200, 700)
        self.setLayoutDirection(Qt.RightToLeft)
        self.current_theme = "light"
        self.setFont(make_font(FONT_SIZE_NORMAL))

        self.create_database()
        self.create_menu()
        self.statusBar().showMessage(f"آماده - کاربر: {username}")

        self.stacked_widget = QStackedWidget()
        self.setCentralWidget(self.stacked_widget)

        self.home_page = HomePage(self)
        self.new_patient_page = NewPatientPage(self)
        self.patient_records_page = PatientRecordsPage(self)
        self.accounting_page = AccountingPage(self)
        self.edit_patient_page = EditPatientPage(self)
        self.medical_record_page = MedicalRecordPage(self)
        self.appointment_page = AppointmentPage(self)
        self.doctors_page = DoctorsPage(self)

        self.stacked_widget.addWidget(self.home_page)            # 0
        self.stacked_widget.addWidget(self.new_patient_page)     # 1
        self.stacked_widget.addWidget(self.patient_records_page) # 2
        self.stacked_widget.addWidget(self.accounting_page)      # 3
        self.stacked_widget.addWidget(self.edit_patient_page)    # 4
        self.stacked_widget.addWidget(self.medical_record_page)  # 5
        self.stacked_widget.addWidget(self.appointment_page)     # 6
        self.stacked_widget.addWidget(self.doctors_page)         # 7

        self.apply_theme(self.current_theme)

    def apply_theme(self, theme_name):
        self.current_theme = theme_name
        base_font_css = f"font-family: '{FONT_FAMILY}'; font-size: {FONT_SIZE_NORMAL}px;"

        if theme_name == "light":
            self.setStyleSheet(f"""
                QMainWindow {{ background-color: #f8fbff; }}
                QWidget {{ background-color: #f8fbff; color: #333333; {base_font_css} }}
                QFrame {{ background-color: white; }}
                QLineEdit, QTextEdit, QDateEdit, QComboBox, QTimeEdit, QDoubleSpinBox, QSpinBox {{
                    background-color: white; border: 1px solid #d0d0d0; border-radius: 8px;
                    padding: 8px; color: #333333; {base_font_css}
                }}
                QPushButton {{ background-color: #1e3c72; color: white; padding: 10px; border-radius: 8px; font-weight: bold; {base_font_css} }}
                QPushButton:hover {{ background-color: #2a5298; }}
                QTableWidget {{ background-color: white; alternate-background-color: #f8f9fc; gridline-color: #e3e6f0; {base_font_css} }}
                QHeaderView::section {{ background-color: #4e73df; color: white; padding: 8px; font-weight: bold; {base_font_css} }}
                QGroupBox {{ border: 1px solid #d0d0d0; border-radius: 8px; margin-top: 1ex; padding: 10px; font-weight: bold; {base_font_css} }}
                QGroupBox::title {{ subcontrol-origin: margin; subcontrol-position: top center; padding: 0 5px; }}
                QMenuBar {{ background-color: #1e3c72; color: white; padding: 8px; {base_font_css} }}
                QMenuBar::item:selected {{ background-color: #2a5298; }}
                QMenu {{ background-color: white; border: 1px solid #d0d0d0; {base_font_css} }}
                QMenu::item:selected {{ background-color: #e6f0ff; color: #1e3c72; }}
                QTabBar::tab {{ {base_font_css} }}
                QScrollArea {{ border: none; }}
            """)
        elif theme_name == "dark":
            self.setStyleSheet(f"""
                QMainWindow {{ background-color: #1e1e2e; }}
                QWidget {{ background-color: #1e1e2e; color: #e0e0e0; {base_font_css} }}
                QFrame {{ background-color: #2a2a3a; }}
                QLineEdit, QTextEdit, QDateEdit, QComboBox, QTimeEdit, QDoubleSpinBox, QSpinBox {{
                    background-color: #2a2a3a; border: 1px solid #444; border-radius: 8px;
                    padding: 8px; color: #e0e0e0; {base_font_css}
                }}
                QPushButton {{ background-color: #4a4a8a; color: white; padding: 10px; border-radius: 8px; font-weight: bold; {base_font_css} }}
                QPushButton:hover {{ background-color: #5a5aaa; }}
                QTableWidget {{ background-color: #2a2a3a; alternate-background-color: #252535; gridline-color: #444; {base_font_css} }}
                QHeaderView::section {{ background-color: #3a3a7a; color: white; padding: 8px; font-weight: bold; {base_font_css} }}
                QGroupBox {{ border: 1px solid #444; border-radius: 8px; margin-top: 1ex; padding: 10px; font-weight: bold; color: #e0e0e0; {base_font_css} }}
                QGroupBox::title {{ subcontrol-origin: margin; subcontrol-position: top center; padding: 0 5px; color: #e0e0e0; }}
                QMenuBar {{ background-color: #2a2a4a; color: #e0e0e0; padding: 8px; {base_font_css} }}
                QMenuBar::item:selected {{ background-color: #3a3a6a; }}
                QMenu {{ background-color: #2a2a3a; border: 1px solid #444; {base_font_css} }}
                QMenu::item:selected {{ background-color: #3a3a6a; color: #ffffff; }}
                QTabBar::tab {{ {base_font_css} }}
                QScrollArea {{ border: none; }}
            """)
        elif theme_name == "blue":
            self.setStyleSheet(f"""
                QMainWindow {{ background-color: #e6f7ff; }}
                QWidget {{ background-color: #e6f7ff; color: #003366; {base_font_css} }}
                QFrame {{ background-color: white; border: 1px solid #99ccff; }}
                QLineEdit, QTextEdit, QDateEdit, QComboBox, QTimeEdit, QDoubleSpinBox, QSpinBox {{
                    background-color: white; border: 1px solid #99ccff; border-radius: 8px;
                    padding: 8px; color: #003366; {base_font_css}
                }}
                QPushButton {{ background-color: #0066cc; color: white; padding: 10px; border-radius: 8px; font-weight: bold; {base_font_css} }}
                QPushButton:hover {{ background-color: #004d99; }}
                QTableWidget {{ background-color: white; alternate-background-color: #e6f2ff; gridline-color: #cce5ff; {base_font_css} }}
                QHeaderView::section {{ background-color: #0066cc; color: white; padding: 8px; font-weight: bold; {base_font_css} }}
                QGroupBox {{ border: 1px solid #99ccff; border-radius: 8px; margin-top: 1ex; padding: 10px; font-weight: bold; color: #003366; {base_font_css} }}
                QGroupBox::title {{ subcontrol-origin: margin; subcontrol-position: top center; padding: 0 5px; color: #003366; }}
                QMenuBar {{ background-color: #0066cc; color: white; padding: 8px; {base_font_css} }}
                QMenuBar::item:selected {{ background-color: #004d99; }}
                QMenu {{ background-color: white; border: 1px solid #99ccff; {base_font_css} }}
                QMenu::item:selected {{ background-color: #e6f2ff; color: #0066cc; }}
                QTabBar::tab {{ {base_font_css} }}
                QScrollArea {{ border: none; }}
            """)

# =====================================================================
# Create Table Database
# =====================================================================
    def create_database(self):
        try:
            base_dir = os.path.dirname(os.path.abspath(__file__))
            db_path = os.path.join(base_dir, 'dental_clinic.db')
            self.db_conn = sqlite3.connect(db_path)
            self.db_cursor = self.db_conn.cursor()

            self.db_cursor.execute('''
                CREATE TABLE IF NOT EXISTS patients (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    patient_id TEXT NOT NULL,
                    first_name TEXT NOT NULL,
                    last_name TEXT NOT NULL,
                    national_id TEXT NOT NULL,
                    gender TEXT NOT NULL,
                    registration_date TEXT NOT NULL,
                    job TEXT,
                    phone TEXT NOT NULL,
                    address TEXT,
                    treatments TEXT,
                    description TEXT,
                    image_path TEXT
                )
            ''')

            self.db_cursor.execute('''
                CREATE TABLE IF NOT EXISTS doctors (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    doctor_id TEXT NOT NULL,
                    first_name TEXT NOT NULL,
                    last_name TEXT NOT NULL,
                    specialty TEXT,
                    phone TEXT,
                    national_id TEXT,
                    address TEXT,
                    description TEXT
                )
            ''')

            self.db_cursor.execute('''
                CREATE TABLE IF NOT EXISTS accounting (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    patient_id TEXT NOT NULL,
                    full_name TEXT NOT NULL,
                    total_amount REAL NOT NULL,
                    paid_amount REAL NOT NULL,
                    remaining_amount REAL NOT NULL,
                    transaction_date TEXT NOT NULL,
                    description TEXT
                )
            ''')

            try:
                self.db_cursor.execute("ALTER TABLE accounting ADD COLUMN payment_type TEXT DEFAULT 'پرداخت یکجا'")
            except:
                pass
            try:
                self.db_cursor.execute("ALTER TABLE accounting ADD COLUMN payment_count INTEGER DEFAULT 0")
            except:
                pass

            self.db_cursor.execute('''
                CREATE TABLE IF NOT EXISTS payment_records (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    patient_id TEXT NOT NULL,
                    full_name TEXT NOT NULL,
                    payment_date TEXT NOT NULL,
                    amount REAL NOT NULL,
                    payment_stage INTEGER DEFAULT 1,
                    payment_type TEXT NOT NULL,
                    description TEXT
                )
            ''')

            self.db_cursor.execute('''
                CREATE TABLE IF NOT EXISTS medical_records (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    patient_id TEXT NOT NULL,
                    visit_date TEXT NOT NULL,
                    tooth_number TEXT NOT NULL,
                    treatment_title TEXT NOT NULL,
                    description TEXT
                )
            ''')

            self.db_cursor.execute('''
                CREATE TABLE IF NOT EXISTS appointments (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    patient_id TEXT NOT NULL,
                    patient_name TEXT NOT NULL,
                    appointment_date TEXT NOT NULL,
                    appointment_time TEXT NOT NULL,
                    description TEXT,
                    status TEXT DEFAULT 'scheduled'
                )
            ''')

            try:
                self.db_cursor.execute("ALTER TABLE appointments ADD COLUMN doctor_id TEXT")
            except:
                pass
            try:
                self.db_cursor.execute("ALTER TABLE appointments ADD COLUMN doctor_name TEXT")
            except:
                pass

            self.db_cursor.execute("SELECT COUNT(*) FROM doctors")
            if self.db_cursor.fetchone()[0] == 0:
                self.db_cursor.execute('''
                    INSERT INTO doctors (doctor_id, first_name, last_name, specialty, phone, national_id, address, description)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''', ("1", "علی", "رضایی", "دندانپزشک عمومی", "09121234567", "0011122233", "تهران", "پزشک پیش‌فرض اول"))
                self.db_cursor.execute('''
                    INSERT INTO doctors (doctor_id, first_name, last_name, specialty, phone, national_id, address, description)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''', ("2", "سارا", "محمدی", "متخصص ارتودنسی", "09127654321", "0044455566", "اصفهان", "پزشک پیش‌فرض دوم"))

            self.db_cursor.execute("SELECT COUNT(*) FROM patients")
            if self.db_cursor.fetchone()[0] == 0:
                today_str = datetime.now().strftime("%Y-%m-%d")
                self.db_cursor.execute('''
                    INSERT INTO patients (patient_id, first_name, last_name, national_id, gender, registration_date, job, phone, address, treatments, description, image_path)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', ("1", "علی", "احمدی", "0012345678", "مرد", today_str, "کارمند", "09121112233", "تهران", "", "بیمار پیش‌فرض اول", ""))
                self.db_cursor.execute('''
                    INSERT INTO patients (patient_id, first_name, last_name, national_id, gender, registration_date, job, phone, address, treatments, description, image_path)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', ("2", "مریم", "کریمی", "0087654321", "زن", today_str, "معلم", "09124445566", "اصفهان", "", "بیمار پیش‌فرض دوم", ""))

            self.db_conn.commit()
        except Exception as e:
            QMessageBox.critical(self, "خطا", f"خطا در ایجاد پایگاه داده: {str(e)}")


    # ============================================================
    # Create Menu
    # ============================================================
    def create_menu(self):
        try:
            menubar = self.menuBar()
            file_menu = menubar.addMenu("فایل")
            exit_action = QAction("خروج", self)
            exit_action.setShortcut("Ctrl+Q")
            exit_action.triggered.connect(self.close)
            file_menu.addAction(exit_action)

            patients_menu = menubar.addMenu("بیماران")
            new_patient_action = QAction("تشکیل پرونده", self)
            new_patient_action.triggered.connect(lambda: self.stacked_widget.setCurrentIndex(1))
            patient_records_action = QAction("پرونده بیماران", self)
            patient_records_action.triggered.connect(lambda: self.stacked_widget.setCurrentIndex(2))
            medical_record_action = QAction("پرونده پزشکی", self)
            medical_record_action.triggered.connect(lambda: self.stacked_widget.setCurrentIndex(5))
            patients_menu.addAction(new_patient_action)
            patients_menu.addAction(patient_records_action)
            patients_menu.addAction(medical_record_action)

            accounting_action = QAction("حسابداری", self)
            accounting_action.triggered.connect(lambda: self.stacked_widget.setCurrentIndex(3))
            menubar.addAction(accounting_action)

            appointment_action = QAction("نوبت‌دهی", self)
            appointment_action.triggered.connect(lambda: self.stacked_widget.setCurrentIndex(6))
            menubar.addAction(appointment_action)

            if self.is_admin:
                doctors_action = QAction("مدیریت پزشکان", self)
                doctors_action.triggered.connect(lambda: self.stacked_widget.setCurrentIndex(7))
                menubar.addAction(doctors_action)

            patient_count_action = QAction("تعداد بیماران", self)
            patient_count_action.triggered.connect(self.show_patient_count)
            menubar.addAction(patient_count_action)

            home_action = QAction("صفحه اصلی", self)
            home_action.triggered.connect(lambda: self.stacked_widget.setCurrentIndex(0))
            menubar.addAction(home_action)

            settings_menu = menubar.addMenu("تنظیمات")
            light_theme_action = QAction("تم روشن", self)
            light_theme_action.triggered.connect(lambda: self.apply_theme("light"))
            settings_menu.addAction(light_theme_action)
            dark_theme_action = QAction("تم تیره", self)
            dark_theme_action.triggered.connect(lambda: self.apply_theme("dark"))
            settings_menu.addAction(dark_theme_action)
            blue_theme_action = QAction("تم آبی", self)
            blue_theme_action.triggered.connect(lambda: self.apply_theme("blue"))
            settings_menu.addAction(blue_theme_action)
        except Exception as e:
            QMessageBox.critical(self, "خطا", f"خطا در ایجاد منو: {str(e)}")

    def show_patient_count(self):
        try:
            self.db_cursor.execute("SELECT COUNT(*) FROM patients")
            count = self.db_cursor.fetchone()[0]
            QMessageBox.information(self, "تعداد بیماران", f"تعداد کل بیماران ثبت شده: {count} نفر")
        except Exception as e:
            QMessageBox.critical(self, "خطا", f"خطا در دریافت تعداد بیماران: {str(e)}")


# ============================================================
# صفحه مدیریت پزشکان
# ============================================================
class DoctorsPage(QWidget):
    def __init__(self, main_app):
        super().__init__()
        self.main_app = main_app
        self.current_doctor_id = None
        self.setFont(make_font(FONT_SIZE_NORMAL))
        self.init_ui()

    def init_ui(self):
        try:
            if not self.main_app.is_admin:
                layout = QVBoxLayout()
                msg = QLabel("⛔ شما به این بخش دسترسی ندارید\nاین بخش فقط برای کاربر ادمین قابل دسترسی است")
                msg.setFont(make_font(FONT_SIZE_LARGE, True))
                msg.setStyleSheet("color: #e74a3b; padding: 80px;")
                msg.setAlignment(Qt.AlignCenter)
                layout.addWidget(msg)
                self.setLayout(layout)
                return

            main_layout = QVBoxLayout()
            main_layout.setContentsMargins(30, 20, 30, 20)

            title = QLabel("مدیریت پزشکان")
            title.setFont(make_font(FONT_SIZE_LARGE, True))
            title.setStyleSheet("color: #1e3c72; margin-bottom: 20px;")
            main_layout.addWidget(title, alignment=Qt.AlignCenter)

            splitter = QSplitter(Qt.Vertical)
            splitter.setStyleSheet("""
                QSplitter::handle {
                    background-color: #d0d0d0; height: 6px;
                    border-radius: 3px; margin: 4px 0;
                }
                QSplitter::handle:hover { background-color: #4e73df; }
            """)

            form_scroll = QScrollArea()
            form_scroll.setWidgetResizable(True)
            form_scroll.setStyleSheet("border: none; background-color: transparent;")
            form_scroll.setMinimumHeight(250)

            form_container = QWidget()
            form_container.setStyleSheet("background-color: transparent;")
            form_container_layout = QVBoxLayout(form_container)
            form_container_layout.setContentsMargins(0, 0, 0, 0)

            form_group = QGroupBox("افزودن / ویرایش پزشک")
            form_group.setFont(make_font(FONT_SIZE_NORMAL, True))
            form_frame = QFrame()
            form_frame.setStyleSheet("background-color: white; border-radius: 12px; padding: 20px;")

            form_layout = QFormLayout(form_frame)
            form_layout.setLabelAlignment(Qt.AlignRight)
            form_layout.setVerticalSpacing(15)

            self.doctor_id = QLineEdit()
            self.doctor_id.setReadOnly(True)
            self.doctor_id.setStyleSheet("padding: 8px; border-radius: 8px; border: 1px solid #d0d0d0; background-color: #f0f0f0;")
            self._generate_next_doctor_id()

            self.doc_first_name = QLineEdit()
            self.doc_first_name.setStyleSheet("padding: 8px; border-radius: 8px; border: 1px solid #d0d0d0;")
            self.doc_first_name.returnPressed.connect(lambda: self.doc_last_name.setFocus())

            self.doc_last_name = QLineEdit()
            self.doc_last_name.setStyleSheet("padding: 8px; border-radius: 8px; border: 1px solid #d0d0d0;")
            self.doc_last_name.returnPressed.connect(lambda: self.doc_specialty.setFocus())

            self.doc_specialty = QComboBox()
            self.doc_specialty.setEditable(True)
            self.doc_specialty.addItems([
                "دندانپزشک عمومی", "متخصص ارتودنسی", "متخصص ایمپلنت",
                "متخصص درمان ریشه", "متخصص ترمیمی", "متخصص دندانپزشکی کودکان",
                "متخصص جراحی فک و صورت", "متخصص پریودنتولوژی"
            ])
            self.doc_specialty.setStyleSheet("padding: 8px; border-radius: 8px; border: 1px solid #d0d0d0;")

            self.doc_phone = QLineEdit()
            self.doc_phone.setStyleSheet("padding: 8px; border-radius: 8px; border: 1px solid #d0d0d0;")

            self.doc_national_id = QLineEdit()
            self.doc_national_id.setStyleSheet("padding: 8px; border-radius: 8px; border: 1px solid #d0d0d0;")

            self.doc_address = QLineEdit()
            self.doc_address.setStyleSheet("padding: 8px; border-radius: 8px; border: 1px solid #d0d0d0;")

            self.doc_description = QTextEdit()
            self.doc_description.setPlaceholderText("توضیحات اضافی...")
            self.doc_description.setStyleSheet("padding: 8px; border-radius: 8px; border: 1px solid #d0d0d0; min-height: 80px;")

            form_layout.addRow("شماره پزشک:", self.doctor_id)
            form_layout.addRow("نام:", self.doc_first_name)
            form_layout.addRow("نام خانوادگی:", self.doc_last_name)
            form_layout.addRow("تخصص:", self.doc_specialty)
            form_layout.addRow("شماره تماس:", self.doc_phone)
            form_layout.addRow("کد ملی:", self.doc_national_id)
            form_layout.addRow("آدرس:", self.doc_address)
            form_layout.addRow("توضیحات:", self.doc_description)

            btn_layout = QHBoxLayout()
            self.save_doctor_btn = QPushButton("💾 ثبت پزشک")
            self.save_doctor_btn.setStyleSheet("""
                QPushButton { background-color: #1cc88a; color: white; padding: 10px 25px; border-radius: 8px; font-weight: bold; }
                QPushButton:hover { background-color: #17a673; }
            """)
            self.save_doctor_btn.setCursor(Qt.PointingHandCursor)
            self.save_doctor_btn.clicked.connect(self.save_doctor)

            self.cancel_edit_btn = QPushButton("🔄 لغو ویرایش / پاک کردن فرم")
            self.cancel_edit_btn.setStyleSheet("""
                QPushButton { background-color: #6c757d; color: white; padding: 10px 25px; border-radius: 8px; font-weight: bold; }
                QPushButton:hover { background-color: #5a6268; }
            """)
            self.cancel_edit_btn.setCursor(Qt.PointingHandCursor)
            self.cancel_edit_btn.clicked.connect(self.clear_form)

            btn_layout.addWidget(self.save_doctor_btn)
            btn_layout.addWidget(self.cancel_edit_btn)
            form_layout.addRow(btn_layout)

            form_frame.setLayout(form_layout)
            form_group_layout = QVBoxLayout(form_group)
            form_group_layout.addWidget(form_frame)
            form_container_layout.addWidget(form_group)
            form_container_layout.addStretch()

            form_scroll.setWidget(form_container)

            table_group = QGroupBox("لیست پزشکان")
            table_group.setFont(make_font(FONT_SIZE_NORMAL, True))
            table_layout = QVBoxLayout(table_group)
            table_layout.setContentsMargins(15, 25, 15, 15)
            table_layout.setSpacing(10)

            info_layout = QHBoxLayout()
            self.doctors_count_label = QLabel("تعداد پزشکان: 0")
            self.doctors_count_label.setFont(make_font(FONT_SIZE_NORMAL, True))
            self.doctors_count_label.setStyleSheet("color: #4e73df; padding: 5px;")
            info_layout.addWidget(self.doctors_count_label)
            info_layout.addStretch()

            self.refresh_doctors_btn = QPushButton("🔄 بازخوانی لیست")
            self.refresh_doctors_btn.setStyleSheet("""
                QPushButton { background-color: #36b9cc; color: white; padding: 6px 15px; border-radius: 5px; font-weight: bold; }
                QPushButton:hover { background-color: #2c9faf; }
            """)
            self.refresh_doctors_btn.setCursor(Qt.PointingHandCursor)
            self.refresh_doctors_btn.clicked.connect(self.load_doctors)
            info_layout.addWidget(self.refresh_doctors_btn)
            table_layout.addLayout(info_layout)

            self.doctors_table = QTableWidget()
            self.doctors_table.setMinimumHeight(450)
            self.doctors_table.setFont(make_font(FONT_SIZE_NORMAL))
            self.doctors_table.setStyleSheet("""
                QTableWidget {
                    background-color: white; border-radius: 10px; padding: 10px;
                    alternate-background-color: #f8f9fc;
                    selection-background-color: #e6f0ff; selection-color: #1e3c72;
                    gridline-color: #e3e6f0;
                }
                QHeaderView::section {
                    background-color: #4e73df; color: white; padding: 10px 8px;
                    font-weight: bold; border: none;
                }
                QScrollBar:vertical { background: #f0f0f0; width: 14px; border-radius: 7px; }
                QScrollBar::handle:vertical { background: #4e73df; border-radius: 7px; min-height: 30px; }
                QScrollBar::handle:vertical:hover { background: #2a5298; }
                QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
            """)
            self.doctors_table.setColumnCount(7)
            self.doctors_table.setHorizontalHeaderLabels([
                "شماره پزشک", "نام", "نام خانوادگی", "تخصص", "شماره تماس", "آدرس", "عملیات"
            ])
            self.doctors_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
            self.doctors_table.setSelectionBehavior(QAbstractItemView.SelectRows)
            self.doctors_table.setAlternatingRowColors(True)
            self.doctors_table.verticalHeader().setVisible(False)
            self.doctors_table.verticalHeader().setDefaultSectionSize(65)
            self.doctors_table.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
            self.doctors_table.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
            self.doctors_table.setVerticalScrollMode(QAbstractItemView.ScrollPerPixel)

            table_layout.addWidget(self.doctors_table)

            splitter.addWidget(form_scroll)
            splitter.addWidget(table_group)
            splitter.setSizes([350, 650])
            splitter.setCollapsible(0, False)
            splitter.setCollapsible(1, False)

            main_layout.addWidget(splitter)
            self.setLayout(main_layout)

            self.load_doctors()
        except Exception as e:
            QMessageBox.critical(self, "خطا", f"خطا در ایجاد صفحه پزشکان: {str(e)}")

    def _generate_next_doctor_id(self):
        try:
            self.main_app.db_cursor.execute("SELECT MAX(CAST(doctor_id AS INTEGER)) FROM doctors")
            last_id = self.main_app.db_cursor.fetchone()[0] or 0
            self.doctor_id.setText(str(int(last_id) + 1))
        except:
            self.doctor_id.setText("1")

    def load_doctors(self):
        try:
            self.main_app.db_cursor.execute('''
                SELECT doctor_id, first_name, last_name, specialty, phone, national_id, address, description
                FROM doctors ORDER BY CAST(doctor_id AS INTEGER)
            ''')
            doctors = self.main_app.db_cursor.fetchall()
            self.doctors_table.setRowCount(len(doctors))
            try:
                self.doctors_count_label.setText(f"تعداد پزشکان: {len(doctors)}")
            except:
                pass

            for row, doc in enumerate(doctors):
                for col, value in enumerate([doc[0], doc[1], doc[2], doc[3] or "", doc[4] or "", doc[6] or ""]):
                    item = QTableWidgetItem(str(value))
                    item.setTextAlignment(Qt.AlignCenter)
                    if col in (1, 2):
                        item.setFont(make_font(FONT_SIZE_NORMAL, True))
                        item.setForeground(QColor("#1e3c72"))
                    else:
                        item.setFont(make_font(FONT_SIZE_NORMAL))
                    self.doctors_table.setItem(row, col, item)

                edit_btn = QPushButton("✏️ ویرایش")
                edit_btn.setStyleSheet("""
                    QPushButton { background-color: #36b9cc; color: white; padding: 6px 12px; border-radius: 5px; font-weight: bold; }
                    QPushButton:hover { background-color: #2c9faf; }
                """)
                edit_btn.setCursor(Qt.PointingHandCursor)
                edit_btn.clicked.connect(lambda _, did=doc[0]: self.edit_doctor(did))

                delete_btn = QPushButton("🗑️ حذف")
                delete_btn.setStyleSheet("""
                    QPushButton { background-color: #e74a3b; color: white; padding: 6px 12px; border-radius: 5px; font-weight: bold; }
                    QPushButton:hover { background-color: #d52a1b; }
                """)
                delete_btn.setCursor(Qt.PointingHandCursor)
                delete_btn.clicked.connect(lambda _, did=doc[0]: self.delete_doctor(did))

                widget = QWidget()
                btn_layout = QHBoxLayout(widget)
                btn_layout.addWidget(edit_btn)
                btn_layout.addWidget(delete_btn)
                btn_layout.setContentsMargins(5, 5, 5, 5)
                self.doctors_table.setCellWidget(row, 6, widget)
        except Exception as e:
            QMessageBox.critical(self, "خطا", f"خطا در بارگذاری لیست پزشکان: {str(e)}")

    def save_doctor(self):
        try:
            first_name = self.doc_first_name.text().strip()
            last_name = self.doc_last_name.text().strip()
            specialty = self.doc_specialty.currentText().strip()
            phone = self.doc_phone.text().strip()
            national_id = self.doc_national_id.text().strip()
            address = self.doc_address.text().strip()
            description = self.doc_description.toPlainText().strip()

            if not all([first_name, last_name]):
                QMessageBox.warning(self, "خطا", "لطفاً نام و نام خانوادگی پزشک را وارد کنید")
                return

            if self.current_doctor_id is None:
                doctor_id = self.doctor_id.text()
                self.main_app.db_cursor.execute('''
                    INSERT INTO doctors (doctor_id, first_name, last_name, specialty, phone, national_id, address, description)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''', (doctor_id, first_name, last_name, specialty, phone, national_id, address, description))
                self.main_app.db_conn.commit()
                QMessageBox.information(self, "موفقیت", f"پزشک جدید با شماره {doctor_id} با موفقیت ثبت شد")
            else:
                self.main_app.db_cursor.execute('''
                    UPDATE doctors SET
                        first_name=?, last_name=?, specialty=?, phone=?, national_id=?, address=?, description=?
                    WHERE doctor_id=?
                ''', (first_name, last_name, specialty, phone, national_id, address, description, self.current_doctor_id))
                self.main_app.db_conn.commit()
                QMessageBox.information(self, "موفقیت", "اطلاعات پزشک با موفقیت به‌روزرسانی شد")

            try:
                if hasattr(self.main_app, 'appointment_page'):
                    self.main_app.appointment_page.load_doctors_to_combo()
            except:
                pass

            self.clear_form()
            self.load_doctors()
        except Exception as e:
            QMessageBox.critical(self, "خطا", f"خطا در ذخیره پزشک: {str(e)}")

    def edit_doctor(self, doctor_id):
        try:
            self.main_app.db_cursor.execute('''
                SELECT doctor_id, first_name, last_name, specialty, phone, national_id, address, description
                FROM doctors WHERE doctor_id = ?
            ''', (doctor_id,))
            doc = self.main_app.db_cursor.fetchone()
            if not doc:
                return

            self.current_doctor_id = doctor_id
            self.doctor_id.setText(doc[0])
            self.doc_first_name.setText(doc[1])
            self.doc_last_name.setText(doc[2])
            self.doc_specialty.setCurrentText(doc[3] if doc[3] else "دندانپزشک عمومی")
            self.doc_phone.setText(doc[4] if doc[4] else "")
            self.doc_national_id.setText(doc[5] if doc[5] else "")
            self.doc_address.setText(doc[6] if doc[6] else "")
            self.doc_description.setText(doc[7] if doc[7] else "")
            self.save_doctor_btn.setText("💾 به‌روزرسانی پزشک")
        except Exception as e:
            QMessageBox.critical(self, "خطا", f"خطا در بارگذاری اطلاعات پزشک: {str(e)}")

    def delete_doctor(self, doctor_id):
        try:
            reply = QMessageBox.question(
                self, "حذف پزشک",
                f"آیا از حذف پزشک با شماره {doctor_id} مطمئن هستید؟",
                QMessageBox.Yes | QMessageBox.No
            )
            if reply == QMessageBox.Yes:
                self.main_app.db_cursor.execute("DELETE FROM doctors WHERE doctor_id = ?", (doctor_id,))
                self.main_app.db_conn.commit()
                QMessageBox.information(self, "موفقیت", "پزشک با موفقیت حذف شد")
                self.load_doctors()
                try:
                    if hasattr(self.main_app, 'appointment_page'):
                        self.main_app.appointment_page.load_doctors_to_combo()
                except:
                    pass
        except Exception as e:
            QMessageBox.critical(self, "خطا", f"خطا در حذف پزشک: {str(e)}")

    def clear_form(self):
        try:
            self.current_doctor_id = None
            self._generate_next_doctor_id()
            self.doc_first_name.clear()
            self.doc_last_name.clear()
            self.doc_specialty.setCurrentIndex(0)
            self.doc_phone.clear()
            self.doc_national_id.clear()
            self.doc_address.clear()
            self.doc_description.clear()
            self.save_doctor_btn.setText("💾 ثبت پزشک")
        except Exception as e:
            QMessageBox.critical(self, "خطا", f"خطا در پاک کردن فرم: {str(e)}")


# ============================================================
# صفحه اصلی - با اسکرول
# ============================================================
class HomePage(QWidget):
    def __init__(self, main_app):
        super().__init__()
        self.main_app = main_app
        self.setFont(make_font(FONT_SIZE_NORMAL))
        self.init_ui()
        self.start_timers()

    def init_ui(self):
        try:
            outer_layout = QVBoxLayout()
            outer_layout.setContentsMargins(0, 0, 0, 0)

            scroll_area = QScrollArea()
            scroll_area.setWidgetResizable(True)
            scroll_area.setStyleSheet("border: none;")

            content_widget = QWidget()
            content_widget.setStyleSheet("background-color: transparent;")
            layout = QVBoxLayout(content_widget)
            layout.setContentsMargins(20, 20, 20, 20)

            header_layout = QHBoxLayout()
            title = QLabel("داشبورد مدیریت کلینیک دندانپزشکی")
            title.setFont(make_font(FONT_SIZE_TITLE, True))
            title.setStyleSheet("color: #1e3c72; margin-bottom: 20px;")
            header_layout.addWidget(title)
            header_layout.addStretch()

            self.datetime_weather_frame = QFrame()
            self.datetime_weather_frame.setStyleSheet("""
                background-color: white; border-radius: 10px;
                padding: 10px 15px; border: 1px solid #e3e6f0;
            """)
            dt_layout = QHBoxLayout(self.datetime_weather_frame)
            dt_layout.setSpacing(18)
            dt_layout.setContentsMargins(10, 5, 10, 5)

            self.date_label = QLabel()
            self.date_label.setFont(make_font(FONT_SIZE_SMALL + 1, True))
            self.date_label.setStyleSheet("color: #1e3c72;")
            dt_layout.addWidget(self.date_label)

            self.time_label = QLabel()
            self.time_label.setFont(make_font(FONT_SIZE_NORMAL, True))
            self.time_label.setStyleSheet("color: #4e73df;")
            dt_layout.addWidget(self.time_label)

            self.weather_label = QLabel()
            self.weather_label.setFont(make_font(FONT_SIZE_SMALL + 1))
            self.weather_label.setStyleSheet("color: #1cc88a;")
            dt_layout.addWidget(self.weather_label)

            header_layout.addWidget(self.datetime_weather_frame)
            layout.addLayout(header_layout)

            stats_layout = QHBoxLayout()
            self.patients_count = self.get_patients_count()
            stats_layout.addWidget(self.create_stat_card("بیماران", str(self.patients_count), "#4e73df", "👥"))
            self.monthly_income = self.get_monthly_income()
            stats_layout.addWidget(self.create_stat_card("درآمد ماه", f"{self.monthly_income:,} تومان", "#1cc88a", "💰"))
            self.today_appointments = self.get_today_appointments_count()
            stats_layout.addWidget(self.create_stat_card("نوبت‌های امروز", str(self.today_appointments), "#36b9cc", "📅"))
            self.treatments_count = self.get_treatments_count()
            stats_layout.addWidget(self.create_stat_card("درمان‌های انجام شده", str(self.treatments_count), "#f6c23e", "🦷"))
            layout.addLayout(stats_layout)

            patients_list_group = QGroupBox("بیماران اخیراً ثبت شده")
            patients_list_group.setFont(make_font(FONT_SIZE_NORMAL, True))
            patients_list_layout = QVBoxLayout(patients_list_group)

            self.patients_table = QTableWidget()
            self.patients_table.setStyleSheet("""
                QTableWidget { background-color: white; border-radius: 10px; padding: 10px; alternate-background-color: #f8f9fc; selection-background-color: #e6f0ff; selection-color: #1e3c72; gridline-color: #e3e6f0; }
                QHeaderView::section { background-color: #4e73df; color: white; padding: 8px; font-weight: bold; }
            """)
            self.patients_table.setColumnCount(5)
            self.patients_table.setHorizontalHeaderLabels([
                "شماره پرونده", "نام", "نام خانوادگی", "تاریخ ثبت", "تاریخ اولین ثبت"
            ])
            self.patients_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
            self.patients_table.setAlternatingRowColors(True)
            self.patients_table.verticalHeader().setVisible(False)
            self.patients_table.setMinimumHeight(300)

            self.load_recent_patients()
            patients_list_layout.addWidget(self.patients_table)
            layout.addWidget(patients_list_group)
            layout.addStretch()

            scroll_area.setWidget(content_widget)
            outer_layout.addWidget(scroll_area)
            self.setLayout(outer_layout)
        except Exception as e:
            QMessageBox.critical(self, "خطا", f"خطا در ایجاد صفحه اصلی: {str(e)}")

    def start_timers(self):
        try:
            self.clock_timer = QTimer()
            self.clock_timer.timeout.connect(self.update_clock)
            self.clock_timer.start(1000)
            self.dashboard_timer = QTimer()
            self.dashboard_timer.timeout.connect(self.refresh_dashboard)
            self.dashboard_timer.start(30000)
            self.update_clock()
            self.update_weather()
        except Exception as e:
            print(f"Timer error: {e}")

    def update_clock(self):
        try:
            now = datetime.now()
            jnow = jdatetime.datetime.fromgregorian(datetime=now)
            weekdays = ["شنبه", "یکشنبه", "دوشنبه", "سه‌شنبه", "چهارشنبه", "پنجشنبه", "جمعه"]
            weekday_name = weekdays[jnow.weekday()]
            month_name = JALALI_MONTHS[jnow.month - 1]
            self.date_label.setText(f"📅 {weekday_name}، {jnow.day} {month_name} {jnow.year}")
            am_pm = "ق.ظ" if now.hour < 12 else "ب.ظ"
            hour_12 = now.hour % 12
            if hour_12 == 0:
                hour_12 = 12
            self.time_label.setText(f"🕐 {hour_12:02d}:{now.minute:02d}:{now.second:02d} {am_pm}")
        except Exception as e:
            print(f"Clock error: {e}")

    def update_weather(self):
        try:
            conditions = ["☀️ آفتابی", "⛅ نیمه ابری", "☁️ ابری", "🌧️ بارانی", "🌤️ صاف"]
            condition = random.choice(conditions)
            temp = random.randint(15, 35)
            humidity = random.randint(30, 70)
            self.weather_label.setText(f"{condition} | دما: {temp}°C | رطوبت: {humidity}%")
        except Exception as e:
            print(f"Weather error: {e}")

    def refresh_dashboard(self):
        try:
            self.load_recent_patients()
        except:
            pass

    def get_patients_count(self):
        try:
            self.main_app.db_cursor.execute("SELECT COUNT(*) FROM patients")
            return self.main_app.db_cursor.fetchone()[0]
        except:
            return 0

    def get_monthly_income(self):
        try:
            now = jdatetime.date.today()
            first_day = jdatetime.date(now.year, now.month, 1).togregorian()
            first_day_str = first_day.strftime("%Y-%m-%d")
            self.main_app.db_cursor.execute('''
                SELECT COALESCE(SUM(amount), 0) FROM payment_records WHERE payment_date >= ?
            ''', (first_day_str,))
            return int(self.main_app.db_cursor.fetchone()[0] or 0)
        except:
            return 0

    def get_today_appointments_count(self):
        try:
            today_str = datetime.now().strftime("%Y-%m-%d")
            self.main_app.db_cursor.execute(
                "SELECT COUNT(*) FROM appointments WHERE appointment_date = ?", (today_str,)
            )
            return self.main_app.db_cursor.fetchone()[0]
        except:
            return 0

    def get_treatments_count(self):
        try:
            self.main_app.db_cursor.execute("SELECT COUNT(*) FROM medical_records")
            return self.main_app.db_cursor.fetchone()[0]
        except:
            return 0

    def create_stat_card(self, title, value, color, icon):
        card = QFrame()
        card.setStyleSheet(f"""
            background-color: white; border-radius: 10px;
            border-left: 5px solid {color}; padding: 15px;
        """)
        card.setMinimumHeight(120)
        card_layout = QHBoxLayout(card)
        content_layout = QVBoxLayout()

        title_label = QLabel(title)
        title_label.setFont(make_font(FONT_SIZE_NORMAL))
        title_label.setStyleSheet("color: #5a5c69;")

        value_label = QLabel(value)
        value_label.setFont(make_font(FONT_SIZE_LARGE, True))
        value_label.setStyleSheet("color: #1e3c72;")

        content_layout.addWidget(title_label)
        content_layout.addWidget(value_label)
        card_layout.addLayout(content_layout)

        icon_label = QLabel(icon)
        icon_label.setFont(QFont("Arial", 24))
        icon_label.setStyleSheet("color: #5a5c69;")
        card_layout.addWidget(icon_label)
        return card

    def load_recent_patients(self):
        try:
            self.main_app.db_cursor.execute('''
                SELECT patient_id, first_name, last_name, registration_date
                FROM patients ORDER BY id DESC LIMIT 10
            ''')
            patients = self.main_app.db_cursor.fetchall()

            self.main_app.db_cursor.execute('''
                SELECT registration_date FROM patients ORDER BY id ASC LIMIT 1
            ''')
            first_reg_row = self.main_app.db_cursor.fetchone()
            first_reg_str = "—"
            if first_reg_row:
                try:
                    year, month, day = map(int, first_reg_row[0].split('-'))
                    jd = jdatetime.date.fromgregorian(year=year, month=month, day=day)
                    first_reg_str = f"{jd.year}/{jd.month:02d}/{jd.day:02d}"
                except:
                    first_reg_str = "—"

            self.patients_table.setRowCount(len(patients))
            for row, patient in enumerate(patients):
                try:
                    year, month, day = map(int, patient[3].split('-'))
                    jalali_date = jdatetime.date.fromgregorian(year=year, month=month, day=day)
                    jalali_date_str = f"{jalali_date.year}/{jalali_date.month:02d}/{jalali_date.day:02d}"
                except:
                    jalali_date_str = "تاریخ نامعتبر"

                for col, value in enumerate(patient[:3]):
                    item = QTableWidgetItem(str(value))
                    item.setTextAlignment(Qt.AlignCenter)
                    self.patients_table.setItem(row, col, item)

                date_item = QTableWidgetItem(jalali_date_str)
                date_item.setTextAlignment(Qt.AlignCenter)
                self.patients_table.setItem(row, 3, date_item)

                first_item = QTableWidgetItem(first_reg_str)
                first_item.setTextAlignment(Qt.AlignCenter)
                first_item.setForeground(QColor("#4e73df"))
                first_item.setFont(make_font(FONT_SIZE_SMALL + 1, True))
                self.patients_table.setItem(row, 4, first_item)
        except Exception as e:
            QMessageBox.critical(self, "خطا", f"خطا در بارگذاری بیماران: {str(e)}")


# ============================================================
# ✅ صفحه تشکیل پرونده بیمار جدید - بدون بخش درمان‌ها
# ============================================================
class NewPatientPage(QWidget):
    def __init__(self, main_app):
        super().__init__()
        self.main_app = main_app
        self.setFont(make_font(FONT_SIZE_NORMAL))
        self.init_ui()
        self.image_path = ""

    def init_ui(self):
        try:
            main_layout = QVBoxLayout()
            main_layout.setContentsMargins(30, 20, 30, 20)
            title = QLabel("تشکیل پرونده بیمار جدید")
            title.setFont(make_font(FONT_SIZE_LARGE, True))
            title.setStyleSheet("color: #1e3c72; margin-bottom: 20px;")
            main_layout.addWidget(title, alignment=Qt.AlignCenter)

            scroll_area = QScrollArea()
            scroll_area.setWidgetResizable(True)
            scroll_area.setStyleSheet("border: none;")

            form_container = QWidget()
            form_container.setStyleSheet("background-color: transparent;")
            form_layout = QVBoxLayout(form_container)

            form_frame = QFrame()
            form_frame.setStyleSheet("background-color: white; border-radius: 15px; padding: 25px;")

            layout = QFormLayout()
            layout.setLabelAlignment(Qt.AlignRight)
            layout.setVerticalSpacing(15)

            self.main_app.db_cursor.execute("SELECT MAX(CAST(patient_id AS INTEGER)) FROM patients")
            last_id = self.main_app.db_cursor.fetchone()[0] or 0

            self.patient_id = QLineEdit(str(int(last_id) + 1))
            self.patient_id.setStyleSheet("padding: 8px; border-radius: 8px; border: 1px solid #d0d0d0;")

            self.first_name = QLineEdit()
            self.first_name.setStyleSheet("padding: 8px; border-radius: 8px; border: 1px solid #d0d0d0;")
            self.first_name.returnPressed.connect(lambda: self.last_name.setFocus())

            self.last_name = QLineEdit()
            self.last_name.setStyleSheet("padding: 8px; border-radius: 8px; border: 1px solid #d0d0d0;")
            self.last_name.returnPressed.connect(lambda: self.national_id.setFocus())

            self.national_id = QLineEdit()
            self.national_id.setStyleSheet("padding: 8px; border-radius: 8px; border: 1px solid #d0d0d0;")

            gender_group = QGroupBox()
            gender_layout = QHBoxLayout(gender_group)
            self.gender_male = QRadioButton("مرد")
            self.gender_male.setFont(make_font(FONT_SIZE_NORMAL))
            self.gender_female = QRadioButton("زن")
            self.gender_female.setFont(make_font(FONT_SIZE_NORMAL))
            self.gender_group = QButtonGroup()
            self.gender_group.addButton(self.gender_male)
            self.gender_group.addButton(self.gender_female)
            gender_layout.addWidget(self.gender_male)
            gender_layout.addWidget(self.gender_female)

            self.reg_date = JalaliDateEdit()

            self.job = QLineEdit()
            self.job.setStyleSheet("padding: 8px; border-radius: 8px; border: 1px solid #d0d0d0;")

            self.phone = QLineEdit()
            self.phone.setStyleSheet("padding: 8px; border-radius: 8px; border: 1px solid #d0d0d0;")

            self.address = QLineEdit()
            self.address.setStyleSheet("padding: 8px; border-radius: 8px; border: 1px solid #d0d0d0;")

            image_group = QGroupBox("عکس دندان‌ها")
            image_group.setFont(make_font(FONT_SIZE_NORMAL))
            image_layout = QVBoxLayout(image_group)

            self.image_label = QLabel()
            self.image_label.setFixedSize(200, 200)
            self.image_label.setStyleSheet("border: 1px dashed #d0d0d0; border-radius: 8px; background-color: #f8f9fc;")
            self.image_label.setAlignment(Qt.AlignCenter)
            self.image_label.setText("هیچ عکسی انتخاب نشده")

            self.upload_btn = QPushButton("📷 انتخاب عکس")
            self.upload_btn.setStyleSheet("""
                QPushButton { background-color: #4e73df; color: white; padding: 8px; border-radius: 5px; }
                QPushButton:hover { background-color: #2a5298; }
            """)
            self.upload_btn.setCursor(Qt.PointingHandCursor)
            self.upload_btn.clicked.connect(self.upload_image)
            image_layout.addWidget(self.image_label, alignment=Qt.AlignCenter)
            image_layout.addWidget(self.upload_btn, alignment=Qt.AlignCenter)

            self.description = QTextEdit()
            self.description.setPlaceholderText("توضیحات اضافی...")
            self.description.setStyleSheet("padding: 8px; border-radius: 8px; border: 1px solid #d0d0d0; min-height: 100px;")

            layout.addRow("شماره پرونده:", self.patient_id)
            layout.addRow("نام:", self.first_name)
            layout.addRow("نام خانوادگی:", self.last_name)
            layout.addRow("کد ملی:", self.national_id)
            layout.addRow("جنسیت:", gender_group)
            layout.addRow("تاریخ تشکیل پرونده:", self.reg_date)
            layout.addRow("شغل:", self.job)
            layout.addRow("شماره همراه:", self.phone)
            layout.addRow("آدرس:", self.address)
            layout.addRow(image_group)
            layout.addRow("توضیحات:", self.description)

            buttons_layout = QHBoxLayout()
            self.submit_btn = QPushButton("💾 ثبت پرونده")
            self.submit_btn.setStyleSheet("""
                QPushButton { background-color: #1e3c72; color: white; padding: 10px 25px; border-radius: 8px; font-weight: bold; }
                QPushButton:hover { background-color: #2a5298; }
            """)
            self.submit_btn.setCursor(Qt.PointingHandCursor)
            self.submit_btn.clicked.connect(self.save_patient)

            self.back_btn = QPushButton("🔙 بازگشت")
            self.back_btn.setStyleSheet("""
                QPushButton { background-color: #6c757d; color: white; padding: 10px 25px; border-radius: 8px; font-weight: bold; }
                QPushButton:hover { background-color: #5a6268; }
            """)
            self.back_btn.setCursor(Qt.PointingHandCursor)
            self.back_btn.clicked.connect(lambda: self.main_app.stacked_widget.setCurrentIndex(0))

            buttons_layout.addWidget(self.back_btn)
            buttons_layout.addWidget(self.submit_btn)
            layout.addRow(buttons_layout)

            form_frame.setLayout(layout)
            form_layout.addWidget(form_frame)
            form_layout.addStretch()
            scroll_area.setWidget(form_container)
            main_layout.addWidget(scroll_area)
            self.setLayout(main_layout)
        except Exception as e:
            QMessageBox.critical(self, "خطا", f"خطا در ایجاد فرم بیمار: {str(e)}")

    def upload_image(self):
        try:
            file_path, _ = QFileDialog.getOpenFileName(
                self, "انتخاب عکس دندان", "",
                "Image Files (*.png *.jpg *.jpeg *.bmp)"
            )
            if file_path:
                self.image_path = file_path
                pixmap = QPixmap(file_path)
                self.image_label.setPixmap(pixmap.scaled(200, 200, Qt.KeepAspectRatio, Qt.SmoothTransformation))
                self.image_label.setText("")
        except Exception as e:
            QMessageBox.critical(self, "خطا", f"خطا در بارگذاری عکس: {str(e)}")

    def save_patient(self):
        try:
            patient_id = self.patient_id.text()
            first_name = self.first_name.text()
            last_name = self.last_name.text()
            national_id = self.national_id.text()
            gender = "مرد" if self.gender_male.isChecked() else "زن"

            jalali_date = self.reg_date.getJalaliDate()
            gregorian_date = jalali_date.togregorian()
            reg_date = gregorian_date.strftime("%Y-%m-%d")

            job = self.job.text()
            phone = self.phone.text()
            address = self.address.text()
            description = self.description.toPlainText()

            # ✅ درمان‌ها در پرونده پزشکی ثبت می‌شوند - اینجا خالی می‌ماند
            treatments_str = ""

            if not all([patient_id, first_name, last_name, national_id, phone]):
                QMessageBox.warning(self, "خطا", "لطفاً فیلدهای الزامی را پر کنید")
                return

            self.main_app.db_cursor.execute('''
                INSERT INTO patients (
                    patient_id, first_name, last_name, national_id, gender,
                    registration_date, job, phone, address, treatments, description, image_path
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                patient_id, first_name, last_name, national_id, gender,
                reg_date, job, phone, address, treatments_str, description, self.image_path
            ))
            self.main_app.db_conn.commit()
            QMessageBox.information(self, "موفقیت", "پرونده بیمار با موفقیت ثبت شد")
            self.clear_form()
            self.main_app.home_page.load_recent_patients()
            self.main_app.stacked_widget.setCurrentIndex(0)
        except Exception as e:
            QMessageBox.critical(self, "خطا", f"خطا در ثبت پرونده: {str(e)}")

    def clear_form(self):
        try:
            try:
                new_id = int(self.patient_id.text()) + 1
                self.patient_id.setText(str(new_id))
            except:
                self.patient_id.setText("1")

            self.first_name.clear()
            self.last_name.clear()
            self.national_id.clear()
            self.gender_group.setExclusive(False)
            self.gender_male.setChecked(False)
            self.gender_female.setChecked(False)
            self.gender_group.setExclusive(True)

            today = jdatetime.date.today()
            self.reg_date.setJalaliDate(today.year, today.month, today.day)

            self.job.clear()
            self.phone.clear()
            self.address.clear()
            self.description.clear()
            self.image_path = ""
            self.image_label.clear()
            self.image_label.setText("هیچ عکسی انتخاب نشده")
        except Exception as e:
            QMessageBox.critical(self, "خطا", f"خطا در پاک کردن فرم: {str(e)}")


# ============================================================
# صفحه مدیریت پرونده بیماران - با اسکرول
# ============================================================
class PatientRecordsPage(QWidget):
    def __init__(self, main_app):
        super().__init__()
        self.main_app = main_app
        self.setFont(make_font(FONT_SIZE_NORMAL))
        self.init_ui()

    def init_ui(self):
        try:
            outer_layout = QVBoxLayout()
            outer_layout.setContentsMargins(0, 0, 0, 0)

            scroll_area = QScrollArea()
            scroll_area.setWidgetResizable(True)
            scroll_area.setStyleSheet("border: none;")

            content_widget = QWidget()
            content_widget.setStyleSheet("background-color: transparent;")
            layout = QVBoxLayout(content_widget)
            layout.setContentsMargins(20, 20, 20, 20)

            title = QLabel("مدیریت پرونده بیماران")
            title.setFont(make_font(FONT_SIZE_LARGE, True))
            title.setStyleSheet("color: #1e3c72; margin-bottom: 20px;")
            layout.addWidget(title, alignment=Qt.AlignCenter)

            search_group = QGroupBox("جستجوی پیشرفته")
            search_group.setFont(make_font(FONT_SIZE_NORMAL))
            search_layout = QGridLayout(search_group)

            self.search_field = QLineEdit()
            self.search_field.setPlaceholderText("جستجو بر اساس نام یا شماره پرونده...")
            self.search_field.setStyleSheet("padding: 8px; border-radius: 8px; border: 1px solid #d0d0d0;")
            self.search_field.returnPressed.connect(self.search_patients)

            self.gender_filter = QComboBox()
            self.gender_filter.addItem("همه جنسیت‌ها", "")
            self.gender_filter.addItem("مرد", "مرد")
            self.gender_filter.addItem("زن", "زن")
            self.gender_filter.setStyleSheet("padding: 8px; border-radius: 8px; border: 1px solid #d0d0d0;")

            self.search_btn = QPushButton("🔍 جستجو")
            self.search_btn.setStyleSheet("""
                QPushButton { background-color: #1e3c72; color: white; padding: 10px 20px; border-radius: 8px; font-weight: bold; }
                QPushButton:hover { background-color: #2a5298; }
            """)
            self.search_btn.setCursor(Qt.PointingHandCursor)
            self.search_btn.clicked.connect(self.search_patients)

            search_layout.addWidget(QLabel("جستجو:"), 0, 0)
            search_layout.addWidget(self.search_field, 0, 1)
            search_layout.addWidget(QLabel("جنسیت:"), 0, 2)
            search_layout.addWidget(self.gender_filter, 0, 3)
            search_layout.addWidget(self.search_btn, 0, 4)

            layout.addWidget(search_group)

            self.patients_table = QTableWidget()
            self.patients_table.setStyleSheet("""
                QTableWidget { background-color: white; border-radius: 10px; padding: 10px; alternate-background-color: #f8f9fc; selection-background-color: #e6f0ff; selection-color: #1e3c72; gridline-color: #e3e6f0; }
                QHeaderView::section { background-color: #4e73df; color: white; padding: 8px; font-weight: bold; }
            """)
            self.patients_table.setColumnCount(7)
            self.patients_table.setHorizontalHeaderLabels([
                "شماره پرونده", "نام", "نام خانوادگی", "کد ملی", "جنسیت", "تاریخ ثبت", "عملیات"
            ])
            self.patients_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
            self.patients_table.setSelectionBehavior(QAbstractItemView.SelectRows)
            self.patients_table.setAlternatingRowColors(True)
            self.patients_table.verticalHeader().setVisible(False)
            self.patients_table.verticalHeader().setDefaultSectionSize(55)
            self.patients_table.setMinimumHeight(450)

            self.load_patients()
            layout.addWidget(self.patients_table)
            layout.addStretch()

            scroll_area.setWidget(content_widget)
            outer_layout.addWidget(scroll_area)
            self.setLayout(outer_layout)
        except Exception as e:
            QMessageBox.critical(self, "خطا", f"خطا در ایجاد صفحه مدیریت بیماران: {str(e)}")

    def load_patients(self, filters=None):
        try:
            query = '''
                SELECT patient_id, first_name, last_name, national_id, gender, registration_date
                FROM patients WHERE 1=1
            '''
            params = []

            if filters:
                if filters.get('search'):
                    query += " AND (patient_id LIKE ? OR first_name LIKE ? OR last_name LIKE ?)"
                    params.extend([f'%{filters["search"]}%', f'%{filters["search"]}%', f'%{filters["search"]}%'])
                if filters.get('gender'):
                    query += " AND gender = ?"
                    params.append(filters['gender'])

            self.main_app.db_cursor.execute(query, params)
            patients = self.main_app.db_cursor.fetchall()
            self.patients_table.setRowCount(len(patients))

            for row, patient in enumerate(patients):
                try:
                    year, month, day = map(int, patient[5].split('-'))
                    jalali_date = jdatetime.date.fromgregorian(year=year, month=month, day=day)
                    jalali_date_str = f"{jalali_date.year}/{jalali_date.month:02d}/{jalali_date.day:02d}"
                except:
                    jalali_date_str = "تاریخ نامعتبر"

                for col, value in enumerate(patient[:5]):
                    item = QTableWidgetItem(str(value))
                    item.setTextAlignment(Qt.AlignCenter)
                    self.patients_table.setItem(row, col, item)

                date_item = QTableWidgetItem(jalali_date_str)
                date_item.setTextAlignment(Qt.AlignCenter)
                self.patients_table.setItem(row, 5, date_item)

                edit_btn = QPushButton("✏️ ویرایش")
                edit_btn.setStyleSheet("""
                    QPushButton { background-color: #36b9cc; color: white; padding: 5px 10px; border-radius: 5px; }
                    QPushButton:hover { background-color: #2c9faf; }
                """)
                edit_btn.setCursor(Qt.PointingHandCursor)
                edit_btn.clicked.connect(lambda _, r=row: self.edit_patient(r))

                medical_btn = QPushButton("📋 پرونده پزشکی")
                medical_btn.setStyleSheet("""
                    QPushButton { background-color: #f6c23e; color: #333; padding: 5px 10px; border-radius: 5px; }
                    QPushButton:hover { background-color: #e4b12e; }
                """)
                medical_btn.setCursor(Qt.PointingHandCursor)
                medical_btn.clicked.connect(lambda _, r=row: self.open_medical_record(r))

                delete_btn = QPushButton("🗑️ حذف")
                delete_btn.setStyleSheet("""
                    QPushButton { background-color: #e74a3b; color: white; padding: 5px 10px; border-radius: 5px; }
                    QPushButton:hover { background-color: #d52a1b; }
                """)
                delete_btn.setCursor(Qt.PointingHandCursor)
                delete_btn.clicked.connect(lambda _, r=row: self.delete_patient(r))

                widget = QWidget()
                btn_layout = QHBoxLayout(widget)
                btn_layout.addWidget(edit_btn)
                btn_layout.addWidget(medical_btn)
                btn_layout.addWidget(delete_btn)
                btn_layout.setContentsMargins(0, 0, 0, 0)
                self.patients_table.setCellWidget(row, 6, widget)
        except Exception as e:
            QMessageBox.critical(self, "خطا", f"خطا در بارگذاری داده‌ها: {str(e)}")

    def search_patients(self):
        try:
            filters = {}
            if self.search_field.text():
                filters['search'] = self.search_field.text()
            if self.gender_filter.currentData():
                filters['gender'] = self.gender_filter.currentData()
            self.load_patients(filters)
        except Exception as e:
            QMessageBox.critical(self, "خطا", f"خطا در جستجوی بیماران: {str(e)}")

    def edit_patient(self, row):
        try:
            patient_id = self.patients_table.item(row, 0).text()
            self.main_app.edit_patient_page.load_patient_data(patient_id)
            self.main_app.stacked_widget.setCurrentIndex(4)
        except Exception as e:
            QMessageBox.critical(self, "خطا", f"خطا در باز کردن صفحه ویرایش: {str(e)}")

    def open_medical_record(self, row):
        try:
            patient_id = self.patients_table.item(row, 0).text()
            patient_name = f"{self.patients_table.item(row, 1).text()} {self.patients_table.item(row, 2).text()}"
            self.main_app.medical_record_page.load_patient_data(patient_id, patient_name)
            self.main_app.stacked_widget.setCurrentIndex(5)
        except Exception as e:
            QMessageBox.critical(self, "خطا", f"خطا در باز کردن پرونده پزشکی: {str(e)}")

    def delete_patient(self, row):
        try:
            patient_id = self.patients_table.item(row, 0).text()
            reply = QMessageBox.question(
                self, "حذف بیمار",
                f"آیا از حذف بیمار با شماره پرونده {patient_id} مطمئن هستید؟",
                QMessageBox.Yes | QMessageBox.No
            )
            if reply == QMessageBox.Yes:
                self.main_app.db_cursor.execute("DELETE FROM patients WHERE patient_id = ?", (patient_id,))
                self.main_app.db_conn.commit()
                self.load_patients()
                QMessageBox.information(self, "موفقیت", "بیمار با موفقیت حذف شد")
        except Exception as e:
            QMessageBox.critical(self, "خطا", f"خطا در حذف بیمار: {str(e)}")


# ============================================================
# صفحه ویرایش پرونده بیمار - با اسکرول
# ============================================================
class EditPatientPage(QWidget):
    def __init__(self, main_app):
        super().__init__()
        self.main_app = main_app
        self.current_patient_id = None
        self.image_path = ""
        self.setFont(make_font(FONT_SIZE_NORMAL))
        self.init_ui()

    def init_ui(self):
        try:
            main_layout = QVBoxLayout()
            main_layout.setContentsMargins(30, 20, 30, 20)
            self.title = QLabel("ویرایش پرونده بیمار")
            self.title.setFont(make_font(FONT_SIZE_LARGE, True))
            self.title.setStyleSheet("color: #1e3c72; margin-bottom: 20px;")
            main_layout.addWidget(self.title, alignment=Qt.AlignCenter)

            scroll_area = QScrollArea()
            scroll_area.setWidgetResizable(True)
            scroll_area.setStyleSheet("border: none;")

            form_container = QWidget()
            form_container.setStyleSheet("background-color: transparent;")
            form_layout = QVBoxLayout(form_container)

            form_frame = QFrame()
            form_frame.setStyleSheet("background-color: white; border-radius: 15px; padding: 25px;")

            layout = QFormLayout()
            layout.setLabelAlignment(Qt.AlignRight)
            layout.setVerticalSpacing(15)

            self.patient_id = QLineEdit()
            self.patient_id.setReadOnly(True)
            self.patient_id.setStyleSheet("padding: 8px; border-radius: 8px; border: 1px solid #d0d0d0; background-color: #f0f0f0;")

            self.first_name = QLineEdit()
            self.first_name.setStyleSheet("padding: 8px; border-radius: 8px; border: 1px solid #d0d0d0;")

            self.last_name = QLineEdit()
            self.last_name.setStyleSheet("padding: 8px; border-radius: 8px; border: 1px solid #d0d0d0;")

            self.national_id = QLineEdit()
            self.national_id.setStyleSheet("padding: 8px; border-radius: 8px; border: 1px solid #d0d0d0;")

            gender_group = QGroupBox()
            gender_layout = QHBoxLayout(gender_group)
            self.gender_male = QRadioButton("مرد")
            self.gender_female = QRadioButton("زن")
            self.gender_male.setFont(make_font(FONT_SIZE_NORMAL))
            self.gender_female.setFont(make_font(FONT_SIZE_NORMAL))
            self.gender_group = QButtonGroup()
            self.gender_group.addButton(self.gender_male)
            self.gender_group.addButton(self.gender_female)
            gender_layout.addWidget(self.gender_male)
            gender_layout.addWidget(self.gender_female)

            self.reg_date = JalaliDateEdit()
            self.job = QLineEdit()
            self.job.setStyleSheet("padding: 8px; border-radius: 8px; border: 1px solid #d0d0d0;")
            self.phone = QLineEdit()
            self.phone.setStyleSheet("padding: 8px; border-radius: 8px; border: 1px solid #d0d0d0;")
            self.address = QLineEdit()
            self.address.setStyleSheet("padding: 8px; border-radius: 8px; border: 1px solid #d0d0d0;")

            image_group = QGroupBox("عکس دندان‌ها")
            image_group.setFont(make_font(FONT_SIZE_NORMAL))
            image_layout = QVBoxLayout(image_group)

            self.image_label = QLabel()
            self.image_label.setFixedSize(200, 200)
            self.image_label.setStyleSheet("border: 1px dashed #d0d0d0; border-radius: 8px; background-color: #f8f9fc;")
            self.image_label.setAlignment(Qt.AlignCenter)
            self.image_label.setText("هیچ عکسی انتخاب نشده")

            self.upload_btn = QPushButton("📷 انتخاب عکس")
            self.upload_btn.setStyleSheet("""
                QPushButton { background-color: #4e73df; color: white; padding: 8px; border-radius: 5px; }
                QPushButton:hover { background-color: #2a5298; }
            """)
            self.upload_btn.setCursor(Qt.PointingHandCursor)
            self.upload_btn.clicked.connect(self.upload_image)
            image_layout.addWidget(self.image_label, alignment=Qt.AlignCenter)
            image_layout.addWidget(self.upload_btn, alignment=Qt.AlignCenter)

            self.description = QTextEdit()
            self.description.setPlaceholderText("توضیحات اضافی...")
            self.description.setStyleSheet("padding: 8px; border-radius: 8px; border: 1px solid #d0d0d0; min-height: 100px;")

            layout.addRow("شماره پرونده:", self.patient_id)
            layout.addRow("نام:", self.first_name)
            layout.addRow("نام خانوادگی:", self.last_name)
            layout.addRow("کد ملی:", self.national_id)
            layout.addRow("جنسیت:", gender_group)
            layout.addRow("تاریخ تشکیل پرونده:", self.reg_date)
            layout.addRow("شغل:", self.job)
            layout.addRow("شماره همراه:", self.phone)
            layout.addRow("آدرس:", self.address)
            layout.addRow(image_group)
            layout.addRow("توضیحات:", self.description)

            buttons_layout = QHBoxLayout()
            self.update_btn = QPushButton("💾 به‌روزرسانی")
            self.update_btn.setStyleSheet("""
                QPushButton { background-color: #1e3c72; color: white; padding: 10px 25px; border-radius: 8px; font-weight: bold; }
                QPushButton:hover { background-color: #2a5298; }
            """)
            self.update_btn.setCursor(Qt.PointingHandCursor)
            self.update_btn.clicked.connect(self.update_patient)

            self.back_btn = QPushButton("🔙 بازگشت")
            self.back_btn.setStyleSheet("""
                QPushButton { background-color: #6c757d; color: white; padding: 10px 25px; border-radius: 8px; font-weight: bold; }
                QPushButton:hover { background-color: #5a6268; }
            """)
            self.back_btn.setCursor(Qt.PointingHandCursor)
            self.back_btn.clicked.connect(lambda: self.main_app.stacked_widget.setCurrentIndex(2))

            buttons_layout.addWidget(self.back_btn)
            buttons_layout.addWidget(self.update_btn)
            layout.addRow(buttons_layout)

            form_frame.setLayout(layout)
            form_layout.addWidget(form_frame)
            form_layout.addStretch()
            scroll_area.setWidget(form_container)
            main_layout.addWidget(scroll_area)
            self.setLayout(main_layout)
        except Exception as e:
            QMessageBox.critical(self, "خطا", f"خطا در ایجاد فرم ویرایش: {str(e)}")

    def upload_image(self):
        try:
            file_path, _ = QFileDialog.getOpenFileName(
                self, "انتخاب عکس دندان", "",
                "Image Files (*.png *.jpg *.jpeg *.bmp)"
            )
            if file_path:
                self.image_path = file_path
                pixmap = QPixmap(file_path)
                self.image_label.setPixmap(pixmap.scaled(200, 200, Qt.KeepAspectRatio, Qt.SmoothTransformation))
                self.image_label.setText("")
        except Exception as e:
            QMessageBox.critical(self, "خطا", f"خطا در بارگذاری عکس: {str(e)}")

    def load_patient_data(self, patient_id):
        try:
            self.current_patient_id = patient_id
            self.main_app.db_cursor.execute('''
                SELECT patient_id, first_name, last_name, national_id, gender,
                       registration_date, job, phone, address, description, image_path
                FROM patients WHERE patient_id = ?
            ''', (patient_id,))
            patient = self.main_app.db_cursor.fetchone()

            if patient:
                self.patient_id.setText(patient[0])
                self.first_name.setText(patient[1])
                self.last_name.setText(patient[2])
                self.national_id.setText(patient[3])

                if patient[4] == "مرد":
                    self.gender_male.setChecked(True)
                else:
                    self.gender_female.setChecked(True)

                try:
                    year, month, day = map(int, patient[5].split('-'))
                    jalali_date = jdatetime.date.fromgregorian(year=year, month=month, day=day)
                    self.reg_date.setJalaliDate(jalali_date.year, jalali_date.month, jalali_date.day)
                except:
                    self.reg_date.setDate(QDate.currentDate())

                self.job.setText(patient[6] if patient[6] else "")
                self.phone.setText(patient[7])
                self.address.setText(patient[8] if patient[8] else "")
                self.description.setText(patient[9] if patient[9] else "")

                self.image_path = patient[10] if patient[10] else ""
                if self.image_path and os.path.exists(self.image_path):
                    pixmap = QPixmap(self.image_path)
                    self.image_label.setPixmap(pixmap.scaled(200, 200, Qt.KeepAspectRatio, Qt.SmoothTransformation))
                    self.image_label.setText("")
                else:
                    self.image_label.clear()
                    self.image_label.setText("هیچ عکسی انتخاب نشده")

                self.title.setText(f"ویرایش پرونده بیمار: {patient[1]} {patient[2]} - شماره پرونده: {patient[0]}")
        except Exception as e:
            QMessageBox.critical(self, "خطا", f"خطا در بارگذاری اطلاعات بیمار: {str(e)}")

    def update_patient(self):
        try:
            if not self.current_patient_id:
                return

            first_name = self.first_name.text()
            last_name = self.last_name.text()
            national_id = self.national_id.text()
            gender = "مرد" if self.gender_male.isChecked() else "زن"

            jalali_date = self.reg_date.getJalaliDate()
            gregorian_date = jalali_date.togregorian()
            reg_date = gregorian_date.strftime("%Y-%m-%d")

            job = self.job.text()
            phone = self.phone.text()
            address = self.address.text()
            description = self.description.toPlainText()

            if not all([first_name, last_name, national_id, phone]):
                QMessageBox.warning(self, "خطا", "لطفاً فیلدهای الزامی را پر کنید")
                return

            self.main_app.db_cursor.execute('''
                UPDATE patients SET
                    first_name = ?, last_name = ?, national_id = ?, gender = ?,
                    registration_date = ?, job = ?, phone = ?, address = ?,
                    description = ?, image_path = ?
                WHERE patient_id = ?
            ''', (
                first_name, last_name, national_id, gender, reg_date,
                job, phone, address, description, self.image_path,
                self.current_patient_id
            ))
            self.main_app.db_conn.commit()
            QMessageBox.information(self, "موفقیت", "پرونده بیمار با موفقیت به‌روزرسانی شد")
            self.main_app.home_page.load_recent_patients()
            self.main_app.stacked_widget.setCurrentIndex(2)
        except Exception as e:
            QMessageBox.critical(self, "خطا", f"خطا در به‌روزرسانی پرونده: {str(e)}")


# ============================================================
# صفحه پرونده پزشکی - با اسکرول
# ============================================================
class MedicalRecordPage(QWidget):
    def __init__(self, main_app):
        super().__init__()
        self.main_app = main_app
        self.current_patient_id = None
        self.current_patient_name = ""
        self.selected_teeth = set()
        self.tooth_buttons = {}
        self.setFont(make_font(FONT_SIZE_NORMAL))
        self.init_ui()

    def init_ui(self):
        try:
            scroll_layout = QVBoxLayout()
            scroll_layout.setContentsMargins(0, 0, 0, 0)
            scroll_area = QScrollArea()
            scroll_area.setWidgetResizable(True)
            scroll_area.setStyleSheet("border: none;")

            content_widget = QWidget()
            content_layout = QVBoxLayout(content_widget)
            content_layout.setContentsMargins(20, 20, 20, 20)
            content_layout.setAlignment(Qt.AlignTop)

            self.title = QLabel("پرونده پزشکی بیمار")
            self.title.setFont(make_font(FONT_SIZE_LARGE, True))
            self.title.setStyleSheet("color: #1e3c72; margin-bottom: 20px;")
            content_layout.addWidget(self.title, alignment=Qt.AlignCenter)

            search_layout = QHBoxLayout()
            self.search_field = QLineEdit()
            self.search_field.setPlaceholderText("جستجو بر اساس نام یا شماره پرونده...")
            self.search_field.setStyleSheet("padding: 10px; border-radius: 8px; border: 1px solid #d0d0d0;")
            self.search_field.returnPressed.connect(self.search_patient)

            self.search_btn = QPushButton("🔍 جستجو")
            self.search_btn.setStyleSheet("""
                QPushButton { background-color: #1e3c72; color: white; padding: 10px 20px; border-radius: 8px; font-weight: bold; }
                QPushButton:hover { background-color: #2a5298; }
            """)
            self.search_btn.setCursor(Qt.PointingHandCursor)
            self.search_btn.clicked.connect(self.search_patient)
            search_layout.addWidget(self.search_field)
            search_layout.addWidget(self.search_btn)
            content_layout.addLayout(search_layout)

            self.patient_info = QLabel("لطفاً یک بیمار را جستجو و انتخاب کنید")
            self.patient_info.setFont(make_font(FONT_SIZE_NORMAL))
            self.patient_info.setStyleSheet("background-color: white; border-radius: 10px; padding: 15px; color: #5a5c69;")
            content_layout.addWidget(self.patient_info)

            self.dental_chart_frame = QFrame()
            self.dental_chart_frame.setStyleSheet("background-color: white; border-radius: 15px; padding: 20px;")
            self.dental_chart_frame.setVisible(False)
            dental_layout = QVBoxLayout(self.dental_chart_frame)
            chart_title = QLabel("چارت دندان (Odontogram)")
            chart_title.setFont(make_font(FONT_SIZE_NORMAL, True))
            chart_title.setStyleSheet("color: #1e3c72; margin-bottom: 15px;")
            dental_layout.addWidget(chart_title)
            self.create_dental_chart(dental_layout)

            teeth_management_layout = QHBoxLayout()
            self.clear_selection_btn = QPushButton("🗑️ پاک کردن انتخاب‌ها")
            self.clear_selection_btn.setStyleSheet("""
                QPushButton { background-color: #e74a3b; color: white; padding: 8px 15px; border-radius: 5px; }
                QPushButton:hover { background-color: #d52a1b; }
            """)
            self.clear_selection_btn.setCursor(Qt.PointingHandCursor)
            self.clear_selection_btn.clicked.connect(self.clear_selection)

            self.show_selected_btn = QPushButton("👁️ نمایش دندان‌های انتخاب شده")
            self.show_selected_btn.setStyleSheet("""
                QPushButton { background-color: #36b9cc; color: white; padding: 8px 15px; border-radius: 5px; }
                QPushButton:hover { background-color: #2c9faf; }
            """)
            self.show_selected_btn.setCursor(Qt.PointingHandCursor)
            self.show_selected_btn.clicked.connect(self.show_selected_teeth)
            teeth_management_layout.addWidget(self.clear_selection_btn)
            teeth_management_layout.addWidget(self.show_selected_btn)
            teeth_management_layout.addStretch()
            dental_layout.addLayout(teeth_management_layout)
            content_layout.addWidget(self.dental_chart_frame)

            self.treatment_form = QFrame()
            self.treatment_form.setStyleSheet("background-color: white; border-radius: 15px; padding: 25px;")
            self.treatment_form.setVisible(False)
            form_layout = QFormLayout(self.treatment_form)
            form_layout.setLabelAlignment(Qt.AlignRight)
            form_layout.setVerticalSpacing(15)

            self.visit_date = JalaliDateEdit()
            self.selected_teeth_label = QLabel("هیچ دندانی انتخاب نشده")
            self.selected_teeth_label.setStyleSheet("padding: 8px; border-radius: 8px; border: 1px solid #d0d0d0; background-color: #f8f9fc;")
            self.treatment_title = QComboBox()
            self.treatment_title.setStyleSheet("padding: 8px; border-radius: 8px; border: 1px solid #d0d0d0;")
            self.treatment_title.addItems(["عصب کشی", "پرکردن", "روکش", "کشیدن", "ایمپلنت", "جرم گیری"])

            self.description = QTextEdit()
            self.description.setPlaceholderText("توضیحات درمان...")
            self.description.setStyleSheet("padding: 8px; border-radius: 8px; border: 1px solid #d0d0d0; min-height: 100px;")

            form_layout.addRow("تاریخ مراجعه:", self.visit_date)
            form_layout.addRow("دندان‌های انتخاب شده:", self.selected_teeth_label)
            form_layout.addRow("عنوان درمان:", self.treatment_title)
            form_layout.addRow("توضیحات:", self.description)

            self.save_btn = QPushButton("💾 ثبت درمان برای دندان‌های انتخاب شده")
            self.save_btn.setStyleSheet("""
                QPushButton { background-color: #1e3c72; color: white; padding: 10px 25px; border-radius: 8px; font-weight: bold; }
                QPushButton:hover { background-color: #2a5298; }
            """)
            self.save_btn.setCursor(Qt.PointingHandCursor)
            self.save_btn.clicked.connect(self.save_treatment)
            form_layout.addRow(self.save_btn)
            content_layout.addWidget(self.treatment_form)

            treatments_group = QGroupBox("تاریخچه درمان‌ها")
            treatments_group.setFont(make_font(FONT_SIZE_NORMAL, True))
            treatments_layout = QVBoxLayout(treatments_group)
            self.treatments_table = QTableWidget()
            self.treatments_table.setMinimumHeight(400)
            self.treatments_table.setStyleSheet("""
                QTableWidget { background-color: white; border-radius: 10px; padding: 10px; alternate-background-color: #f8f9fc; selection-background-color: #e6f0ff; selection-color: #1e3c72; gridline-color: #e3e6f0; }
                QHeaderView::section { background-color: #36b9cc; color: white; padding: 8px; font-weight: bold; }
            """)
            self.treatments_table.setColumnCount(5)
            self.treatments_table.setHorizontalHeaderLabels([
                "تاریخ مراجعه", "شماره دندان", "عنوان درمان", "توضیحات", "عملیات"
            ])
            self.treatments_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
            self.treatments_table.setAlternatingRowColors(True)
            self.treatments_table.verticalHeader().setVisible(False)
            treatments_layout.addWidget(self.treatments_table)
            content_layout.addWidget(treatments_group)

            self.back_btn = QPushButton("🔙 بازگشت")
            self.back_btn.setStyleSheet("""
                QPushButton { background-color: #6c757d; color: white; padding: 10px 25px; border-radius: 8px; font-weight: bold; }
                QPushButton:hover { background-color: #5a6268; }
            """)
            self.back_btn.setCursor(Qt.PointingHandCursor)
            self.back_btn.clicked.connect(lambda: self.main_app.stacked_widget.setCurrentIndex(2))
            content_layout.addWidget(self.back_btn, alignment=Qt.AlignRight)

            scroll_area.setWidget(content_widget)
            scroll_layout.addWidget(scroll_area)
            self.setLayout(scroll_layout)
        except Exception as e:
            QMessageBox.critical(self, "خطا", f"خطا در ایجاد صفحه پرونده پزشکی: {str(e)}")

    def create_dental_chart(self, layout):
        grid_layout = QGridLayout()
        grid_layout.setSpacing(5)

        upper_label = QLabel("فک بالا")
        upper_label.setFont(make_font(FONT_SIZE_NORMAL, True))
        upper_label.setAlignment(Qt.AlignCenter)
        grid_layout.addWidget(upper_label, 0, 0, 1, 2)

        lower_label = QLabel("فک پایین")
        lower_label.setFont(make_font(FONT_SIZE_NORMAL, True))
        lower_label.setAlignment(Qt.AlignCenter)
        grid_layout.addWidget(lower_label, 2, 0, 1, 2)

        right_label = QLabel("سمت راست")
        right_label.setFont(make_font(FONT_SIZE_NORMAL, True))
        right_label.setAlignment(Qt.AlignCenter)
        grid_layout.addWidget(right_label, 1, 0)

        left_label = QLabel("سمت چپ")
        left_label.setFont(make_font(FONT_SIZE_NORMAL, True))
        left_label.setAlignment(Qt.AlignCenter)
        grid_layout.addWidget(left_label, 1, 1)

        positions = [
            ("راست بالا", 0, 0), ("چپ بالا", 0, 1),
            ("راست پایین", 2, 0), ("چپ پایین", 2, 1)
        ]
        for pos_name, row, col in positions:
            frame = QFrame()
            frame.setStyleSheet("border: 1px solid #d0d0d0; border-radius: 5px; padding: 5px;")
            frame_layout = QHBoxLayout(frame)
            for i in range(1, 9):
                btn = QPushButton(str(i))
                btn.setFixedSize(30, 30)
                btn.setCheckable(True)
                btn.setStyleSheet("""
                    QPushButton { background-color: #f8f9fc; border: 1px solid #d0d0d0; border-radius: 15px; font-weight: bold; }
                    QPushButton:checked { background-color: #1cc88a; color: white; }
                    QPushButton:hover { background-color: #e6f0ff; }
                """)
                btn.setCursor(Qt.PointingHandCursor)
                tooth_id = f"{i} {pos_name}"
                self.tooth_buttons[tooth_id] = btn
                btn.clicked.connect(lambda checked, tooth=tooth_id: self.tooth_toggled(tooth, checked))
                frame_layout.addWidget(btn)
            grid_layout.addWidget(frame, row, col)
        layout.addLayout(grid_layout)

    def tooth_toggled(self, tooth, checked):
        if checked:
            self.selected_teeth.add(tooth)
        else:
            self.selected_teeth.discard(tooth)
        self.update_selected_teeth_label()

    def update_selected_teeth_label(self):
        if self.selected_teeth:
            teeth_list = ", ".join(sorted(self.selected_teeth))
            self.selected_teeth_label.setText(teeth_list)
        else:
            self.selected_teeth_label.setText("هیچ دندانی انتخاب نشده")

    def clear_selection(self):
        for tooth in list(self.selected_teeth):
            self.tooth_buttons[tooth].setChecked(False)
        self.selected_teeth.clear()
        self.update_selected_teeth_label()

    def show_selected_teeth(self):
        if self.selected_teeth:
            teeth_list = ", ".join(sorted(self.selected_teeth))
            QMessageBox.information(self, "دندان‌های انتخاب شده", f"دندان‌های انتخاب شده: {teeth_list}")
        else:
            QMessageBox.information(self, "دندان‌های انتخاب شده", "هیچ دندانی انتخاب نشده است")

    def search_patient(self):
        try:
            search_term = self.search_field.text()
            if not search_term:
                QMessageBox.warning(self, "خطا", "لطفاً عبارت جستجو را وارد کنید")
                return

            self.main_app.db_cursor.execute('''
                SELECT patient_id, first_name, last_name FROM patients
                WHERE patient_id LIKE ? OR first_name LIKE ? OR last_name LIKE ?
            ''', (f'%{search_term}%', f'%{search_term}%', f'%{search_term}%'))
            patients = self.main_app.db_cursor.fetchall()

            if not patients:
                QMessageBox.information(self, "یافت نشد", "بیماری با مشخصات وارد شده یافت نشد")
                return

            patient = patients[0]
            self.current_patient_id = patient[0]
            self.current_patient_name = f"{patient[1]} {patient[2]}"
            self.patient_info.setText(f"بیمار انتخاب شده: {self.current_patient_name} - شماره پرونده: {self.current_patient_id}")
            self.dental_chart_frame.setVisible(True)
            self.treatment_form.setVisible(True)
            self.load_treatments()
            self.search_field.clear()
        except Exception as e:
            QMessageBox.critical(self, "خطا", f"خطا در جستجوی بیمار: {str(e)}")

    def load_treatments(self):
        try:
            self.main_app.db_cursor.execute('''
                SELECT id, visit_date, tooth_number, treatment_title, description
                FROM medical_records WHERE patient_id = ?
            ''', (self.current_patient_id,))
            treatments = self.main_app.db_cursor.fetchall()
            self.treatments_table.setRowCount(len(treatments))

            for row, treatment in enumerate(treatments):
                try:
                    year, month, day = map(int, treatment[1].split('-'))
                    jalali_date = jdatetime.date.fromgregorian(year=year, month=month, day=day)
                    jalali_date_str = f"{jalali_date.year}/{jalali_date.month:02d}/{jalali_date.day:02d}"
                except:
                    jalali_date_str = "تاریخ نامعتبر"

                date_item = QTableWidgetItem(jalali_date_str)
                date_item.setData(Qt.UserRole, treatment[0])
                date_item.setTextAlignment(Qt.AlignCenter)
                self.treatments_table.setItem(row, 0, date_item)

                tooth_item = QTableWidgetItem(treatment[2])
                tooth_item.setTextAlignment(Qt.AlignCenter)
                self.treatments_table.setItem(row, 1, tooth_item)

                title_item = QTableWidgetItem(treatment[3])
                title_item.setTextAlignment(Qt.AlignCenter)
                self.treatments_table.setItem(row, 2, title_item)

                desc_item = QTableWidgetItem(treatment[4] if treatment[4] else "")
                self.treatments_table.setItem(row, 3, desc_item)

                delete_btn = QPushButton("🗑️ حذف")
                delete_btn.setStyleSheet("""
                    QPushButton { background-color: #e74a3b; color: white; padding: 5px 10px; border-radius: 5px; }
                    QPushButton:hover { background-color: #d52a1b; }
                """)
                delete_btn.setCursor(Qt.PointingHandCursor)
                delete_btn.clicked.connect(lambda _, r=row: self.delete_treatment(r))

                widget = QWidget()
                btn_layout = QHBoxLayout(widget)
                btn_layout.addWidget(delete_btn)
                btn_layout.setContentsMargins(0, 0, 0, 0)
                self.treatments_table.setCellWidget(row, 4, widget)
        except Exception as e:
            QMessageBox.critical(self, "خطا", f"خطا در بارگذاری درمان‌ها: {str(e)}")

    def save_treatment(self):
        try:
            if not self.current_patient_id:
                QMessageBox.warning(self, "خطا", "لطفاً ابتدا یک بیمار را انتخاب کنید")
                return
            if not self.selected_teeth:
                QMessageBox.warning(self, "خطا", "لطفاً حداقل یک دندان را انتخاب کنید")
                return

            treatment_title = self.treatment_title.currentText()
            description = self.description.toPlainText()
            jalali_date = self.visit_date.getJalaliDate()
            gregorian_date = jalali_date.togregorian()
            visit_date = gregorian_date.strftime("%Y-%m-%d")

            for tooth in self.selected_teeth:
                self.main_app.db_cursor.execute('''
                    INSERT INTO medical_records (patient_id, visit_date, tooth_number, treatment_title, description)
                    VALUES (?, ?, ?, ?, ?)
                ''', (self.current_patient_id, visit_date, tooth, treatment_title, description))
            self.main_app.db_conn.commit()
            QMessageBox.information(self, "موفقیت", f"درمان برای {len(self.selected_teeth)} دندان با موفقیت ثبت شد")
            self.clear_form()
            self.load_treatments()
        except Exception as e:
            QMessageBox.critical(self, "خطا", f"خطا در ثبت درمان: {str(e)}")

    def delete_treatment(self, row):
        try:
            treatment_id = self.treatments_table.item(row, 0).data(Qt.UserRole)
            reply = QMessageBox.question(
                self, "حذف درمان", "آیا از حذف این درمان مطمئن هستید؟",
                QMessageBox.Yes | QMessageBox.No
            )
            if reply == QMessageBox.Yes:
                self.main_app.db_cursor.execute("DELETE FROM medical_records WHERE id = ?", (treatment_id,))
                self.main_app.db_conn.commit()
                self.load_treatments()
                QMessageBox.information(self, "موفقیت", "درمان با موفقیت حذف شد")
        except Exception as e:
            QMessageBox.critical(self, "خطا", f"خطا در حذف درمان: {str(e)}")

    def clear_form(self):
        try:
            self.description.clear()
            self.clear_selection()
            today = jdatetime.date.today()
            self.visit_date.setJalaliDate(today.year, today.month, today.day)
        except Exception as e:
            QMessageBox.critical(self, "خطا", f"خطا در پاک کردن فرم: {str(e)}")

    def load_patient_data(self, patient_id, patient_name):
        try:
            self.current_patient_id = patient_id
            self.current_patient_name = patient_name
            self.title.setText(f"پرونده پزشکی بیمار: {patient_name}")
            self.patient_info.setText(f"بیمار انتخاب شده: {patient_name} - شماره پرونده: {patient_id}")
            self.dental_chart_frame.setVisible(True)
            self.treatment_form.setVisible(True)
            self.load_treatments()
        except Exception as e:
            QMessageBox.critical(self, "خطا", f"خطا در بارگذاری اطلاعات بیمار: {str(e)}")


# ============================================================
# صفحه نوبت‌دهی - همه تب‌ها با اسکرول
# ============================================================
class AppointmentPage(QWidget):
    def __init__(self, main_app):
        super().__init__()
        self.main_app = main_app
        self.setFont(make_font(FONT_SIZE_NORMAL))
        self.init_ui()

    def init_ui(self):
        try:
            layout = QVBoxLayout()
            layout.setContentsMargins(20, 20, 20, 20)

            title = QLabel("سیستم نوبت‌دهی")
            title.setFont(make_font(FONT_SIZE_LARGE, True))
            title.setStyleSheet("color: #1e3c72; margin-bottom: 20px;")
            layout.addWidget(title, alignment=Qt.AlignCenter)

            tab_widget = QTabWidget()
            tab_widget.setStyleSheet("""
                QTabWidget::pane { border: 1px solid #d0d0d0; border-radius: 8px; background-color: white; }
                QTabBar::tab {
                    background: #f8f9fc; border: 1px solid #d0d0d0; padding: 10px 20px;
                    margin-right: 2px; border-top-left-radius: 8px; border-top-right-radius: 8px;
                }
                QTabBar::tab:selected { background: #4e73df; color: white; border-bottom: 2px solid #4e73df; }
            """)

            new_appointment_tab = QWidget()
            self.setup_new_appointment_tab(new_appointment_tab)
            tab_widget.addTab(new_appointment_tab, "ایجاد نوبت جدید")

            view_appointments_tab = QWidget()
            self.setup_view_appointments_tab(view_appointments_tab)
            tab_widget.addTab(view_appointments_tab, "مشاهده نوبت‌ها")

            patient_appointments_tab = QWidget()
            self.setup_patient_appointments_tab(patient_appointments_tab)
            tab_widget.addTab(patient_appointments_tab, "🔍 نوبت‌های بیمار")

            layout.addWidget(tab_widget)
            self.setLayout(layout)
        except Exception as e:
            QMessageBox.critical(self, "خطا", f"خطا در ایجاد صفحه نوبت‌دهی: {str(e)}")

    def setup_new_appointment_tab(self, tab):
        try:
            outer_layout = QVBoxLayout(tab)
            outer_layout.setContentsMargins(0, 0, 0, 0)

            scroll_area = QScrollArea()
            scroll_area.setWidgetResizable(True)
            scroll_area.setStyleSheet("border: none;")

            content_widget = QWidget()
            content_widget.setStyleSheet("background-color: transparent;")
            layout = QVBoxLayout(content_widget)
            layout.setContentsMargins(20, 20, 20, 20)

            form_frame = QFrame()
            form_frame.setStyleSheet("background-color: white; border-radius: 15px; padding: 25px;")
            form_layout = QFormLayout(form_frame)
            form_layout.setLabelAlignment(Qt.AlignRight)
            form_layout.setVerticalSpacing(18)

            self.patient_search = QLineEdit()
            self.patient_search.setPlaceholderText("جستجوی بیمار بر اساس نام یا شماره پرونده...")
            self.patient_search.setStyleSheet("padding: 10px; border-radius: 8px; border: 1px solid #d0d0d0;")
            self.patient_search.setMinimumHeight(45)
            self.patient_search.returnPressed.connect(self.search_patient_for_appointment)

            self.search_patient_btn = QPushButton("🔍 جستجو")
            self.search_patient_btn.setStyleSheet("""
                QPushButton { background-color: #1e3c72; color: white; padding: 10px 20px; border-radius: 8px; font-weight: bold; }
                QPushButton:hover { background-color: #2a5298; }
            """)
            self.search_patient_btn.setCursor(Qt.PointingHandCursor)
            self.search_patient_btn.clicked.connect(self.search_patient_for_appointment)
            self.search_patient_btn.setMinimumHeight(45)

            self.patient_info = QLabel("هیچ بیماری انتخاب نشده")
            self.patient_info.setStyleSheet("""
                padding: 12px 15px; border-radius: 8px; border: 2px solid #d0d0d0;
                background-color: #f8f9fc; font-size: 16px;
                font-weight: bold; color: #1e3c72; min-height: 50px;
            """)
            self.patient_info.setMinimumHeight(55)
            self.patient_info.setWordWrap(True)

            self.doctor_combo = QComboBox()
            self.doctor_combo.setStyleSheet("""
                QComboBox {
                    padding: 14px 18px; border-radius: 10px;
                    border: 2px solid #d0d0d0; font-size: 18px;
                    font-weight: bold; min-height: 55px;
                    color: #1e3c72; background-color: white;
                }
                QComboBox:hover { border: 2px solid #4e73df; }
                QComboBox::drop-down { width: 30px; }
                QComboBox QAbstractItemView {
                    font-size: 18px; font-weight: bold;
                    padding: 12px; min-height: 45px;
                    background-color: white;
                    selection-background-color: #e6f0ff;
                    selection-color: #1e3c72;
                    outline: 0;
                }
            """)
            self.doctor_combo.setMinimumHeight(60)
            self.doctor_combo.setMinimumWidth(350)
            self.load_doctors_to_combo()

            self.appointment_date = JalaliDateEdit()

            time_layout = QHBoxLayout()
            time_layout.setSpacing(15)

            hour_label = QLabel("ساعت:")
            hour_label.setFont(make_font(FONT_SIZE_MEDIUM, True))
            hour_label.setStyleSheet("color: #1e3c72;")

            self.hour_combo = QComboBox()
            self.hour_combo.setStyleSheet("""
                QComboBox {
                    padding: 14px 18px; border-radius: 10px;
                    border: 2px solid #d0d0d0; font-size: 18px;
                    font-weight: bold; min-height: 55px;
                    min-width: 130px; color: #1e3c72;
                    background-color: white;
                }
                QComboBox:hover { border: 2px solid #4e73df; }
                QComboBox QAbstractItemView {
                    font-size: 17px; font-weight: bold;
                    padding: 10px; min-height: 40px;
                    background-color: white;
                    selection-background-color: #e6f0ff;
                    selection-color: #1e3c72;
                }
            """)
            self.hour_combo.setMinimumHeight(55)
            self.hour_combo.setMinimumWidth(130)
            for h in range(1, 22):
                self.hour_combo.addItem(f"{h:02d}", h)

            minute_label = QLabel("دقیقه:")
            minute_label.setFont(make_font(FONT_SIZE_MEDIUM, True))
            minute_label.setStyleSheet("color: #1e3c72;")

            self.minute_combo = QComboBox()
            self.minute_combo.setStyleSheet("""
                QComboBox {
                    padding: 14px 18px; border-radius: 10px;
                    border: 2px solid #d0d0d0; font-size: 18px;
                    font-weight: bold; min-height: 55px;
                    min-width: 130px; color: #1e3c72;
                    background-color: white;
                }
                QComboBox:hover { border: 2px solid #4e73df; }
                QComboBox QAbstractItemView {
                    font-size: 17px; font-weight: bold;
                    padding: 10px; min-height: 40px;
                    background-color: white;
                    selection-background-color: #e6f0ff;
                    selection-color: #1e3c72;
                }
            """)
            self.minute_combo.setMinimumHeight(55)
            self.minute_combo.setMinimumWidth(130)
            for m in range(0, 60):
                self.minute_combo.addItem(f"{m:02d}", m)

            try:
                current_time = QTime.currentTime()
                cur_hour = current_time.hour()
                if cur_hour == 0:
                    cur_hour = 1
                elif cur_hour > 21:
                    cur_hour = 21
                self.hour_combo.setCurrentIndex(cur_hour - 1)
                self.minute_combo.setCurrentIndex(current_time.minute())
            except:
                self.hour_combo.setCurrentIndex(0)
                self.minute_combo.setCurrentIndex(0)

            time_layout.addWidget(hour_label)
            time_layout.addWidget(self.hour_combo)
            time_layout.addSpacing(20)
            time_layout.addWidget(minute_label)
            time_layout.addWidget(self.minute_combo)
            time_layout.addStretch()

            self.appointment_description = QTextEdit()
            self.appointment_description.setPlaceholderText("توضیحات نوبت...")
            self.appointment_description.setStyleSheet("padding: 8px; border-radius: 8px; border: 1px solid #d0d0d0; min-height: 100px;")

            form_layout.addRow("جستجوی بیمار:", self.patient_search)
            form_layout.addRow("", self.search_patient_btn)
            form_layout.addRow("بیمار انتخاب شده:", self.patient_info)
            form_layout.addRow("پزشک معالج:", self.doctor_combo)
            form_layout.addRow("تاریخ نوبت:", self.appointment_date)
            form_layout.addRow("زمان نوبت:", time_layout)
            form_layout.addRow("توضیحات:", self.appointment_description)

            self.create_appointment_btn = QPushButton("💾 ایجاد نوبت")
            self.create_appointment_btn.setStyleSheet("""
                QPushButton { background-color: #1e3c72; color: white; padding: 14px 25px; border-radius: 8px; font-weight: bold; font-size: 16px; }
                QPushButton:hover { background-color: #2a5298; }
            """)
            self.create_appointment_btn.setCursor(Qt.PointingHandCursor)
            self.create_appointment_btn.setMinimumHeight(55)
            self.create_appointment_btn.clicked.connect(self.create_appointment)
            form_layout.addRow(self.create_appointment_btn)

            layout.addWidget(form_frame)
            layout.addStretch()

            scroll_area.setWidget(content_widget)
            outer_layout.addWidget(scroll_area)
        except Exception as e:
            QMessageBox.critical(self, "خطا", f"خطا در ایجاد تب نوبت جدید: {str(e)}")

    def load_doctors_to_combo(self):
        try:
            current_data = self.doctor_combo.currentData() if hasattr(self, 'doctor_combo') else None
            self.doctor_combo.clear()
            self.doctor_combo.addItem("انتخاب پزشک...", "")
            self.main_app.db_cursor.execute("SELECT doctor_id, first_name, last_name FROM doctors ORDER BY CAST(doctor_id AS INTEGER)")
            for doc in self.main_app.db_cursor.fetchall():
                self.doctor_combo.addItem(f"دکتر {doc[1]} {doc[2]}", doc[0])
            if current_data:
                idx = self.doctor_combo.findData(current_data)
                if idx >= 0:
                    self.doctor_combo.setCurrentIndex(idx)
        except Exception as e:
            print(f"Error loading doctors to combo: {e}")

    def setup_view_appointments_tab(self, tab):
        try:
            outer_layout = QVBoxLayout(tab)
            outer_layout.setContentsMargins(0, 0, 0, 0)

            scroll_area = QScrollArea()
            scroll_area.setWidgetResizable(True)
            scroll_area.setStyleSheet("border: none;")

            content_widget = QWidget()
            content_widget.setStyleSheet("background-color: transparent;")
            layout = QVBoxLayout(content_widget)
            layout.setContentsMargins(20, 20, 20, 20)

            filter_layout = QHBoxLayout()
            self.filter_date = JalaliDateEdit()

            self.filter_status = QComboBox()
            self.filter_status.addItem("همه وضعیت‌ها", "")
            self.filter_status.addItem("برنامه‌ریزی شده", "scheduled")
            self.filter_status.addItem("انجام شده", "completed")
            self.filter_status.addItem("لغو شده", "cancelled")
            self.filter_status.setStyleSheet("padding: 8px; border-radius: 8px; border: 1px solid #d0d0d0;")

            self.all_search_field = QLineEdit()
            self.all_search_field.setPlaceholderText("جستجوی بیمار...")
            self.all_search_field.setStyleSheet("padding: 8px; border-radius: 8px; border: 1px solid #d0d0d0;")
            self.all_search_field.returnPressed.connect(self.filter_appointments)

            self.filter_btn = QPushButton("🔍 فیلتر")
            self.filter_btn.setStyleSheet("""
                QPushButton { background-color: #1e3c72; color: white; padding: 8px 15px; border-radius: 5px; }
                QPushButton:hover { background-color: #2a5298; }
            """)
            self.filter_btn.setCursor(Qt.PointingHandCursor)
            self.filter_btn.clicked.connect(self.filter_appointments)

            self.show_all_btn = QPushButton("📋 همه نوبت‌ها")
            self.show_all_btn.setStyleSheet("""
                QPushButton { background-color: #36b9cc; color: white; padding: 8px 15px; border-radius: 5px; }
                QPushButton:hover { background-color: #2c9faf; }
            """)
            self.show_all_btn.setCursor(Qt.PointingHandCursor)
            self.show_all_btn.clicked.connect(lambda: self.load_appointments(None))

            filter_layout.addWidget(QLabel("تاریخ:"))
            filter_layout.addWidget(self.filter_date)
            filter_layout.addWidget(QLabel("وضعیت:"))
            filter_layout.addWidget(self.filter_status)
            filter_layout.addWidget(self.all_search_field)
            filter_layout.addWidget(self.filter_btn)
            filter_layout.addWidget(self.show_all_btn)
            filter_layout.addStretch()
            layout.addLayout(filter_layout)

            self.appointments_table = QTableWidget()
            self.appointments_table.setStyleSheet("""
                QTableWidget { background-color: white; border-radius: 10px; padding: 10px; alternate-background-color: #f8f9fc; selection-background-color: #e6f0ff; selection-color: #1e3c72; gridline-color: #e3e6f0; }
                QHeaderView::section { background-color: #4e73df; color: white; padding: 10px; font-weight: bold; }
            """)
            self.appointments_table.setColumnCount(8)
            self.appointments_table.setHorizontalHeaderLabels([
                "تاریخ نوبت", "زمان نوبت", "پزشک", "شماره پرونده", "نام بیمار", "توضیحات", "وضعیت", "عملیات"
            ])
            self.appointments_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
            self.appointments_table.setAlternatingRowColors(True)
            self.appointments_table.verticalHeader().setVisible(False)
            self.appointments_table.verticalHeader().setDefaultSectionSize(70)
            self.appointments_table.setMinimumHeight(450)

            self.load_appointments()
            layout.addWidget(self.appointments_table)
            layout.addStretch()

            scroll_area.setWidget(content_widget)
            outer_layout.addWidget(scroll_area)
        except Exception as e:
            QMessageBox.critical(self, "خطا", f"خطا در ایجاد تب مشاهده نوبت‌ها: {str(e)}")

    def setup_patient_appointments_tab(self, tab):
        try:
            outer_layout = QVBoxLayout(tab)
            outer_layout.setContentsMargins(0, 0, 0, 0)

            scroll_area = QScrollArea()
            scroll_area.setWidgetResizable(True)
            scroll_area.setStyleSheet("border: none;")

            content_widget = QWidget()
            content_widget.setStyleSheet("background-color: transparent;")
            layout = QVBoxLayout(content_widget)
            layout.setContentsMargins(20, 20, 20, 20)

            search_frame = QFrame()
            search_frame.setStyleSheet("background-color: white; border-radius: 10px; padding: 15px;")
            search_layout = QHBoxLayout(search_frame)

            self.patient_tab_search = QLineEdit()
            self.patient_tab_search.setPlaceholderText("جستجوی بیمار بر اساس نام یا شماره پرونده...")
            self.patient_tab_search.setStyleSheet("padding: 10px; border-radius: 8px; border: 1px solid #d0d0d0;")
            self.patient_tab_search.returnPressed.connect(self.search_all_patient_appointments)

            self.patient_tab_search_btn = QPushButton("🔍 جستجو")
            self.patient_tab_search_btn.setStyleSheet("""
                QPushButton { background-color: #1e3c72; color: white; padding: 10px 20px; border-radius: 8px; font-weight: bold; }
                QPushButton:hover { background-color: #2a5298; }
            """)
            self.patient_tab_search_btn.setCursor(Qt.PointingHandCursor)
            self.patient_tab_search_btn.clicked.connect(self.search_all_patient_appointments)

            search_layout.addWidget(self.patient_tab_search)
            search_layout.addWidget(self.patient_tab_search_btn)
            layout.addWidget(search_frame)

            self.patient_info_label = QLabel("لطفاً یک بیمار را جستجو کنید")
            self.patient_info_label.setStyleSheet("""
                padding: 12px; background-color: #e8f4fd; border-radius: 8px;
                font-weight: bold; color: #1e3c72;
            """)
            self.patient_info_label.setWordWrap(True)
            layout.addWidget(self.patient_info_label)

            self.patient_appointments_table = QTableWidget()
            self.patient_appointments_table.setStyleSheet("""
                QTableWidget { background-color: white; border-radius: 10px; padding: 10px; alternate-background-color: #f8f9fc; gridline-color: #e3e6f0; }
                QHeaderView::section { background-color: #4e73df; color: white; padding: 10px; font-weight: bold; }
            """)
            self.patient_appointments_table.setColumnCount(7)
            self.patient_appointments_table.setHorizontalHeaderLabels([
                "تاریخ", "ساعت", "پزشک", "نام بیمار", "توضیحات", "وضعیت", "شماره پرونده"
            ])
            self.patient_appointments_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
            self.patient_appointments_table.setAlternatingRowColors(True)
            self.patient_appointments_table.verticalHeader().setVisible(False)
            self.patient_appointments_table.verticalHeader().setDefaultSectionSize(65)
            self.patient_appointments_table.setMinimumHeight(400)
            layout.addWidget(self.patient_appointments_table)
            layout.addStretch()

            scroll_area.setWidget(content_widget)
            outer_layout.addWidget(scroll_area)
        except Exception as e:
            QMessageBox.critical(self, "خطا", f"خطا در ایجاد تب نوبت‌های بیمار: {str(e)}")

    def search_patient_for_appointment(self):
        try:
            search_term = self.patient_search.text()
            if not search_term:
                QMessageBox.warning(self, "خطا", "لطفاً عبارت جستجو را وارد کنید")
                return

            self.main_app.db_cursor.execute('''
                SELECT patient_id, first_name, last_name FROM patients
                WHERE patient_id LIKE ? OR first_name LIKE ? OR last_name LIKE ?
            ''', (f'%{search_term}%', f'%{search_term}%', f'%{search_term}%'))
            patients = self.main_app.db_cursor.fetchall()

            if not patients:
                QMessageBox.information(self, "یافت نشد", "بیماری با مشخصات وارد شده یافت نشد")
                return

            patient = patients[0]
            self.selected_patient_id = patient[0]
            self.selected_patient_name = f"{patient[1]} {patient[2]}"
            self.patient_info.setText(f"بیمار انتخاب شده: {self.selected_patient_name} - شماره پرونده: {self.selected_patient_id}")
            self.patient_search.clear()
        except Exception as e:
            QMessageBox.critical(self, "خطا", f"خطا در جستجوی بیمار: {str(e)}")

    def create_appointment(self):
        try:
            if not hasattr(self, 'selected_patient_id'):
                QMessageBox.warning(self, "خطا", "لطفاً ابتدا یک بیمار را انتخاب کنید")
                return

            doctor_id = self.doctor_combo.currentData()
            if not doctor_id:
                QMessageBox.warning(self, "خطا", "لطفاً پزشک معالج را انتخاب کنید")
                return
            doctor_name = self.doctor_combo.currentText().replace("دکتر ", "").strip()

            jalali_date = self.appointment_date.getJalaliDate()
            gregorian_date = jalali_date.togregorian()
            appointment_date = gregorian_date.strftime("%Y-%m-%d")

            try:
                hour = self.hour_combo.currentData()
                minute = self.minute_combo.currentData()
                if hour is None:
                    hour = 1
                if minute is None:
                    minute = 0
                appointment_time = f"{int(hour):02d}:{int(minute):02d}"
            except:
                appointment_time = "01:00"

            description = self.appointment_description.toPlainText()

            self.main_app.db_cursor.execute('''
                INSERT INTO appointments (
                    patient_id, patient_name, appointment_date, appointment_time,
                    description, status, doctor_id, doctor_name
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                self.selected_patient_id, self.selected_patient_name, appointment_date,
                appointment_time, description, 'scheduled', doctor_id, doctor_name
            ))
            self.main_app.db_conn.commit()

            QMessageBox.information(self, "موفقیت", "نوبت با موفقیت ثبت شد")
            self.clear_appointment_form()
            self.load_appointments()
        except Exception as e:
            QMessageBox.critical(self, "خطا", f"خطا در ثبت نوبت: {str(e)}")

    def clear_appointment_form(self):
        try:
            self.patient_search.clear()
            self.patient_info.setText("هیچ بیماری انتخاب نشده")
            self.appointment_description.clear()
            if hasattr(self, 'doctor_combo'):
                self.doctor_combo.setCurrentIndex(0)
            today = jdatetime.date.today()
            self.appointment_date.setJalaliDate(today.year, today.month, today.day)
            try:
                current_time = QTime.currentTime()
                cur_hour = current_time.hour()
                if cur_hour == 0:
                    cur_hour = 1
                elif cur_hour > 21:
                    cur_hour = 21
                self.hour_combo.setCurrentIndex(cur_hour - 1)
                self.minute_combo.setCurrentIndex(current_time.minute())
            except:
                pass
            if hasattr(self, 'selected_patient_id'):
                del self.selected_patient_id
        except Exception as e:
            QMessageBox.critical(self, "خطا", f"خطا در پاک کردن فرم: {str(e)}")

    def _format_time_ampm(self, time_str):
        try:
            parts = time_str.split(":")
            hour = int(parts[0])
            minute = int(parts[1])
            am_pm = "ق.ظ" if hour < 12 else "ب.ظ"
            hour_12 = hour % 12
            if hour_12 == 0:
                hour_12 = 12
            return f"{hour_12}:{minute:02d} {am_pm}"
        except:
            return time_str

    def _get_status_text(self, status):
        return {"scheduled": "برنامه‌ریزی شده", "completed": "انجام شده", "cancelled": "لغو شده"}.get(status, status)

    def _get_status_color(self, status):
        return {"scheduled": "#36b9cc", "completed": "#1cc88a", "cancelled": "#e74a3b"}.get(status, "#6c757d")

    def load_appointments(self, filters=None):
        try:
            query = '''
                SELECT id, appointment_date, appointment_time, patient_id, patient_name,
                       description, status, doctor_id, doctor_name
                FROM appointments WHERE 1=1
            '''
            params = []

            if filters:
                if filters.get('date'):
                    query += " AND appointment_date = ?"
                    params.append(filters['date'])
                if filters.get('status'):
                    query += " AND status = ?"
                    params.append(filters['status'])
                if filters.get('search'):
                    query += " AND (patient_name LIKE ? OR patient_id LIKE ?)"
                    params.extend([f'%{filters["search"]}%', f'%{filters["search"]}%'])

            query += " ORDER BY appointment_date DESC, appointment_time DESC"
            self.main_app.db_cursor.execute(query, params)
            appointments = self.main_app.db_cursor.fetchall()
            self.appointments_table.setRowCount(len(appointments))

            for row, appointment in enumerate(appointments):
                try:
                    year, month, day = map(int, appointment[1].split('-'))
                    jalali_date = jdatetime.date.fromgregorian(year=year, month=month, day=day)
                    jalali_date_str = f"{jalali_date.year}/{jalali_date.month:02d}/{jalali_date.day:02d}"
                except:
                    jalali_date_str = "تاریخ نامعتبر"

                date_item = QTableWidgetItem(jalali_date_str)
                date_item.setData(Qt.UserRole, appointment[0])
                date_item.setTextAlignment(Qt.AlignCenter)
                self.appointments_table.setItem(row, 0, date_item)

                time_item = QTableWidgetItem(self._format_time_ampm(appointment[2]))
                time_item.setTextAlignment(Qt.AlignCenter)
                self.appointments_table.setItem(row, 1, time_item)

                doctor_display = appointment[8] if appointment[8] else "—"
                doctor_item = QTableWidgetItem(doctor_display)
                doctor_item.setTextAlignment(Qt.AlignCenter)
                doctor_item.setForeground(QColor("#1e3c72"))
                doctor_item.setFont(make_font(FONT_SIZE_MEDIUM, True))
                self.appointments_table.setItem(row, 2, doctor_item)

                patient_id_item = QTableWidgetItem(appointment[3])
                patient_id_item.setTextAlignment(Qt.AlignCenter)
                self.appointments_table.setItem(row, 3, patient_id_item)

                patient_name_item = QTableWidgetItem(appointment[4])
                patient_name_item.setTextAlignment(Qt.AlignCenter)
                patient_name_item.setFont(make_font(FONT_SIZE_NORMAL, True))
                self.appointments_table.setItem(row, 4, patient_name_item)

                desc_item = QTableWidgetItem(appointment[5] if appointment[5] else "")
                self.appointments_table.setItem(row, 5, desc_item)

                status = appointment[6]
                status_item = QTableWidgetItem(self._get_status_text(status))
                status_item.setTextAlignment(Qt.AlignCenter)
                status_item.setForeground(QColor(self._get_status_color(status)))
                status_item.setFont(make_font(FONT_SIZE_SMALL + 1, True))
                self.appointments_table.setItem(row, 6, status_item)

                widget = QWidget()
                btn_layout = QHBoxLayout(widget)
                btn_layout.setContentsMargins(0, 0, 0, 0)

                if status == 'scheduled':
                    complete_btn = QPushButton("✅ انجام شده")
                    complete_btn.setStyleSheet("""
                        QPushButton { background-color: #1cc88a; color: white; padding: 6px 12px; border-radius: 5px; font-weight: bold; }
                        QPushButton:hover { background-color: #17a673; }
                    """)
                    complete_btn.setCursor(Qt.PointingHandCursor)
                    complete_btn.clicked.connect(lambda _, r=row: self.update_appointment_status(r, "completed"))

                    cancel_btn = QPushButton("❌ لغو")
                    cancel_btn.setStyleSheet("""
                        QPushButton { background-color: #e74a3b; color: white; padding: 6px 12px; border-radius: 5px; font-weight: bold; }
                        QPushButton:hover { background-color: #d52a1b; }
                    """)
                    cancel_btn.setCursor(Qt.PointingHandCursor)
                    cancel_btn.clicked.connect(lambda _, r=row: self.update_appointment_status(r, "cancelled"))

                    btn_layout.addWidget(complete_btn)
                    btn_layout.addWidget(cancel_btn)
                else:
                    locked_label = QLabel("🔒 قفل شده")
                    locked_label.setStyleSheet("color: #6c757d; font-weight: bold;")
                    locked_label.setAlignment(Qt.AlignCenter)
                    btn_layout.addWidget(locked_label)

                delete_btn = QPushButton("🗑️ حذف")
                delete_btn.setStyleSheet("""
                    QPushButton { background-color: #6c757d; color: white; padding: 6px 12px; border-radius: 5px; font-weight: bold; }
                    QPushButton:hover { background-color: #5a6268; }
                """)
                delete_btn.setCursor(Qt.PointingHandCursor)
                delete_btn.clicked.connect(lambda _, r=row: self.delete_appointment(r))
                btn_layout.addWidget(delete_btn)

                self.appointments_table.setCellWidget(row, 7, widget)
        except Exception as e:
            QMessageBox.critical(self, "خطا", f"خطا در بارگذاری نوبت‌ها: {str(e)}")

    def filter_appointments(self):
        try:
            filters = {}
            jalali_date = self.filter_date.getJalaliDate()
            gregorian_date = jalali_date.togregorian()
            if self.filter_date.date() != QDate.currentDate():
                filters['date'] = gregorian_date.strftime("%Y-%m-%d")
            if self.filter_status.currentData():
                filters['status'] = self.filter_status.currentData()
            if self.all_search_field.text():
                filters['search'] = self.all_search_field.text()
            self.load_appointments(filters if filters else None)
        except Exception as e:
            QMessageBox.critical(self, "خطا", f"خطا در فیلتر نوبت‌ها: {str(e)}")

    def update_appointment_status(self, row, status):
        try:
            appointment_id = self.appointments_table.item(row, 0).data(Qt.UserRole)
            self.main_app.db_cursor.execute("SELECT status FROM appointments WHERE id = ?", (appointment_id,))
            result = self.main_app.db_cursor.fetchone()
            if result and result[0] != 'scheduled':
                QMessageBox.warning(self, "خطا", "وضعیت این نوبت قبلاً نهایی شده و قابل تغییر نیست")
                return
            self.main_app.db_cursor.execute("UPDATE appointments SET status = ? WHERE id = ?", (status, appointment_id))
            self.main_app.db_conn.commit()
            QMessageBox.information(self, "موفقیت", "وضعیت نوبت با موفقیت تغییر کرد")
            self.load_appointments()
        except Exception as e:
            QMessageBox.critical(self, "خطا", f"خطا در تغییر وضعیت نوبت: {str(e)}")

    def delete_appointment(self, row):
        try:
            appointment_id = self.appointments_table.item(row, 0).data(Qt.UserRole)
            reply = QMessageBox.question(
                self, "حذف نوبت", "آیا از حذف این نوبت مطمئن هستید؟",
                QMessageBox.Yes | QMessageBox.No
            )
            if reply == QMessageBox.Yes:
                self.main_app.db_cursor.execute("DELETE FROM appointments WHERE id = ?", (appointment_id,))
                self.main_app.db_conn.commit()
                self.load_appointments()
                QMessageBox.information(self, "موفقیت", "نوبت با موفقیت حذف شد")
        except Exception as e:
            QMessageBox.critical(self, "خطا", f"خطا در حذف نوبت: {str(e)}")

    def search_all_patient_appointments(self):
        try:
            search_term = self.patient_tab_search.text()
            if not search_term:
                QMessageBox.warning(self, "خطا", "لطفاً عبارت جستجو را وارد کنید")
                return

            self.main_app.db_cursor.execute('''
                SELECT patient_id, first_name, last_name FROM patients
                WHERE patient_id LIKE ? OR first_name LIKE ? OR last_name LIKE ?
            ''', (f'%{search_term}%', f'%{search_term}%', f'%{search_term}%'))
            patients = self.main_app.db_cursor.fetchall()
            if not patients:
                QMessageBox.information(self, "یافت نشد", "بیماری با مشخصات وارد شده یافت نشد")
                return

            patient = patients[0]
            self.main_app.db_cursor.execute('''
                SELECT appointment_date, appointment_time, patient_name, description, status, patient_id, doctor_name
                FROM appointments WHERE patient_id = ?
                ORDER BY appointment_date DESC, appointment_time DESC
            ''', (patient[0],))
            appointments = self.main_app.db_cursor.fetchall()
            self.patient_info_label.setText(
                f"بیمار: {patient[1]} {patient[2]} - شماره پرونده: {patient[0]} - تعداد نوبت‌ها: {len(appointments)}"
            )
            self.patient_appointments_table.setRowCount(len(appointments))

            for row, appt in enumerate(appointments):
                try:
                    year, month, day = map(int, appt[0].split('-'))
                    jd = jdatetime.date.fromgregorian(year=year, month=month, day=day)
                    date_str = f"{jd.year}/{jd.month:02d}/{jd.day:02d}"
                except:
                    date_str = "نامعتبر"

                date_item = QTableWidgetItem(date_str)
                date_item.setTextAlignment(Qt.AlignCenter)
                self.patient_appointments_table.setItem(row, 0, date_item)

                time_item = QTableWidgetItem(self._format_time_ampm(appt[1]))
                time_item.setTextAlignment(Qt.AlignCenter)
                self.patient_appointments_table.setItem(row, 1, time_item)

                doctor_item = QTableWidgetItem(appt[6] if appt[6] else "—")
                doctor_item.setTextAlignment(Qt.AlignCenter)
                doctor_item.setForeground(QColor("#1e3c72"))
                doctor_item.setFont(make_font(FONT_SIZE_NORMAL, True))
                self.patient_appointments_table.setItem(row, 2, doctor_item)

                name_item = QTableWidgetItem(appt[2])
                name_item.setTextAlignment(Qt.AlignCenter)
                name_item.setFont(make_font(FONT_SIZE_NORMAL, True))
                self.patient_appointments_table.setItem(row, 3, name_item)

                desc_item = QTableWidgetItem(appt[3] if appt[3] else "")
                self.patient_appointments_table.setItem(row, 4, desc_item)

                status_item = QTableWidgetItem(self._get_status_text(appt[4]))
                status_item.setTextAlignment(Qt.AlignCenter)
                status_item.setForeground(QColor(self._get_status_color(appt[4])))
                status_item.setFont(make_font(FONT_SIZE_SMALL + 1, True))
                self.patient_appointments_table.setItem(row, 5, status_item)

                pid_item = QTableWidgetItem(appt[5])
                pid_item.setTextAlignment(Qt.AlignCenter)
                self.patient_appointments_table.setItem(row, 6, pid_item)

            self.patient_tab_search.clear()
        except Exception as e:
            QMessageBox.critical(self, "خطا", f"خطا در جستجوی نوبت‌های بیمار: {str(e)}")


# ============================================================
# صفحه حسابداری - همه تب‌ها با اسکرول
# ============================================================
class AccountingPage(QWidget):
    def __init__(self, main_app):
        super().__init__()
        self.main_app = main_app
        self.selected_accounting_id = None
        self.setFont(make_font(FONT_SIZE_NORMAL))
        self.init_ui()

    def init_ui(self):
        try:
            layout = QVBoxLayout()
            layout.setContentsMargins(20, 20, 20, 20)

            title = QLabel("سیستم حسابداری")
            title.setFont(make_font(FONT_SIZE_LARGE, True))
            title.setStyleSheet("color: #1e3c72; margin-bottom: 20px;")
            layout.addWidget(title, alignment=Qt.AlignCenter)

            stats_layout = QHBoxLayout()
            self.total_income_card = self.create_stat_card("کل درآمد", "0 تومان", "#4e73df", "💵")
            stats_layout.addWidget(self.total_income_card)
            self.total_paid_card = self.create_stat_card("کل پرداخت‌شده", "0 تومان", "#1cc88a", "✅")
            stats_layout.addWidget(self.total_paid_card)
            self.total_remaining_card = self.create_stat_card("مانده بدهی", "0 تومان", "#e74a3b", "⏳")
            stats_layout.addWidget(self.total_remaining_card)
            layout.addLayout(stats_layout)

            tab_widget = QTabWidget()
            tab_widget.setStyleSheet("""
                QTabWidget::pane { border: 1px solid #d0d0d0; border-radius: 8px; background-color: white; }
                QTabBar::tab {
                    background: #f8f9fc; border: 1px solid #d0d0d0; padding: 10px 20px;
                    margin-right: 2px; border-top-left-radius: 8px; border-top-right-radius: 8px;
                }
                QTabBar::tab:selected { background: #4e73df; color: white; border-bottom: 2px solid #4e73df; }
            """)

            new_account_tab = QWidget()
            self.setup_new_account_tab(new_account_tab)
            tab_widget.addTab(new_account_tab, "💾 ثبت حساب جدید")

            accounts_list_tab = QWidget()
            self.setup_accounts_list_tab(accounts_list_tab)
            tab_widget.addTab(accounts_list_tab, "📋 لیست حساب‌ها")

            payments_list_tab = QWidget()
            self.setup_payments_list_tab(payments_list_tab)
            tab_widget.addTab(payments_list_tab, "💰 تاریخچه پرداخت‌ها")

            layout.addWidget(tab_widget)
            self.setLayout(layout)

            self.refresh_stats()
        except Exception as e:
            QMessageBox.critical(self, "خطا", f"خطا در ایجاد صفحه حسابداری: {str(e)}")

    def create_stat_card(self, title, value, color, icon):
        card = QFrame()
        card.setStyleSheet(f"""
            background-color: white; border-radius: 10px;
            border-left: 5px solid {color}; padding: 15px;
        """)
        card.setMinimumHeight(110)
        card_layout = QHBoxLayout(card)
        content_layout = QVBoxLayout()

        title_label = QLabel(title)
        title_label.setFont(make_font(FONT_SIZE_NORMAL))
        title_label.setStyleSheet("color: #5a5c69;")

        value_label = QLabel(value)
        value_label.setFont(make_font(FONT_SIZE_MEDIUM + 1, True))
        value_label.setStyleSheet("color: #1e3c72;")

        content_layout.addWidget(title_label)
        content_layout.addWidget(value_label)
        card_layout.addLayout(content_layout)

        icon_label = QLabel(icon)
        icon_label.setFont(QFont("Arial", 24))
        icon_label.setStyleSheet("color: #5a5c69;")
        card_layout.addWidget(icon_label)

        card._value_label = value_label
        return card

    def refresh_stats(self):
        try:
            self.main_app.db_cursor.execute("SELECT COALESCE(SUM(total_amount), 0) FROM accounting")
            total_income = self.main_app.db_cursor.fetchone()[0] or 0
            self.main_app.db_cursor.execute("SELECT COALESCE(SUM(paid_amount), 0) FROM accounting")
            total_paid = self.main_app.db_cursor.fetchone()[0] or 0
            self.main_app.db_cursor.execute("SELECT COALESCE(SUM(remaining_amount), 0) FROM accounting")
            total_remaining = self.main_app.db_cursor.fetchone()[0] or 0

            self.total_income_card._value_label.setText(f"{int(total_income):,} تومان")
            self.total_paid_card._value_label.setText(f"{int(total_paid):,} تومان")
            self.total_remaining_card._value_label.setText(f"{int(total_remaining):,} تومان")
        except Exception as e:
            print(f"Error refreshing stats: {e}")

    def setup_new_account_tab(self, tab):
        try:
            outer_layout = QVBoxLayout(tab)
            outer_layout.setContentsMargins(0, 0, 0, 0)

            scroll_area = QScrollArea()
            scroll_area.setWidgetResizable(True)
            scroll_area.setStyleSheet("border: none;")

            content_widget = QWidget()
            content_widget.setStyleSheet("background-color: transparent;")
            layout = QVBoxLayout(content_widget)
            layout.setContentsMargins(20, 20, 20, 20)

            form_frame = QFrame()
            form_frame.setStyleSheet("background-color: white; border-radius: 15px; padding: 25px;")
            form_layout = QFormLayout(form_frame)
            form_layout.setLabelAlignment(Qt.AlignRight)
            form_layout.setVerticalSpacing(15)

            self.account_patient_search = QLineEdit()
            self.account_patient_search.setPlaceholderText("جستجوی بیمار بر اساس نام یا شماره پرونده...")
            self.account_patient_search.setStyleSheet("padding: 10px; border-radius: 8px; border: 1px solid #d0d0d0;")
            self.account_patient_search.setMinimumHeight(45)
            self.account_patient_search.returnPressed.connect(self.search_patient_for_account)

            self.account_search_btn = QPushButton("🔍 جستجو")
            self.account_search_btn.setStyleSheet("""
                QPushButton { background-color: #1e3c72; color: white; padding: 10px 20px; border-radius: 8px; font-weight: bold; }
                QPushButton:hover { background-color: #2a5298; }
            """)
            self.account_search_btn.setCursor(Qt.PointingHandCursor)
            self.account_search_btn.clicked.connect(self.search_patient_for_account)
            self.account_search_btn.setMinimumHeight(45)

            self.account_patient_info = QLabel("هیچ بیماری انتخاب نشده")
            self.account_patient_info.setStyleSheet("""
                padding: 12px 15px; border-radius: 8px; border: 2px solid #d0d0d0;
                background-color: #f8f9fc; font-size: 15px;
                font-weight: bold; color: #1e3c72; min-height: 45px;
            """)
            self.account_patient_info.setMinimumHeight(50)
            self.account_patient_info.setWordWrap(True)

            self.total_amount_spin = QDoubleSpinBox()
            self.total_amount_spin.setMaximum(999999999)
            self.total_amount_spin.setDecimals(0)
            self.total_amount_spin.setGroupSeparatorShown(True)
            self.total_amount_spin.setStyleSheet("""
                QDoubleSpinBox { padding: 10px 15px; border-radius: 8px; border: 2px solid #d0d0d0; font-size: 16px; font-weight: bold; min-height: 45px; }
            """)
            self.total_amount_spin.setMinimumHeight(50)
            self.total_amount_spin.setSuffix(" تومان")

            self.paid_amount_spin = QDoubleSpinBox()
            self.paid_amount_spin.setMaximum(999999999)
            self.paid_amount_spin.setDecimals(0)
            self.paid_amount_spin.setGroupSeparatorShown(True)
            self.paid_amount_spin.setStyleSheet("""
                QDoubleSpinBox { padding: 10px 15px; border-radius: 8px; border: 2px solid #d0d0d0; font-size: 16px; font-weight: bold; min-height: 45px; }
            """)
            self.paid_amount_spin.setMinimumHeight(50)
            self.paid_amount_spin.setSuffix(" تومان")

            self.payment_type_combo = QComboBox()
            self.payment_type_combo.addItems(["پرداخت یکجا", "پرداخت اقساطی"])
            self.payment_type_combo.setStyleSheet("""
                QComboBox { padding: 10px 15px; border-radius: 8px; border: 2px solid #d0d0d0; font-size: 15px; font-weight: bold; min-height: 45px; }
            """)
            self.payment_type_combo.setMinimumHeight(50)

            self.account_date = JalaliDateEdit()

            self.account_description = QTextEdit()
            self.account_description.setPlaceholderText("توضیحات حساب...")
            self.account_description.setStyleSheet("padding: 8px; border-radius: 8px; border: 1px solid #d0d0d0; min-height: 80px;")

            form_layout.addRow("جستجوی بیمار:", self.account_patient_search)
            form_layout.addRow("", self.account_search_btn)
            form_layout.addRow("بیمار انتخاب شده:", self.account_patient_info)
            form_layout.addRow("مبلغ کل:", self.total_amount_spin)
            form_layout.addRow("مبلغ پرداختی اولیه:", self.paid_amount_spin)
            form_layout.addRow("نوع پرداخت:", self.payment_type_combo)
            form_layout.addRow("تاریخ:", self.account_date)
            form_layout.addRow("توضیحات:", self.account_description)

            self.save_account_btn = QPushButton("💾 ثبت حساب")
            self.save_account_btn.setStyleSheet("""
                QPushButton { background-color: #1cc88a; color: white; padding: 14px 25px; border-radius: 8px; font-weight: bold; font-size: 16px; }
                QPushButton:hover { background-color: #17a673; }
            """)
            self.save_account_btn.setCursor(Qt.PointingHandCursor)
            self.save_account_btn.setMinimumHeight(55)
            self.save_account_btn.clicked.connect(self.save_accounting)
            form_layout.addRow(self.save_account_btn)

            layout.addWidget(form_frame)
            layout.addStretch()

            scroll_area.setWidget(content_widget)
            outer_layout.addWidget(scroll_area)
        except Exception as e:
            QMessageBox.critical(self, "خطا", f"خطا در ایجاد تب ثبت حساب: {str(e)}")

    def setup_accounts_list_tab(self, tab):
        try:
            outer_layout = QVBoxLayout(tab)
            outer_layout.setContentsMargins(0, 0, 0, 0)

            scroll_area = QScrollArea()
            scroll_area.setWidgetResizable(True)
            scroll_area.setStyleSheet("border: none;")

            content_widget = QWidget()
            content_widget.setStyleSheet("background-color: transparent;")
            layout = QVBoxLayout(content_widget)
            layout.setContentsMargins(20, 20, 20, 20)

            filter_layout = QHBoxLayout()
            self.account_search_field = QLineEdit()
            self.account_search_field.setPlaceholderText("جستجوی بیمار...")
            self.account_search_field.setStyleSheet("padding: 8px; border-radius: 8px; border: 1px solid #d0d0d0;")
            self.account_search_field.returnPressed.connect(self.load_accounts)

            self.account_filter_btn = QPushButton("🔍 جستجو")
            self.account_filter_btn.setStyleSheet("""
                QPushButton { background-color: #1e3c72; color: white; padding: 8px 15px; border-radius: 5px; }
                QPushButton:hover { background-color: #2a5298; }
            """)
            self.account_filter_btn.setCursor(Qt.PointingHandCursor)
            self.account_filter_btn.clicked.connect(self.load_accounts)

            self.account_refresh_btn = QPushButton("🔄 بازخوانی")
            self.account_refresh_btn.setStyleSheet("""
                QPushButton { background-color: #36b9cc; color: white; padding: 8px 15px; border-radius: 5px; }
                QPushButton:hover { background-color: #2c9faf; }
            """)
            self.account_refresh_btn.setCursor(Qt.PointingHandCursor)
            self.account_refresh_btn.clicked.connect(self.load_accounts)

            filter_layout.addWidget(QLabel("جستجو:"))
            filter_layout.addWidget(self.account_search_field)
            filter_layout.addWidget(self.account_filter_btn)
            filter_layout.addWidget(self.account_refresh_btn)
            filter_layout.addStretch()
            layout.addLayout(filter_layout)

            self.accounts_table = QTableWidget()
            self.accounts_table.setStyleSheet("""
                QTableWidget { background-color: white; border-radius: 10px; padding: 10px; alternate-background-color: #f8f9fc; selection-background-color: #e6f0ff; selection-color: #1e3c72; gridline-color: #e3e6f0; }
                QHeaderView::section { background-color: #4e73df; color: white; padding: 10px; font-weight: bold; }
            """)
            self.accounts_table.setColumnCount(9)
            self.accounts_table.setHorizontalHeaderLabels([
                "شماره پرونده", "نام بیمار", "مبلغ کل", "پرداختی", "مانده", "نوع پرداخت", "تاریخ", "توضیحات", "عملیات"
            ])
            self.accounts_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
            self.accounts_table.setAlternatingRowColors(True)
            self.accounts_table.verticalHeader().setVisible(False)
            self.accounts_table.verticalHeader().setDefaultSectionSize(65)
            self.accounts_table.setMinimumHeight(450)

            self.load_accounts()
            layout.addWidget(self.accounts_table)
            layout.addStretch()

            scroll_area.setWidget(content_widget)
            outer_layout.addWidget(scroll_area)
        except Exception as e:
            QMessageBox.critical(self, "خطا", f"خطا در ایجاد تب لیست حساب‌ها: {str(e)}")

    def setup_payments_list_tab(self, tab):
        try:
            outer_layout = QVBoxLayout(tab)
            outer_layout.setContentsMargins(0, 0, 0, 0)

            scroll_area = QScrollArea()
            scroll_area.setWidgetResizable(True)
            scroll_area.setStyleSheet("border: none;")

            content_widget = QWidget()
            content_widget.setStyleSheet("background-color: transparent;")
            layout = QVBoxLayout(content_widget)
            layout.setContentsMargins(20, 20, 20, 20)

            filter_layout = QHBoxLayout()
            self.payment_search_field = QLineEdit()
            self.payment_search_field.setPlaceholderText("جستجوی بیمار...")
            self.payment_search_field.setStyleSheet("padding: 8px; border-radius: 8px; border: 1px solid #d0d0d0;")
            self.payment_search_field.returnPressed.connect(self.load_payments)

            self.payment_filter_btn = QPushButton("🔍 جستجو")
            self.payment_filter_btn.setStyleSheet("""
                QPushButton { background-color: #1e3c72; color: white; padding: 8px 15px; border-radius: 5px; }
                QPushButton:hover { background-color: #2a5298; }
            """)
            self.payment_filter_btn.setCursor(Qt.PointingHandCursor)
            self.payment_filter_btn.clicked.connect(self.load_payments)

            self.payment_refresh_btn = QPushButton("🔄 بازخوانی")
            self.payment_refresh_btn.setStyleSheet("""
                QPushButton { background-color: #36b9cc; color: white; padding: 8px 15px; border-radius: 5px; }
                QPushButton:hover { background-color: #2c9faf; }
            """)
            self.payment_refresh_btn.setCursor(Qt.PointingHandCursor)
            self.payment_refresh_btn.clicked.connect(self.load_payments)

            filter_layout.addWidget(QLabel("جستجو:"))
            filter_layout.addWidget(self.payment_search_field)
            filter_layout.addWidget(self.payment_filter_btn)
            filter_layout.addWidget(self.payment_refresh_btn)
            filter_layout.addStretch()
            layout.addLayout(filter_layout)

            self.payments_table = QTableWidget()
            self.payments_table.setStyleSheet("""
                QTableWidget { background-color: white; border-radius: 10px; padding: 10px; alternate-background-color: #f8f9fc; selection-background-color: #e6f0ff; selection-color: #1e3c72; gridline-color: #e3e6f0; }
                QHeaderView::section { background-color: #1cc88a; color: white; padding: 10px; font-weight: bold; }
            """)
            self.payments_table.setColumnCount(7)
            self.payments_table.setHorizontalHeaderLabels([
                "شماره پرونده", "نام بیمار", "تاریخ پرداخت", "مبلغ", "مرحله", "نوع پرداخت", "توضیحات"
            ])
            self.payments_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
            self.payments_table.setAlternatingRowColors(True)
            self.payments_table.verticalHeader().setVisible(False)
            self.payments_table.verticalHeader().setDefaultSectionSize(55)
            self.payments_table.setMinimumHeight(450)

            self.load_payments()
            layout.addWidget(self.payments_table)
            layout.addStretch()

            scroll_area.setWidget(content_widget)
            outer_layout.addWidget(scroll_area)
        except Exception as e:
            QMessageBox.critical(self, "خطا", f"خطا در ایجاد تب لیست پرداخت‌ها: {str(e)}")

    def search_patient_for_account(self):
        try:
            search_term = self.account_patient_search.text()
            if not search_term:
                QMessageBox.warning(self, "خطا", "لطفاً عبارت جستجو را وارد کنید")
                return

            self.main_app.db_cursor.execute('''
                SELECT patient_id, first_name, last_name FROM patients
                WHERE patient_id LIKE ? OR first_name LIKE ? OR last_name LIKE ?
            ''', (f'%{search_term}%', f'%{search_term}%', f'%{search_term}%'))
            patients = self.main_app.db_cursor.fetchall()
            if not patients:
                QMessageBox.information(self, "یافت نشد", "بیماری با مشخصات وارد شده یافت نشد")
                return

            patient = patients[0]
            self.selected_account_patient_id = patient[0]
            self.selected_account_patient_name = f"{patient[1]} {patient[2]}"
            self.account_patient_info.setText(f"بیمار: {self.selected_account_patient_name} - شماره پرونده: {self.selected_account_patient_id}")
            self.account_patient_search.clear()
        except Exception as e:
            QMessageBox.critical(self, "خطا", f"خطا در جستجوی بیمار: {str(e)}")

    def save_accounting(self):
        try:
            if not hasattr(self, 'selected_account_patient_id'):
                QMessageBox.warning(self, "خطا", "لطفاً ابتدا یک بیمار را انتخاب کنید")
                return

            total_amount = self.total_amount_spin.value()
            paid_amount = self.paid_amount_spin.value()
            payment_type = self.payment_type_combo.currentText()
            description = self.account_description.toPlainText()

            if total_amount <= 0:
                QMessageBox.warning(self, "خطا", "لطفاً مبلغ کل را وارد کنید")
                return

            if paid_amount > total_amount:
                QMessageBox.warning(self, "خطا", "مبلغ پرداختی نمی‌تواند بیشتر از مبلغ کل باشد")
                return

            remaining_amount = total_amount - paid_amount

            jalali_date = self.account_date.getJalaliDate()
            gregorian_date = jalali_date.togregorian()
            transaction_date = gregorian_date.strftime("%Y-%m-%d")

            self.main_app.db_cursor.execute('''
                INSERT INTO accounting (
                    patient_id, full_name, total_amount, paid_amount, remaining_amount,
                    transaction_date, description, payment_type, payment_count
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                self.selected_account_patient_id, self.selected_account_patient_name,
                total_amount, paid_amount, remaining_amount,
                transaction_date, description, payment_type, 1 if paid_amount > 0 else 0
            ))
            self.main_app.db_conn.commit()

            if paid_amount > 0:
                self.main_app.db_cursor.execute('''
                    INSERT INTO payment_records (
                        patient_id, full_name, payment_date, amount, payment_stage, payment_type, description
                    ) VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (
                    self.selected_account_patient_id, self.selected_account_patient_name,
                    transaction_date, paid_amount, 1, payment_type, description
                ))
                self.main_app.db_conn.commit()

            QMessageBox.information(self, "موفقیت", "حساب با موفقیت ثبت شد")
            self.clear_account_form()
            self.load_accounts()
            self.load_payments()
            self.refresh_stats()
        except Exception as e:
            QMessageBox.critical(self, "خطا", f"خطا در ثبت حساب: {str(e)}")

    def clear_account_form(self):
        try:
            self.account_patient_search.clear()
            self.account_patient_info.setText("هیچ بیماری انتخاب نشده")
            self.total_amount_spin.setValue(0)
            self.paid_amount_spin.setValue(0)
            self.payment_type_combo.setCurrentIndex(0)
            self.account_description.clear()
            today = jdatetime.date.today()
            self.account_date.setJalaliDate(today.year, today.month, today.day)
            if hasattr(self, 'selected_account_patient_id'):
                del self.selected_account_patient_id
        except Exception as e:
            QMessageBox.critical(self, "خطا", f"خطا در پاک کردن فرم: {str(e)}")

    def load_accounts(self):
        try:
            search = self.account_search_field.text().strip()
            query = '''
                SELECT id, patient_id, full_name, total_amount, paid_amount, remaining_amount,
                       payment_type, transaction_date, description
                FROM accounting WHERE 1=1
            '''
            params = []
            if search:
                query += " AND (patient_id LIKE ? OR full_name LIKE ?)"
                params.extend([f'%{search}%', f'%{search}%'])
            query += " ORDER BY id DESC"

            self.main_app.db_cursor.execute(query, params)
            records = self.main_app.db_cursor.fetchall()
            self.accounts_table.setRowCount(len(records))

            for row, rec in enumerate(records):
                try:
                    year, month, day = map(int, rec[7].split('-'))
                    jd = jdatetime.date.fromgregorian(year=year, month=month, day=day)
                    date_str = f"{jd.year}/{jd.month:02d}/{jd.day:02d}"
                except:
                    date_str = "نامعتبر"

                pid_item = QTableWidgetItem(str(rec[1]))
                pid_item.setData(Qt.UserRole, rec[0])
                pid_item.setTextAlignment(Qt.AlignCenter)
                self.accounts_table.setItem(row, 0, pid_item)

                name_item = QTableWidgetItem(rec[2])
                name_item.setTextAlignment(Qt.AlignCenter)
                name_item.setFont(make_font(FONT_SIZE_NORMAL, True))
                self.accounts_table.setItem(row, 1, name_item)

                total_item = QTableWidgetItem(f"{int(rec[3]):,}")
                total_item.setTextAlignment(Qt.AlignCenter)
                total_item.setForeground(QColor("#1e3c72"))
                total_item.setFont(make_font(FONT_SIZE_SMALL + 1, True))
                self.accounts_table.setItem(row, 2, total_item)

                paid_item = QTableWidgetItem(f"{int(rec[4]):,}")
                paid_item.setTextAlignment(Qt.AlignCenter)
                paid_item.setForeground(QColor("#1cc88a"))
                paid_item.setFont(make_font(FONT_SIZE_SMALL + 1, True))
                self.accounts_table.setItem(row, 3, paid_item)

                remaining_item = QTableWidgetItem(f"{int(rec[5]):,}")
                remaining_item.setTextAlignment(Qt.AlignCenter)
                remaining_item.setForeground(QColor("#e74a3b") if rec[5] > 0 else QColor("#1cc88a"))
                remaining_item.setFont(make_font(FONT_SIZE_SMALL + 1, True))
                self.accounts_table.setItem(row, 4, remaining_item)

                type_item = QTableWidgetItem(rec[6] if rec[6] else "پرداخت یکجا")
                type_item.setTextAlignment(Qt.AlignCenter)
                self.accounts_table.setItem(row, 5, type_item)

                date_item = QTableWidgetItem(date_str)
                date_item.setTextAlignment(Qt.AlignCenter)
                self.accounts_table.setItem(row, 6, date_item)

                desc_item = QTableWidgetItem(rec[8] if rec[8] else "")
                self.accounts_table.setItem(row, 7, desc_item)

                add_payment_btn = QPushButton("💰 پرداخت")
                add_payment_btn.setStyleSheet("""
                    QPushButton { background-color: #1cc88a; color: white; padding: 5px 10px; border-radius: 5px; font-weight: bold; }
                    QPushButton:hover { background-color: #17a673; }
                """)
                add_payment_btn.setCursor(Qt.PointingHandCursor)
                add_payment_btn.clicked.connect(lambda _, aid=rec[0]: self.add_payment_dialog(aid))

                delete_btn = QPushButton("🗑️ حذف")
                delete_btn.setStyleSheet("""
                    QPushButton { background-color: #e74a3b; color: white; padding: 5px 10px; border-radius: 5px; font-weight: bold; }
                    QPushButton:hover { background-color: #d52a1b; }
                """)
                delete_btn.setCursor(Qt.PointingHandCursor)
                delete_btn.clicked.connect(lambda _, aid=rec[0]: self.delete_account(aid))

                widget = QWidget()
                btn_layout = QHBoxLayout(widget)
                btn_layout.addWidget(add_payment_btn)
                btn_layout.addWidget(delete_btn)
                btn_layout.setContentsMargins(0, 0, 0, 0)
                self.accounts_table.setCellWidget(row, 8, widget)
        except Exception as e:
            QMessageBox.critical(self, "خطا", f"خطا در بارگذاری حساب‌ها: {str(e)}")

    def load_payments(self):
        try:
            search = self.payment_search_field.text().strip()
            query = '''
                SELECT id, patient_id, full_name, payment_date, amount, payment_stage, payment_type, description
                FROM payment_records WHERE 1=1
            '''
            params = []
            if search:
                query += " AND (patient_id LIKE ? OR full_name LIKE ?)"
                params.extend([f'%{search}%', f'%{search}%'])
            query += " ORDER BY id DESC"

            self.main_app.db_cursor.execute(query, params)
            records = self.main_app.db_cursor.fetchall()
            self.payments_table.setRowCount(len(records))

            for row, rec in enumerate(records):
                try:
                    year, month, day = map(int, rec[3].split('-'))
                    jd = jdatetime.date.fromgregorian(year=year, month=month, day=day)
                    date_str = f"{jd.year}/{jd.month:02d}/{jd.day:02d}"
                except:
                    date_str = "نامعتبر"

                pid_item = QTableWidgetItem(str(rec[1]))
                pid_item.setTextAlignment(Qt.AlignCenter)
                self.payments_table.setItem(row, 0, pid_item)

                name_item = QTableWidgetItem(rec[2])
                name_item.setTextAlignment(Qt.AlignCenter)
                name_item.setFont(make_font(FONT_SIZE_NORMAL, True))
                self.payments_table.setItem(row, 1, name_item)

                date_item = QTableWidgetItem(date_str)
                date_item.setTextAlignment(Qt.AlignCenter)
                self.payments_table.setItem(row, 2, date_item)

                amount_item = QTableWidgetItem(f"{int(rec[4]):,} تومان")
                amount_item.setTextAlignment(Qt.AlignCenter)
                amount_item.setForeground(QColor("#1cc88a"))
                amount_item.setFont(make_font(FONT_SIZE_NORMAL, True))
                self.payments_table.setItem(row, 3, amount_item)

                stage_item = QTableWidgetItem(f"مرحله {rec[5]}")
                stage_item.setTextAlignment(Qt.AlignCenter)
                self.payments_table.setItem(row, 4, stage_item)

                type_item = QTableWidgetItem(rec[6] if rec[6] else "—")
                type_item.setTextAlignment(Qt.AlignCenter)
                self.payments_table.setItem(row, 5, type_item)

                desc_item = QTableWidgetItem(rec[7] if rec[7] else "")
                self.payments_table.setItem(row, 6, desc_item)
        except Exception as e:
            QMessageBox.critical(self, "خطا", f"خطا در بارگذاری پرداخت‌ها: {str(e)}")

    def add_payment_dialog(self, account_id):
        try:
            self.main_app.db_cursor.execute(
                "SELECT patient_id, full_name, remaining_amount, payment_count, payment_type FROM accounting WHERE id = ?",
                (account_id,)
            )
            rec = self.main_app.db_cursor.fetchone()
            if not rec:
                QMessageBox.warning(self, "خطا", "رکورد حسابداری یافت نشد")
                return

            if rec[2] <= 0:
                QMessageBox.information(self, "تکمیل شده", "این حساب قبلاً تسویه شده است")
                return

            dialog = QDialog(self)
            dialog.setWindowTitle(f"افزودن پرداخت - {rec[1]}")
            dialog.setMinimumWidth(500)
            dialog.setLayoutDirection(Qt.RightToLeft)
            dialog.setFont(make_font(FONT_SIZE_NORMAL))

            dlg_layout = QVBoxLayout(dialog)
            dlg_layout.setSpacing(15)

            info_label = QLabel(f"بیمار: {rec[1]}\nمانده بدهی: {int(rec[2]):,} تومان")
            info_label.setFont(make_font(FONT_SIZE_MEDIUM, True))
            info_label.setStyleSheet("color: #1e3c72; padding: 10px; background-color: #f8f9fc; border-radius: 8px;")
            dlg_layout.addWidget(info_label)

            form_layout = QFormLayout()
            amount_spin = QDoubleSpinBox()
            amount_spin.setMaximum(rec[2])
            amount_spin.setDecimals(0)
            amount_spin.setGroupSeparatorShown(True)
            amount_spin.setSuffix(" تومان")
            amount_spin.setStyleSheet("padding: 10px; font-weight: bold;")
            amount_spin.setMinimumHeight(45)
            amount_spin.setValue(rec[2])

            pay_date = JalaliDateEdit()
            desc_edit = QTextEdit()
            desc_edit.setPlaceholderText("توضیحات پرداخت...")
            desc_edit.setMaximumHeight(80)

            form_layout.addRow("مبلغ پرداخت:", amount_spin)
            form_layout.addRow("تاریخ پرداخت:", pay_date)
            form_layout.addRow("توضیحات:", desc_edit)
            dlg_layout.addLayout(form_layout)

            btn_box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
            btn_box.button(QDialogButtonBox.Ok).setText("💾 ثبت پرداخت")
            btn_box.button(QDialogButtonBox.Cancel).setText("انصراف")
            btn_box.accepted.connect(dialog.accept)
            btn_box.rejected.connect(dialog.reject)
            dlg_layout.addWidget(btn_box)

            if dialog.exec_() == QDialog.Accepted:
                amount = amount_spin.value()
                if amount <= 0:
                    QMessageBox.warning(self, "خطا", "مبلغ پرداخت باید بیشتر از صفر باشد")
                    return

                jalali_date = pay_date.getJalaliDate()
                gregorian = jalali_date.togregorian()
                payment_date = gregorian.strftime("%Y-%m-%d")
                payment_stage = (rec[3] or 0) + 1
                payment_type = rec[4] if rec[4] else "پرداخت اقساطی"
                description = desc_edit.toPlainText()

                self.main_app.db_cursor.execute('''
                    INSERT INTO payment_records (
                        patient_id, full_name, payment_date, amount, payment_stage, payment_type, description
                    ) VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (rec[0], rec[1], payment_date, amount, payment_stage, payment_type, description))

                new_paid = (self.main_app.db_cursor.execute(
                    "SELECT COALESCE(SUM(amount), 0) FROM payment_records WHERE patient_id = ?",
                    (rec[0],)
                ).fetchone()[0] or 0)

                self.main_app.db_cursor.execute(
                    "SELECT total_amount FROM accounting WHERE id = ?", (account_id,)
                )
                total = self.main_app.db_cursor.fetchone()[0]
                new_remaining = total - new_paid

                self.main_app.db_cursor.execute('''
                    UPDATE accounting SET paid_amount = ?, remaining_amount = ?, payment_count = ?
                    WHERE id = ?
                ''', (new_paid, new_remaining, payment_stage, account_id))
                self.main_app.db_conn.commit()

                QMessageBox.information(self, "موفقیت", f"پرداخت {int(amount):,} تومان با موفقیت ثبت شد")
                self.load_accounts()
                self.load_payments()
                self.refresh_stats()
        except Exception as e:
            QMessageBox.critical(self, "خطا", f"خطا در افزودن پرداخت: {str(e)}")

    def delete_account(self, account_id):
        try:
            reply = QMessageBox.question(
                self, "حذف حساب",
                "آیا از حذف این حساب مطمئن هستید؟\nتوجه: پرداخت‌های مرتبط حذف نمی‌شوند.",
                QMessageBox.Yes | QMessageBox.No
            )
            if reply == QMessageBox.Yes:
                self.main_app.db_cursor.execute("DELETE FROM accounting WHERE id = ?", (account_id,))
                self.main_app.db_conn.commit()
                QMessageBox.information(self, "موفقیت", "حساب با موفقیت حذف شد")
                self.load_accounts()
                self.refresh_stats()
        except Exception as e:
            QMessageBox.critical(self, "خطا", f"خطا در حذف حساب: {str(e)}")


# ============================================================
# Entry point
# ============================================================
if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setLayoutDirection(Qt.RightToLeft)
    app.setFont(make_font(FONT_SIZE_NORMAL))
    login_window = LoginWindow()
    login_window.show()
    sys.exit(app.exec_())