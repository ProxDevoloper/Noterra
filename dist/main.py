import sys
import sqlite3
import threading
import time
import webbrowser
from datetime import datetime
from plyer import notification

from PySide6.QtWidgets import (
    QApplication, QWidget, QPushButton, QCalendarWidget, QDateTimeEdit,
    QComboBox, QFrame, QTimeEdit, QLineEdit,QTextEdit,QScrollArea,QMessageBox,QLayout,QVBoxLayout,QTextBrowser,
    QGridLayout,QLabel,QStackedWidget,QHBoxLayout,QSpacerItem,QSizePolicy,
)
from PySide6.QtUiTools import QUiLoader
from PySide6.QtCore import QFile, QPropertyAnimation, QEasingCurve, QDate, QDateTime, QTimer
from note_card import NoteCard
from note_card2 import MiniNoteCard
from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon
from PySide6.QtCore import QPropertyAnimation,QEasingCurve,QPoint
import winreg
import os



def add_to_startup():
    exe_path = os.path.abspath(sys.argv[0])  # путь к твоему exe
    key = winreg.OpenKey(
        winreg.HKEY_CURRENT_USER,
        r"Software\Microsoft\Windows\CurrentVersion\Run",
        0, winreg.KEY_SET_VALUE
    )
    winreg.SetValueEx(key, "NoterraApp", 0, winreg.REG_SZ, exe_path)
    winreg.CloseKey(key)

# Добавляем в автозагрузку один раз
add_to_startup()


DB_NAME = "reminders.db"


