# GUI

from PySide6.QtWidgets import *
from PySide6.QtCore import *
from PySide6.QtGui import QFont, QColor, QPalette, QLinearGradient, QBrush
import sys
import os
import pyqtgraph


class ClickSlider(QSlider):
    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            # zamiana pozycji kliknięcia (w pikselach) na wartość suwaka
            wartosc = QStyle.sliderValueFromPosition(
                self.minimum(), self.maximum(),
                int(event.position().x()), self.width())
            self.setValue(wartosc)
        super().mousePressEvent(event)   # dzięki temu dalej działa przeciąganie


class GameWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        # Rozmiar okna i nazwa okna
        self.setFixedSize(1400, 800)
        self.setWindowTitle("App window")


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

        # Wygląd listy rozwijanej (QComboBox)
        # Ścieżka do ikonki strzałki - liczona względem pliku GUI.py, żeby działała niezależnie od folderu uruchomienia
        arrow_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "arrow_down.svg").replace("\\", "/")
        combo_style = f"""
            QComboBox {{
                background-color: rgba(15, 61, 36, 200);  /* Ciemna, lekko przezroczysta zieleń */
                color: white;
                border: 2px solid #4ade80;                /* Ta sama ramka co przyciski */
                border-radius: 15px;
                padding: 5px 15px;
            }}
            QComboBox:hover {{
                background-color: #166534;                /* Jaśniejszy po najechaniu */
            }}
            QComboBox:on {{                               /* Gdy lista jest rozwinięta */
                background-color: #15803d;
            }}
            QComboBox::drop-down {{                       /* Obszar ze strzałką */
                border: none;
                width: 45px;
            }}
            QComboBox::down-arrow {{
                image: url("{arrow_path}");
                width: 18px;
                height: 18px;
            }}
            QComboBox QAbstractItemView {{                /* Rozwinięta lista */
                background-color: #0f3d24;
                color: white;
                border: 2px solid #4ade80;
                outline: none;                            /* Bez kropkowanej ramki fokusu */
                padding: 5px;
            }}
            QComboBox QAbstractItemView::item {{          /* Pojedyncza opcja na liście */
                padding: 8px 12px;                        /* Odstęp tekstu od krawędzi opcji */
                border-radius: 8px;
                color: white;
            }}
            QComboBox QAbstractItemView::item:hover,
            QComboBox QAbstractItemView::item:selected {{ /* Opcja pod kursorem myszy */
                background-color: #1f8a4c;                /* Trochę jaśniejsza zieleń */
                color: white;
            }}
        """

        # Wygląd suwaka (QSlider)
        slider_style = """
            QSlider {
                background: transparent;
                min-height: 32px;               /* Miejsce na uchwyt, żeby nie był przycięty */
            }
            QSlider::groove:horizontal {        /* Rowek */
                height: 8px;
                background-color: #0f3d24;
                border-radius: 4px;
            }
            QSlider::sub-page:horizontal {      /* Wypełniona część, na lewo od uchwytu */
                background-color: #4ade80;
                border-radius: 4px;
            }
            QSlider::handle:horizontal {        /* Uchwyt */
                width: 20px;
                margin: -8px 0;                 /* Uchwyt wystaje ponad i pod rowek */
                background-color: #166534;
                border: 2px solid #4ade80;
                border-radius: 12px;
            }
            QSlider::handle:horizontal:hover {
                background-color: #15803d;      /* Jaśniejszy po najechaniu */
            }
            QSlider::handle:horizontal:pressed {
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
        font.setBold(False)

        buttom_text_font = QFont("Segoe UI", 30)
        buttom_text_font.setBold(False)



        # Tworzenie Labelu i ustawianie
        self.main_label = QLabel("Mobile air pollution sensor", self)
        self.main_label.setFont(label_font)
        self.main_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.main_label.setStyleSheet("color: white;")
        main_layout.addWidget(self.main_label, 1)


        # Tutaj się znajduje główny (ten środkowy) kontener
        main_container = QHBoxLayout()
        main_container.setSpacing(20)


        # poniżej jest lewa część środkowego kontenera
        left_container = QVBoxLayout()

        self.data_visualization = QLabel("data", self)
        self.data_visualization.setFont(font)
        self.data_visualization.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.data_visualization.setStyleSheet("color: white;")

        left_container.addWidget(self.data_visualization, 1)


        # label do wyboru modułu na wykresie:
        self.question = QLabel("Co chcesz na wykresie:", self)
        self.question.setFont(font)
        self.question.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.question.setStyleSheet("color: white;")

        left_container.addWidget(self.question, 2)

        # Rozwijane opcje wyboru do wyświetlania na wykresie:
        self.wybor = QComboBox()
        self.wybor.setView(QListView())   # zwykła lista - dzięki temu działa styl ::item (hover, odstępy)
        self.wybor.addItems(["Temperatura", "Wilgotność", "PM1.0", "PM2.5", "PM10"])
        self.wybor.setFont(font)
        self.wybor.view().setFont(font)   # ta sama czcionka na rozwiniętej liście
        self.wybor.currentTextChanged.connect(self.zmiana_opcji)   # reaguje na wybór
        self.wybor.setFixedHeight(60)
        self.wybor.setCursor(Qt.CursorShape.PointingHandCursor)
        self.wybor.setStyleSheet(combo_style)

        left_container.addWidget(self.wybor, 3)


        # label do paska zakresu czasu na wykresie:
        self.time_label = QLabel("Zakres czasu na wykresie:", self)
        self.time_label.setFont(font)
        self.time_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.time_label.setStyleSheet("color: white;")

        left_container.addWidget(self.time_label, 4)


        self.time_slider = ClickSlider(Qt.Orientation.Horizontal)
        self.time_slider.setRange(10, 600)      # min i max, u Ciebie w sekundach
        self.time_slider.setValue(60)           # wartość startowa
        self.time_slider.setSingleStep(10)      # krok dla strzałek na klawiaturze
        self.time_slider.setPageStep(50)        # krok po kliknięciu w rowek obok uchwytu

        self.time_slider.setCursor(Qt.CursorShape.PointingHandCursor)
        self.time_slider.setStyleSheet(slider_style)

        left_container.addWidget(self.time_slider)


        self.button_3 = QPushButton(r"cos(x)", self)
        self.button_3.setFixedSize(300, 100)
        self.button_3.setFont(font)
        self.button_3.setStyleSheet(button_style)

        left_container.addWidget(self.button_3, 5)


        main_container.addLayout(left_container)


        #Tutaj trzeba zrobić wykres i go dodać do main_container

        # 4. Frame for a plot
        self.plot_container = QFrame()
        self.plot_container.setStyleSheet("""
            QFrame {
                background-color: #171040;      /* Kolor tła wykresu */
                border-radius: 20px;            /* Zaokrąglenie rogów kontenera */
                border: 1px solid #33FFFF;      /* Obwódka */
            }
        """)

        # 5. Plot
        self.plot_widget = pyqtgraph.PlotWidget()
        self.plot_widget.setBackground('transparent') 
        self.plot_widget.showAxis('left', False)
        self.plot_widget.showAxis('bottom', False)
        self.plot_widget.showGrid(x=True, y=True, alpha=0.2)
        self.plot_widget.setYRange(-1, 1)
        self.plot_widget.setXRange(0, 16000)
        self.plot_widget.setAntialiasing(True)

        self.curve = self.plot_widget.plot(pen=pyqtgraph.mkPen(color=(0, 200, 255), width=2))

        main_container.addWidget(self.plot_widget, 2)


        main_layout.addLayout(main_container)


        # Tutaj się znajduje dolny kontainer

        button_layout = QHBoxLayout()          # bez argumentu, bo rodzicem będzie main_layout
        button_layout.setSpacing(20)

        # SAVE button
        self.save_button = QPushButton("SAVE", self)
        #self.save_button.clicked.connect(tutaj trzeba funkcje podać, co ma robic przycisk) 
        self.save_button.setFixedSize(300, 100)
        self.save_button.setFont(buttom_text_font)
        self.save_button.setStyleSheet(button_style)
        
        button_layout.addWidget(self.save_button, 1)



        # EXIT button 
        self.exit_button = QPushButton("EXIT", self)
        self.exit_button.clicked.connect(self.close) 
        self.exit_button.setFixedSize(300, 100)
        self.exit_button.setFont(buttom_text_font)
        self.exit_button.setStyleSheet(button_style)

        button_layout.addWidget(self.exit_button, 2)


        main_layout.addLayout(button_layout)


    def zmiana_opcji(self, tekst):
        print("Wybrano:", tekst)



app = QApplication(sys.argv)

window = GameWindow()
window.show()

app.exec()

