# GUI

from PySide6.QtWidgets import *
from PySide6.QtCore import *
from PySide6.QtGui import QFont, QColor, QPalette, QLinearGradient, QBrush
import sys



class GameWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        # Rozmiar okna i nazwa okna
        self.setFixedSize(1400, 800)
        self.setWindowTitle("Okno wizualizacji wyników")


        # Poniżej tworzymy główny layout okna, na którym będziemy rozmieszczać kontenery
        central = QWidget()
        self.setCentralWidget(central)

        main_layout = QVBoxLayout(central)   # główny układ okna
        main_layout.setContentsMargins(30, 30, 30, 30)
        main_layout.setSpacing(30)  

        # Wygląd przycisków
        button_style = """
            QPushButton {
                background-color: #166534;      /* Ciemnozielone tło */
                color: white;                   /* Biały tekst */
                border-radius: 15px;            /* Zaokrąglenie rogów */
                border: 2px solid #4ade80;      /* Jasnozielona ramka (akcent) */
            }
            QPushButton:hover {
                background-color: #15803d;      /* Jaśniejszy po najechaniu */
            }
            QPushButton:pressed {
                background-color: #0f3d24;      /* Ciemny po kliknięciu */
            }
        """

        # 1. Tło okna - Ciemny gradient liniowy
        # Start: lewy dolny róg (0, wysokość) -> Koniec: prawy górny róg (szerokość, 0)
        gradient = QLinearGradient(0, 800, 1400, 0)
        gradient.setColorAt(0.0, QColor("#0f3d24"))    # lewy dolny - głęboka zieleń
        gradient.setColorAt(0.5, QColor("#1f6b3f"))    # środek - szmaragdowy
        gradient.setColorAt(1.0, QColor("#5fb37e"))    # prawy górny - jasna zieleń


        # Tworzenie wyglądu okna uwzględniającego gradient zapisany powyżej
        palette = self.palette()
        palette.setBrush(QPalette.ColorRole.Window, QBrush(gradient))
        self.setPalette(palette)

        
        # Fonty:
        label_font = QFont("Segoe UI", 50)
        label_font.setBold(True)

        font = QFont("Segoe UI", 20)
        font.setBold(True)

        big_font = QFont("Segoe UI", 120)
        big_font.setBold(False)



        # Tworzenie Labelu i ustawianie
        self.turn_label = QLabel("Witaj", self)
        self.turn_label.setFont(label_font)
        self.turn_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(self.turn_label, 1)
        self.turn_label.setStyleSheet("color: white;")



        button_layout = QHBoxLayout()          # bez argumentu, bo rodzicem będzie main_layout
        button_layout.setSpacing(20)

        # SAVE button
        self.save_button = QPushButton("SAVE", self)
        self.save_button.clicked.connect(self.close) 
        self.save_button.setFixedSize(300, 100)
        self.save_button.setFont(QFont("Segoe UI", 50))
        self.save_button.setStyleSheet(button_style)
        
        button_layout.addWidget(self.save_button, 1)



        # EXIT button 
        self.exit_button = QPushButton("Exit", self)
        self.exit_button.clicked.connect(self.close) 
        self.exit_button.setFixedSize(300, 100)
        self.exit_button.setFont(QFont("Segoe UI", 50))
        self.exit_button.setStyleSheet(button_style)

        button_layout.addWidget(self.exit_button, 2)


        main_layout.addLayout(button_layout)




        



    def klikniecie_przycisku_1(self):
        self.button_1.setText("x")
    

app = QApplication(sys.argv)

window = GameWindow()
window.show()

app.exec()