# ===== 1. База данных =====
def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS reminders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            text TEXT NOT NULL,
            remind_at TEXT,
            notified INTEGER DEFAULT 0
        )
    """)


    c.execute("""
        CREATE TABLE IF NOT EXISTS trash (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            text TEXT NOT NULL,
            remind_at ,
            deleted_at TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()


def add_reminder(title, text, remind_at):
    conn = sqlite3.connect("reminders.db")
    c = conn.cursor()
    c.execute("INSERT INTO reminders (title, text, remind_at) VALUES (?, ?, ?)", (title, text, remind_at))
    conn.commit()
    conn.close()


def reminder_checker():
    while True:
        now = datetime.now().strftime("%Y-%m-%d %H:%M")
        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()
        c.execute("SELECT id, title FROM reminders WHERE remind_at <= ? AND notified = 0", (now,))
        rows = c.fetchall()

        for r in rows:
            notification.notify(
                title="Напоминание!",
                message=r[1],
                timeout=10
            )
            c.execute("UPDATE reminders SET notified = 1 WHERE id = ?", (r[0],))
            conn.commit()

        conn.close()
        time.sleep(30)


# ===== 2. Главное окно =====
class NoterraApp(QWidget):
    def __init__(self):
        super().__init__()

        


        self.translations = {
        "en": {
            "English": "English",
            "New": "Create a new note",
            "My_2":"My notes",
            "Bs":"Trash",
            "label_5":"Events today:",
            "label_13":"There are no events.",
            "label_9":"Settings",
            "label_10":"Change the language",
            "label_11":"Mail",
            "Russian":"Russian",
            "Kazaq":"Kazaq",
            "Corean":"Corean",
            "Em":"Write a letter to the developer",
            "label_6":"Create a new note",
            "label_15":"Note:",
            "label_17":"Name:",
            "Save_note":"Save",
            "label_8":"My notes",
            "CloseNoteViewButton":"Close",
            "label_16":"bascket",
            

            
        },
        "ru":{
            "English": "Английский",
            "New": "Создать новую заметку",
            "My_2":"Мои Заметки",
            "Bs":"Корзина",
            "label_5":"События сегодня:",
            "label_13":"Событий нет.",
            "label_9":"Настройки",
            "label_10":"Сменить язык",
            "label_11":"Письмо",
            "Russian":"Русский",
            "Kazaq":"Казахский",
            "Corean":"Корейский",
            "Em":"Написать письмо разработчику",
            "label_6":"Создать новую заметку",
            "label_15":"Заметка:",
            "label_17":"Имя:",
            "Save_note":"Сохранить",
            "label_8":"Мои заметки",
            "CloseNoteViewButton":"Закрыть",
            "label_16":"Корзина",





        },

        "qaz":{
            "English":"Ағылшын",
            "New":"жаңа жазба жасау",
            "My_2": "Менің Жазбаларым",
            "Bs":"Себет",
            "label_5":"бүгінгі оқиғалар:",
            "label_13": "оқиғалар жоқ.",
            "label_9": "Параметрлер",
            "label_10": "тілді өзгерту",
            "label_11": "хат",
            "Russian": "Орыс",
            "Kazaq": "Қазақ",
            "Corean": "Корей",
            "Em":"әзірлеушіге хат жазу",
            "label_6":"жаңа жазба жасау",
            "label_15":"ескерту:",
            "label_17":"аты:",
            "Save_note":"Сақтау",
            "label_8": "менің жазбаларым",
            "CloseNoteViewButton":"Жабу",
            "label_16":"себет",




        },

        "corean":{
            "English":"영어",
            "New":"새 메모 만들기",
            "My_2": "내 노트",
            "Bs":"쓰레기",
            "label_5":"오늘 이벤트:",
            "label_13": "이벤트가 없습니다.",
            "label_9": "설정",
            "label_10": "언어 변경",
            "label_11": "편지",
            "Russian": "러시아어",
            "Kazaq": "카자흐어",
            "Corean": "한국어",
            "Em":"개발자에게 편지 쓰기",
            "label_6":"새 메모 만들기",
            "label_15":"참고:",
            "label_17":"이름:",
            "Save_note":"저장",
            "label_8": "내 노트",
            "CloseNoteViewButton":"닫기",
            "label_16":"쓰레기",
        }


        
    }

        

        loader = QUiLoader()
        file = QFile("NoterraDark.ui")
        file.open(QFile.ReadOnly)
        self.ui = loader.load(file)
        file.close()


        
        
        app.setWindowIcon(QIcon("images/icons/Frame 1.png"))

        

        


        # ===== Виджеты =====
        self.stack = self.ui.findChild(QWidget, "stackedWidget")
        self.Home = self.ui.findChild(QPushButton, "Home")
        self.Neww = self.ui.findChild(QPushButton, "New")
        self.myy = self.ui.findChild(QPushButton, "My_2")
        self.bac = self.ui.findChild(QPushButton, "Bac")
        self.setng = self.ui.findChild(QPushButton, "Settings_2")
        self.Email = self.ui.findChild(QPushButton, "Em")
        self.backk = self.ui.findChild(QPushButton, "backk")
        self.bss = self.ui.findChild(QPushButton, "Bs")
        self.save_note = self.ui.findChild(QPushButton, "Save_note")
        self.stackedWidget = self.ui.findChild(QStackedWidget,"stackedWidget")

        self.time_combo = self.ui.findChild(QTimeEdit, "timeEdit")
        self.calendar = self.ui.findChild(QCalendarWidget, "calendarWidget")
        self.fr = self.ui.findChild(QFrame, "fr")
        self.date_time_edit = self.ui.findChild(QDateTimeEdit, "dateTimeEdit")
        self.date_time_edit.setDateTime(QDateTime.currentDateTime())
        self.time = self.ui.findChild(QDateTimeEdit, "dateTimeEdit_2")
        self.month_combo = self.ui.findChild(QComboBox, "monthCombo")
        self.year_combo = self.ui.findChild(QComboBox, "yearCombo")
        self.title_input = self.ui.findChild(QLineEdit, "noteTitle")  # Новый виджет
        self.textEdiit = self.ui.findChild(QTextEdit,"textEdit")
        self.note_scroll = self.ui.findChild(QScrollArea, "noteScrollArea")
        self.note_container = self.ui.findChild(QWidget, "noteContainer")
        self.note_layout = self.note_container.layout()
        self.note_view_frame = self.ui.findChild(QFrame, "noteViewFrame")
        self.save_note2 = self.ui.findChild(QPushButton,"Save_note_2")
        
        self.note_full_text_label = self.ui.findChild(QTextEdit, "noteFullTextLabel")
        self.today_note_full_text_label = self.ui.findChild(QTextEdit,"txtb")
        self.close_note_view_button = self.ui.findChild(QPushButton, "CloseNoteViewButton")
        self.note_name = self.ui.findChild(QLineEdit,"Name_note")
        self.today_note_name = self.ui.findChild(QLabel,"today_note_name")
        self.TIMEE = self.ui.findChild(QDateTimeEdit,"TIME")
        self.TIMEE2=self.ui.findChild(QDateTimeEdit,"TIME2")
        self.Eng = self.ui.findChild(QPushButton,"English")
        self.RU = self.ui.findChild(QPushButton,"Russian")
        self.QAZ = self.ui.findChild(QPushButton,"Kazaq")
        self.corean = self.ui.findChild(QPushButton,"Corean")
        self.light = self.ui.findChild(QPushButton,"Light")
        self.note_view_frame.setVisible(False)
        self.note_cards = []
        self.trash_cards = []
        self.load_notes()
        
        
        self.calendar.setVisible(False)
        self.fr.setVisible(False)
        self.trash_scroll = self.ui.findChild(QScrollArea, "trashScrollArea")
        self.trash_container = self.ui.findChild(QWidget, "trash_container")
        self.trash_scroll = self.ui.findChild(QScrollArea, "trashScrollArea")
        self.trash_container = self.ui.findChild(QWidget, "trash_container")
        self.search_input = self.ui.findChild(QLineEdit,"search_input")
        self.delete_all = self.ui.findChild(QPushButton,"delete_all")
        self.timer = QTimer(self)
        self.timer2 = QTimer(self)
        self.scr2 = self.ui.findChild(QScrollArea,"scrollArea_2")

        self.timer.timeout.connect(self.check_expired_notes)
        self.timer.start(120000)
        self.scr2.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        self.timer2.timeout.connect(self.DELLALL)
        self.timer2.start(2419200)


        self.menu = self.ui.findChild(QPushButton,"Menu")
        self.frameleft = self.ui.findChild(QFrame,"frame_12")
        self.menu2 = self.ui.findChild(QPushButton,"Menu_2")
        self.menu2.setVisible(False)

        self.search_trash = self.ui.findChild(QLineEdit,"seacrh_trash")
        self.frame_note = self.ui.findChild(QFrame,'frame_main')
        self.frame_note.setVisible(False)
        self.save_note_btn = self.ui.findChild(QPushButton,"Save_note_frame")
        self.close_today_note = self.ui.findChild(QPushButton,"close")










        
            


        self.search_input.textChanged.connect(lambda: self.search_notes())
        self.search_trash.textChanged.connect(lambda: self.search_notes2())


        if self.trash_scroll:
    # Получаем тот самый внутренний контейнер из Designer
            self.trash_container = self.trash_scroll.widget()

    # Берём layout или создаём, если его нет
            self.trash_layout = self.trash_container.layout()
            if self.trash_layout is None:
                self.trash_layout = QVBoxLayout(self.trash_container)
                self.trash_container.setLayout(self.trash_layout)

    # Настройки отступов и расстояний
            self.trash_layout.setSpacing(20)
            self.trash_layout.setContentsMargins(20, 20, 20, 20)
        else:
            print("❌ trashScrollArea не найден. Проверь objectName в .ui")




        self.stackedWidget1 = self.ui.findChild(QStackedWidget,"stackedWidget")
        self.event_container = self.ui.findChild(QWidget,"widget_3")
        self.event_scroll = self.ui.findChild(QScrollArea,"scrollArea_2")
        if self.event_container.layout() is None:
            self.event_layout = QVBoxLayout(self.event_container)
            self.event_container.setLayout(self.event_layout)
        else:
            self.event_layout = self.event_container.layout()

        self.event_layout.setSpacing(10)
        self.event_layout.setContentsMargins(10, 10, 10, 10)

        self.event_scroll.takeWidget()  # убираем то, что было
        self.event_scroll.setWidgetResizable(True)
        self.event_scroll.setWidget(self.event_container)
        self.event_container.setMinimumWidth(300) 


           
        














        self.close_note_view_button.clicked.connect(
            lambda: self.note_view_frame.setVisible(False)
        )
        
        if self.note_container.layout() is None:
            self.note_layout = QGridLayout(self.note_container)
            self.note_container.setLayout(self.note_layout)
        else:
            self.note_layout = self.note_container.layout()

        self.note_layout.setSpacing(20)  # расстояние между карточками
        self.note_layout.setContentsMargins(20, 20, 20, 20)  # отступы от краёв
        self.note_scroll.takeWidget()
        self.note_scroll.setWidgetResizable(True)
        self.note_scroll.setWidget(self.note_container)
        self.note_container.setMinimumWidth(600) 
        self.state = False
        self.load_today_events()

        





        # ===== Настройки календаря =====
        for m in range(1, 13):
            self.month_combo.addItem(QDate(2025, m, 1).toString("MMMM"))
        for y in range(2025, 2100):
            self.year_combo.addItem(str(y))

        today = QDate.currentDate()
        self.month_combo.setCurrentIndex(today.month() - 1)
        self.year_combo.setCurrentText(str(today.year()))

        self.month_combo.currentIndexChanged.connect(self.update_calendar)
        self.year_combo.currentIndexChanged.connect(self.update_calendar)
        self.calendar.setVerticalHeaderFormat(QCalendarWidget.NoVerticalHeader)
        self.calendar.currentPageChanged.connect(self.sync_combos_with_calendar)
        self.time_combo.timeChanged.connect(self.update_time_from_timeedit)

        self.calendar.selectionChanged.connect(self.update_date_time_edit)

        self.timer = QTimer()
        self.timer.timeout.connect(self.update_current_datetime)
        self.timer.start(1000)
        self.frameleft.setMinimumWidth(0)

    



        
     


        # ===== Сигналы =====
        self.Home.clicked.connect(self.HOMEE)
        self.Neww.clicked.connect(self.NEWW)
        self.myy.clicked.connect(self.MYY)
        self.setng.clicked.connect(self.SETT)
        self.bac.clicked.connect(self.BACKKK2)
        self.calendar.clicked.connect(self.BACKKK)
        self.save_note.clicked.connect(self.Save_note)
        self.bss.clicked.connect(self.Bs)
        self.Eng.clicked.connect(self.engg)
        self.RU.clicked.connect(self.ruu)
        self.QAZ.clicked.connect(self.qazz)
        self.corean.clicked.connect(self.cor)
        self.light.clicked.connect(self.lightthema)
        self.delete_all.clicked.connect(self.DELLALL)
        self.menu2.clicked.connect(self.expand_left_bar)
        self.save_note_btn.clicked.connect(self.save_note_changes)
        self.close_today_note.clicked.connect(lambda: self.frame_note.setVisible(False))
        
        
        if self.menu:
                self.menu.clicked.connect(self.toggle_left_bar)
                
        
       
                
        



        if self.Email:
            self.Email.clicked.connect(self.open_gmail_compose)
           

        self.update_calendar()
        self.ui.show()

    # ====== Функции ======




    def load_today_events(self):
    # Очищаем панель событий
        for i in reversed(range(self.event_layout.count())):
            widget_to_remove = self.event_layout.itemAt(i).widget()
            if widget_to_remove:
                widget_to_remove.setParent(None)

        import sqlite3
        from datetime import datetime
        from PySide6.QtCore import QDateTime
        from PySide6.QtWidgets import QMessageBox

        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()

    # Получаем только заметки на сегодня и время которых ещё не прошло
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M")
        c.execute("""
                SELECT id, title, text, remind_at
                FROM reminders
                WHERE DATE(remind_at) = DATE('now', 'localtime')
                ORDER BY remind_at ASC
            """)

        reminders = c.fetchall()
        conn.close()

        if not reminders:
            label = QLabel("Событий нет")
            label.setAlignment(Qt.AlignCenter)
            label.setStyleSheet("color: white; font-size: 18px;padding-right: 60px;")
            self.event_layout.addWidget(label)   # посередине, на 2 колонки
            return

        self.note_cards.clear()

        for idx, reminder in enumerate(reminders):
            note_id, title, text, remind_at = reminder

        # Функция просмотра заметки
            def make_view_func1(note_id):
                def inner():
                    conn = sqlite3.connect(DB_NAME)
                    cursor = conn.cursor()
                    cursor.execute("SELECT text, title, remind_at FROM reminders WHERE id = ?", (note_id,))
                    result = cursor.fetchone()
                    conn.close()

                    if result is not None:
                        text = result[0]
                        title = result[1]
                        time_str = result[2]

                        self.today_note_full_text_label.setText(text)
                        self.today_note_name.setText(title)

                        dt = QDateTime.fromString(time_str, "yyyy-MM-dd HH:mm")
                        if dt.isValid():
                            self.TIMEE2.setDateTime(dt)
                        else:
                            QMessageBox.warning(self.ui, "Ошибка", "Неверный формат времени.")

                        self.frame_note.setVisible(True)
                    else:
                        QMessageBox.warning(self.ui, "Ошибка", f"Заметка с ID {note_id} не найдена.")
                return inner

        # Функция удаления
            def make_delete_func1(rem_id):
                def inner():
                    self.delete_reminder(rem_id)
                    self.load_today_events()  # обновляем список событий
                return inner

        # Создаём мини-карточку
            card2 = MiniNoteCard(title, remind_at, make_view_func1(note_id), make_delete_func1(note_id))
            self.event_layout.addWidget(card2)
            self.note_cards.append(card2)
            panel_width = self.event_scroll.width()
            card2.setMaximumWidth(panel_width - 20)
            

        
            

            

    # Добавим отступ снизу, кроме последней карточки
            if idx < len(reminders) - 1:
                spacer = QSpacerItem(0, 15, QSizePolicy.Minimum, QSizePolicy.Fixed)
                self.event_layout.addItem(spacer)











    def update_calendar(self):
        year = int(self.year_combo.currentText())
        month = self.month_combo.currentIndex() + 1
        day = min(self.calendar.selectedDate().day(), QDate(year, month, 1).daysInMonth())
        self.calendar.setSelectedDate(QDate(year, month, day))

    def update_date_time_edit(self):
        selected_date = self.calendar.selectedDate()
        self.date_time_edit.setDate(selected_date)

    def update_time_from_timeedit(self):
        date = self.date_time_edit.date()
        time = self.time_combo.time()
        self.date_time_edit.setDateTime(QDateTime(date, time))

    def update_current_datetime(self):
        now = QDateTime.currentDateTime()
        self.time.setDateTime(now)
        self.time.setReadOnly(True)


    def toggle_left_bar(self):
        self.frameleft.setVisible(False)
        self.menu2.setVisible(True)

    def save_note_changes(self):
        if not hasattr(self, "current_note_id"):
            QMessageBox.warning(self, "Ошибка", "Нет открытой заметки для сохранения.")
            return

        title = self.note_name.text()
        text = self.note_full_text_label.toPlainText()
        remind_at = self.TIMEE.dateTime().toString("yyyy-MM-dd HH:mm")

        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE reminders SET title=?, text=?, remind_at=? WHERE id=?",
            (title, text, remind_at, self.current_note_id)
        )
        conn.commit()
        conn.close()

        QMessageBox.information(self, "Успех", "Заметка обновлена!")
        self.load_notes()

        
    



    def expand_left_bar(self):
        
        """Анимация открытия"""
        self.menu2.setVisible(False)
        self.frameleft.setVisible(True)


   

        

    
    def clear_notes(self):
    # Удаляем все виджеты из контейнера с карточками
        while self.note_layout.count():
            item = self.note_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()


    def animate_button(self, btn):
    # если есть предыдущая анимация — останавливаем её и сбрасываем
        if hasattr(btn, "animation") and btn.animation.state() == QPropertyAnimation.Running:
            btn.animation.stop()
            btn.setGeometry(btn.animation.endValue())  # вернуть геометрию в исходное положение

        rect = btn.geometry()
        anim = QPropertyAnimation(btn, b"geometry")
        anim.setDuration(150)
        anim.setEasingCurve(QEasingCurve.OutCubic)
        anim.setStartValue(rect)
        anim.setKeyValueAt(0.5, rect.adjusted(-2, -2, 2, 2))
        anim.setEndValue(rect)
        anim.start()
        btn.animation = anim
    

    
    from PySide6.QtCore import QTimer, QPropertyAnimation, QEasingCurve,QPoint

    def animate_card_in(self, widget, delay):
    # Запускаем анимацию с задержкой
        QTimer.singleShot(delay, lambda: self._start_card_animation(widget))

    def _start_card_animation(self, widget):
        anim = QPropertyAnimation(widget, b"pos")
        anim.setDuration(500)
        anim.setStartValue(widget.pos() - QPoint(50, 0))  # сдвиг слева
        anim.setEndValue(widget.pos())
        anim.setEasingCurve(QEasingCurve.OutCubic)
        anim.start()
    # Чтобы GC не удалил анимацию
        widget._animation = anim






    def HOMEE(self):
        self.stack.setCurrentIndex(1)
        self.animate_button(self.Home)
        self.load_today_events()

    def NEWW(self):
        self.stack.setCurrentIndex(5)
        self.animate_button(self.Neww)

    

    def DELLALL(self):
        self.deleteall_forever()
        self.animate_button(self.delete_all)
        

        
        


    
            
        
    




    def Bs(self):
        self.animate_button(self.bss)
        self.stack.setCurrentIndex(3)
        self.load_trash()

    def Save_note(self):
        remind_at = self.date_time_edit.dateTime().toString("yyyy-MM-dd HH:mm")
        title = self.title_input.text()
        text = self.textEdiit.toPlainText()
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        cursor.execute("INSERT INTO reminders (title,text,remind_at) VALUES (?, ?, ?)",(title,text,remind_at))

        conn.commit()
        conn.close()
        self.load_notes()
        self.load_today_events()

        self.animate_button(self.save_note)
        title = self.title_input.text()
        

        if not title:
            return  # пустой заголовок не сохраняем

        add_reminder(title, remind_at)
        self.title_input.clear()

    
    




    def load_notes(self):
    # Удаляем старые карточки, если они есть
        for i in reversed(range(self.note_layout.count())):
            widget_to_remove = self.note_layout.itemAt(i).widget()
            if widget_to_remove:
                widget_to_remove.setParent(None)

    # Подключаемся к базе данных
        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()

        c.execute("SELECT id, title, text, remind_at FROM reminders")
        reminders = c.fetchall()

        row = 0
        col = 0

        self.note_cards.clear()

        for i in reversed(range(self.note_layout.count())):
            widget_to_remove = self.note_layout.itemAt(i).widget()
            if widget_to_remove:
                widget_to_remove.setParent(None)

        from PySide6.QtWidgets import QSpacerItem, QSizePolicy

        for idx, reminder in enumerate(reminders):
            note_id, title, text, remind_at = reminder


            

            def make_view_func(note_id):
                def inner():
                    conn = sqlite3.connect(DB_NAME)
                    cursor = conn.cursor()
                    cursor.execute("SELECT text, title, remind_at FROM reminders WHERE id = ?", (note_id,))
                    result = cursor.fetchone()
                    conn.close()

                    if result is not None:
                        text, title, time_str = result

            # Заголовок
                        self.note_name.setText(title)

            # Текст заметки (QTextEdit)
                        self.note_full_text_label.setPlainText(text)

            # Дата и время
                        dt = QDateTime.fromString(time_str, "yyyy-MM-dd HH:mm")
                        if dt.isValid():
                            self.TIMEE.setDateTime(dt)
                        else:
                            QMessageBox.warning(self, "Ошибка", "Неверный формат времени.")

            # показать фрейм
                        self.note_view_frame.setVisible(True)

            # сохранить note_id для дальнейшего обновления
                        self.current_note_id = note_id

                    else:
                        QMessageBox.warning(self, "Ошибка", f"Заметка с ID {note_id} не найдена.")
                return inner

                    

            def make_delete_func(rem_id):
                def inner():
                    self.delete_reminder(rem_id)
                    self.load_notes()
                return inner
                

            card = NoteCard(title, remind_at, make_view_func(note_id), make_delete_func(note_id))
            self.note_layout.addWidget(card)
            self.note_cards.append(card)
        for i, card in enumerate(self.note_cards):
            self.animate_card_in(card, i * 100)

            

    # Добавим отступ снизу, кроме последней карточки
            if idx < len(reminders) - 1:
                spacer = QSpacerItem(0, 15, QSizePolicy.Minimum, QSizePolicy.Fixed)
                self.note_layout.addItem(spacer)

        


    def delete_reminder(self, reminder_id):
        reply = QMessageBox.question(
            self.ui,
            "Подтверждение удаления",
            "Вы уверены, что хотите удалить эту заметку?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )

        if reply == QMessageBox.No:
            return  # Отмена удаления
        
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

    # Получаем данные
        cursor.execute("SELECT title, text, remind_at FROM reminders WHERE id = ?", (reminder_id,))
        note = cursor.fetchone()

        if note:
            title, text, remind_at = note
            deleted_at = datetime.now().strftime("%Y-%m-%d %H:%M")
        # Переносим в корзину
            cursor.execute("INSERT INTO trash (title, text, remind_at, deleted_at) VALUES (?, ?, ?, ?)",
                       (title, text, remind_at, deleted_at))
        # Удаляем из основной таблицы
            cursor.execute("DELETE FROM reminders WHERE id = ?", (reminder_id,))

        conn.commit()
        conn.close()

    def load_trash(self):
        self.trash_scroll.setVisible(True)
        for i in reversed(range(self.trash_layout.count())):
            widget_to_remove = self.trash_layout.itemAt(i).widget()
            if widget_to_remove:
                widget_to_remove.setParent(None)

        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()
        c.execute("SELECT id, title, text, remind_at FROM trash")
        trash_notes = c.fetchall()
        conn.close()

        for note_id, title, text, remind_at in trash_notes:

            def restore_func(n_id):
                def inner():
                    self.restore_from_trash(n_id)
                    self.load_trash()
                return inner

            def delete_forever_func(n_id):
                def inner():
                    self.delete_forever(n_id)
                    self.load_trash()
                return inner

            card = NoteCard(title, remind_at, restore_func(note_id), delete_forever_func(note_id))
            self.trash_layout.addWidget(card)
        for i, card in enumerate(self.note_cards):
            self.animate_card_in(card, i * 100)


    def sync_combos_with_calendar(self, year, month):
        self.year_combo.setCurrentText(str(year))
        self.month_combo.setCurrentIndex(month - 1)

    def SETT(self):
        self.stack.setCurrentIndex(4)
        self.animate_button(self.setng)

    def engg(self):
        self.animate_button(self.Eng)
        self.change_language("en")

    def ruu(self):
        self.animate_button(self.RU)
        self.change_language("ru")

    def qazz(self):
        self.animate_button(self.QAZ)
        self.change_language("qaz")


    

    def cor(self):
        self.animate_button(self.corean)
        self.change_language("corean")


    def check_expired_notes(self):
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        now = QDateTime.currentDateTime().toString("yyyy-MM-dd HH:mm")

    # Берём все просроченные заметки
        cursor.execute("SELECT id, title, text, remind_at FROM reminders WHERE remind_at <= ?", (now,))
        expired_notes = cursor.fetchall()

        for note_id, title, text, remind_at in expired_notes:
            deleted_at = datetime.now().strftime("%Y-%m-%d %H:%M")
        # Кладём в корзину
            cursor.execute("""
                INSERT INTO trash (title, text, remind_at, deleted_at) 
                VALUES (?, ?, ?, ?)
            """, (title, text, remind_at, deleted_at))
            # Удаляем из основной таблицы
            cursor.execute("DELETE FROM reminders WHERE id = ?", (note_id,))

        conn.commit()
        conn.close()

    # Обновляем интерфейс
        self.load_notes()
        self.load_today_events()
        self.load_trash()

    def MYY(self):
        self.stack.setCurrentIndex(2)
        self.animate_button(self.myy)
        self.load_notes()

    

    def search_notes(self):
        text = self.search_input.text().lower().strip()

        while self.note_layout.count():
            item = self.note_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()

        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT id, title, text, remind_at 
            FROM trash 
            WHERE LOWER(title) LIKE ? OR LOWER(text) LIKE ?
        """, (f"%{text}%", f"%{text}%"))

        for note_id, title, note_text, remind_at in cursor.fetchall():

            def make_view_func(note_id):
                def inner():
                    conn = sqlite3.connect(DB_NAME)
                    cursor = conn.cursor()
                    cursor.execute("SELECT text, title, remind_at FROM reminders WHERE id = ?", (note_id,))
                    result = cursor.fetchone()
                    conn.close()

                    if result is not None:
                        text = result[0]
                        title = result[1]
                        time_str = result[2]

                        self.note_full_text_label.setText(text)
                        self.note_name.setText(title)

                        dt = QDateTime.fromString(time_str, "yyyy-MM-dd HH:mm")
                        if dt.isValid():
                            self.TIMEE.setDateTime(dt)
                        else:
                            QMessageBox.warning(self.ui, "Ошибка", "Неверный формат времени.")

                        self.note_view_frame.setVisible(True)
                    else:
                        QMessageBox.warning(self.ui, "Ошибка", f"Заметка с ID {note_id} не найдена.")
                return inner

            def make_delete_func(rem_id):
                def inner():
                    self.delete_reminder(rem_id)
                    self.search_notes()  # перезагрузить результат поиска
                return inner

            card = NoteCard(title, remind_at, make_view_func(note_id), make_delete_func(note_id))
            self.note_layout.addWidget(card)

        conn.close()
    
                                        
    def search_notes2(self):
        text = self.search_trash.text().lower().strip()

        # Очищаем текущие карточки
        while self.trash_layout.count():
            item = self.trash_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()

        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

    # Ищем в таблице trash
        cursor.execute("""
            SELECT id, title, text, remind_at 
            FROM trash 
            WHERE LOWER(title) LIKE ? OR LOWER(text) LIKE ?
        """, (f"%{text}%", f"%{text}%"))

        trash_notes = cursor.fetchall()
        conn.close()

        for note_id, title, note_text, remind_at in trash_notes:

            def restore_func(n_id):
                def inner():
                    self.restore_from_trash(n_id)
                    self.search_notes2()  # важно: обновляем именно корзину
                return inner

            def delete_forever_func(n_id):
                def inner():
                    self.delete_forever(n_id)
                    self.search_notes2()  # обновляем корзину
                return inner

            card = NoteCard(title, remind_at, restore_func(note_id), delete_forever_func(note_id))
            self.trash_layout.addWidget(card)























                     



    def restore_from_trash(self, trash_id):
        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()
        c.execute("SELECT title, text, remind_at FROM trash WHERE id = ?", (trash_id,))
        note = c.fetchone()

        if note:
            title, text, remind_at = note
            c.execute("INSERT INTO reminders (title, text, remind_at) VALUES (?, ?, ?)", (title, text, remind_at))
            c.execute("DELETE FROM trash WHERE id = ?", (trash_id,))

        conn.commit()
        conn.close()
        self.load_notes()

    def delete_forever(self, trash_id):
        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()
        c.execute("DELETE FROM trash WHERE id = ?", (trash_id,))
        conn.commit()
        conn.close()

    def deleteall_forever(self):
        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()
        c.execute("DELETE FROM trash")
        conn.commit()
        conn.close()
        self.trash_scroll.setVisible(False)





    def lightthema(self):
        self.framemain1 = self.ui.findChild(QWidget,"frame_container")
        self.frameright = self.ui.findChild(QFrame,"frame_9")
        self.frameleft = self.ui.findChild(QFrame,"frame_12")






        self.state = not self.state
        self.animate_button(self.light)
        if not self.state:
            self.stackedWidget1.setStyleSheet("background-color: rgb(0, 0, 0);")
            self.framemain1.setStyleSheet("background-color: rgb(0,0,0);")
            self.Neww.setStyleSheet("border-radius: 15px;background-color: rgb(46, 47, 49);color: rgb(255, 255, 255);")
            self.myy.setStyleSheet("border-radius: 15px;background-color: rgb(46, 47, 49);color: rgb(255, 255, 255);")
            self.bss.setStyleSheet("border-radius: 15px;background-color: rgb(46, 47, 49);color: rgb(255, 255, 255);")
            self.frameright.setStyleSheet("background-color: rgb(46, 47, 49);border-radius: 25px;")
            
        else:
            self.stackedWidget1.setStyleSheet("background-color: rgb(255, 255, 255);")
            self.framemain1.setStyleSheet("background-color: rgb(255, 255, 255);")
            self.frameright.setStyleSheet("background-color: rgb(0,0,0);border-radius: 25px;")
            self.Neww.setStyleSheet("border-radius: 15px;background-color: rgb(0, 0, 0);color: rgb(255, 255, 255);")
            self.myy.setStyleSheet("border-radius: 15px;background-color: rgb(0, 0, 0);color: rgb(255, 255, 255);")
            self.bss.setStyleSheet("border-radius: 15px;background-color: rgb(0, 0, 0);color: rgb(255, 255, 255);")
            
        

        


















       


    def BACKKK(self):
        self.month_combo.setVisible(False)
        self.calendar.setVisible(False)
        self.fr.setVisible(False)
        self.year_combo.setVisible(False)

    def BACKKK2(self):
        self.month_combo.setVisible(True)
        self.calendar.setVisible(True)
        self.year_combo.setVisible(True)
        self.fr.setVisible(True)
        self.animate_button(self.bac)

    def open_gmail_compose(self):
        recipient_email = "khovinkirill@gmail.com"
        subject = "Пользователь"
        body = "Здравствуйте,\n\nОпишите вашу проблему или идею здесь."
        url = (
            "https://mail.google.com/mail/?view=cm&fs=1"
            f"&to={recipient_email}"
            f"&su={subject}"
            f"&body={body}"
        )
        self.animate_button(self.Email)
        webbrowser.open(url)



    #===========СМЕНА ЯЗЫКОВ===================


    




    def change_language(self, lang):
        for i in range(self.stackedWidget.count()):
            page = self.stackedWidget.widget(i)  # получаем страницу
            for w in page.findChildren(QWidget):
                name = w.objectName()
                if name in self.translations[lang] and hasattr(w, "setText"):
                    w.setText(self.translations[lang][name])

            


























# ======= Запуск приложения =======
if __name__ == "__main__":
    init_db()
    threading.Thread(target=reminder_checker, daemon=True).start()
    app = QApplication(sys.argv)
    window = NoterraApp()
    sys.exit(app.exec())