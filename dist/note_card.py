from PySide6.QtWidgets import QFrame, QLabel, QPushButton, QHBoxLayout, QVBoxLayout, QGraphicsDropShadowEffect,QSizePolicy
from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon, QColor

class NoteCard(QFrame):
    def __init__(self, title, remind_at, on_view_clicked, on_delete_clicked):
        super().__init__()

        # --- Мягкая тень ---
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(25)
        shadow.setXOffset(0)
        shadow.setYOffset(4)
        shadow.setColor(QColor(0, 0, 0, 80))
        self.setGraphicsEffect(shadow)

        # --- Стиль ---
        self.setStyleSheet("""
            QFrame {
                background-color: #1c1c1e;
                border-radius: 14px;
                border: 1px solid rgba(255, 255, 255, 0.08);
            }
            QLabel#DateLabel {
                background-color: transparent;
                border: none;
                border-radius: 0px;
                color: #ffffff;
                font-size: 20px;
                font-weight: 600;
            }
            QLabel#TitleLabel {
                background-color: transparent;
                border: none;
                border-radius: 0px;
                color: #ffffff;
                font-size: 18px;
                font-weight: 500;
                
            }
            QPushButton {
                background-color: rgba(255, 255, 255, 0.06);
                color: #fff;
                border: none;
                border-radius: 8px;
            }
            QPushButton:hover {
                background-color: rgba(255, 255, 255, 0.12);
            }
            QPushButton:pressed {
                background-color: rgba(255, 255, 255, 0.18);
            }
        """)

        self.setMinimumHeight(110)
        self.setMinimumWidth(380)

        # --- Элементы ---
        date_label = QLabel(remind_at)
        date_label.setObjectName("DateLabel")
        date_label.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)

        title_label = QLabel(title)
        title_label.setObjectName("TitleLabel")
        title_label.setWordWrap(True)
        title_label.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        date_label.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        title_label.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)

        view_btn = QPushButton()
        view_btn.setIcon(QIcon("images/icons/cil-pencil.png"))

        delete_btn = QPushButton("❌")

        for btn in (view_btn, delete_btn):
            btn.setFixedSize(36, 36)

        view_btn.clicked.connect(on_view_clicked)
        delete_btn.clicked.connect(on_delete_clicked)

        # --- Левая часть: дата сверху, название снизу ---
        text_layout = QVBoxLayout()
        text_layout.addWidget(date_label)
        text_layout.addWidget(title_label)
        text_layout.setSpacing(10)

        # --- Кнопки справа ---
        button_layout = QVBoxLayout()
        button_layout.addWidget(view_btn)
        button_layout.addWidget(delete_btn)
        button_layout.setSpacing(8)
        button_layout.setAlignment(Qt.AlignCenter)

        # --- Главный layout ---
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(16, 12, 16, 12)
        main_layout.setSpacing(12)
        main_layout.addLayout(text_layout)
        main_layout.addStretch()
        main_layout.addLayout(button_layout)
