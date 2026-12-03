# GUI



from PySide6.QtWidgets import *
from PySide6.QtCore import *
from PySide6.QtGui import QFont, QColor, QPalette, QLinearGradient, QBrush
from PySide6.QtNetwork import QUdpSocket, QHostAddress

from superqt import QRangeSlider

import sys
import os
import pyqtgraph
import json
import time
import pandas as pd


# ---------- Style wspólne dla obu okien ----------

# Ścieżki do ikonek - liczone względem pliku GUI.py, żeby działały niezależnie od folderu uruchomienia
folder = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/")
arrow_path = folder + "/arrow_down.svg"
check_path = folder + "/check.svg"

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

# Wygląd kwadracików do zaznaczania (QCheckBox)
checkbox_style = f"""
    QCheckBox {{
        color: white;
        spacing: 10px;                            /* Odstęp między kwadracikiem a napisem */
    }}
    QCheckBox::indicator {{                       /* Sam kwadracik */
        width: 18px;
        height: 18px;
        background-color: #0f3d24;
        border: 2px solid #4ade80;
        border-radius: 6px;
    }}
    QCheckBox::indicator:hover {{
        background-color: #166534;
    }}
    QCheckBox::indicator:checked {{               /* Zaznaczony */
        background-color: #15803d;
        image: url("{check_path}");
    }}
"""


class ClickSlider(QSlider):
    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            # zamiana pozycji kliknięcia (w pikselach) na wartość suwaka
            wartosc = QStyle.sliderValueFromPosition(
                self.minimum(), self.maximum(),
                int(event.position().x()), self.width())
            self.setValue(wartosc)
        super().mousePressEvent(event)   # dzięki temu dalej działa przeciąganie



class AppWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        # Rozmiar okna i nazwa okna
        self.setFixedSize(1400, 800)
        self.setWindowTitle("App window")
        self.setWindowFlag(Qt.WindowType.WindowMaximizeButtonHint, False)

        self.dane = {"temp": [], "wilg": [], "pm1.0": [], "pm2.5": [], "pm10": []}
        self.mode = "temp"
        self.czas = []
        self.start = time.time()    

        # Poniżej tworzymy główny layout okna, na którym będziemy rozmieszczać kontenery
        central = QWidget()
        self.setCentralWidget(central)

        # Układ całej strony: u góry treść (main_layout), na samym dole stopka.
        # Nie ma marginesów, dzięki czemu stopka dotyka krawędzi okna.
        page_layout = QVBoxLayout(central)
        page_layout.setContentsMargins(0, 0, 0, 0)
        page_layout.setSpacing(0)

        main_layout = QVBoxLayout()          # główny układ okna (treść nad stopką)
        main_layout.setContentsMargins(30, 30, 30, 20)
        main_layout.setSpacing(30)  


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

        buttom_text_font = QFont("Segoe UI", 20)
        buttom_text_font.setBold(True)

        middle_font = QFont("Segoe UI", 12)
        middle_font.setBold(False)

        small_font = QFont("Segoe UI", 9)
        small_font.setBold(False)


        # Tworzenie Labelu i ustawianie
        self.main_label = QLabel("Mobile air pollution sensor", self)
        self.main_label.setFont(label_font)
        self.main_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.main_label.setStyleSheet("color: white;")
        main_layout.addWidget(self.main_label)
        main_layout.setSpacing(5)


        # Tutaj się znajduje główny (ten środkowy) kontener
        main_container = QHBoxLayout()
        main_container.setSpacing(20)


        # poniżej jest lewa część środkowego kontenera
        left_container = QVBoxLayout()

        self.data_visualization = QLabel("Dane:", self)
        self.data_visualization.setFont(font)
        self.data_visualization.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.data_visualization.setStyleSheet("color: white;")

        left_container.addWidget(self.data_visualization, 1)


        # i tutaj będzie okno z danymi aktualizowane na żywo
        self.data_frame = QFrame()
        self.data_frame.setObjectName("dataFrame")
        self.data_frame.setStyleSheet("""
            #dataFrame {
                background-color: rgba(15, 61, 36, 200);
                border: 2px solid #4ade80;
                border-radius: 15px;
            }
        """)

        data_layout = QVBoxLayout(self.data_frame)   # layout wewnątrz ramki
        data_layout.setSpacing(5)


        self.temp_label = QLabel("Temperatura: -- °C")
        self.temp_label.setFont(middle_font)
        self.temp_label.setStyleSheet("color: white;")
        data_layout.addWidget(self.temp_label, 1)

        self.wilg_label = QLabel("Wilgotność: -- %")
        self.wilg_label.setFont(middle_font)
        self.wilg_label.setStyleSheet("color: white;")
        data_layout.addWidget(self.wilg_label, 2)

        self.PM1_0_label = QLabel("PM1.0: -- µg/m³")
        self.PM1_0_label.setFont(middle_font)
        self.PM1_0_label.setStyleSheet("color: white;")
        data_layout.addWidget(self.PM1_0_label, 3)

        self.PM2_5_label = QLabel("PM2.5: -- µg/m³")
        self.PM2_5_label.setFont(middle_font)
        self.PM2_5_label.setStyleSheet("color: white;")
        data_layout.addWidget(self.PM2_5_label, 4)

        self.PM10_label = QLabel("PM10: -- µg/m³")
        self.PM10_label.setFont(middle_font)
        self.PM10_label.setStyleSheet("color: white;")
        data_layout.addWidget(self.PM10_label, 5)
        
        left_container.addWidget(self.data_frame)


        left_container.addStretch(10)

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
        self.wybor.view().setFont(middle_font)   # ta sama czcionka na rozwiniętej liście
        self.wybor.currentTextChanged.connect(self.zmiana_opcji_wykresu)   # reaguje na wybór
        self.wybor.setFixedHeight(60)
        self.wybor.setCursor(Qt.CursorShape.PointingHandCursor)
        self.wybor.setStyleSheet(combo_style)

        left_container.addWidget(self.wybor, 3)

        left_container.addStretch(10)


        # label do paska zakresu czasu na wykresie:
        self.time_label = QLabel("Zakres czasu na wykresie: 60 s", self)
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

        left_container.addStretch(10)


        main_container.addLayout(left_container, 1)


        #Tutaj trzeba zrobić wykres i go dodać do main_container

        # 4. Frame for a plot
        self.plot_container = QFrame()
        self.plot_container.setObjectName("plotFrame")   # styl tylko dla ramki, nie dla wykresu w środku
        self.plot_container.setStyleSheet("""
            #plotFrame {
                background-color: #0f3d24;      /* Kolor tła wykresu */
                border-radius: 20px;            /* Zaokrąglenie rogów kontenera */
                border: 2px solid #4ade80;      /* Obwódka */
            }
        """)

        # 5. Plot
        self.plot_widget = pyqtgraph.PlotWidget()
        self.plot_widget.setBackground("#0f3d24")    # ten sam kolor co ramka
        self.plot_widget.showAxis('left', True)
        self.plot_widget.showAxis('bottom', True)
        self.plot_widget.showGrid(x=True, y=True, alpha=0.2)
        self.plot_widget.setAntialiasing(True)
        self.styl_osi = {'color': 'white', 'font-size': '14pt'}
        self.plot_widget.setLabel('bottom', 'Czas [s]', **self.styl_osi)
        self.plot_widget.setLabel('left', 'Temperatura [°C]', **self.styl_osi)
        # ** rozpakowuje słownik na osobne argumenty, więc styl zapisujesz tylko raz. 
        self.plot_widget.setLimits(minYRange=2)
        self.plot_widget.setAutoVisible(y=True)
        for nazwa in ('left', 'bottom'):
            self.plot_widget.getAxis(nazwa).setPen('#4ade80')
            self.plot_widget.getAxis(nazwa).setTextPen('white')

        self.curve = self.plot_widget.plot(pen=pyqtgraph.mkPen(color=(255, 255, 255), width=2))

        plot_layout = QVBoxLayout(self.plot_container)     # layout wewnątrz ramki
        plot_layout.addWidget(self.plot_widget)

        main_container.addWidget(self.plot_container, 2)   # ramka obok lewego panelu
        main_layout.addLayout(main_container, 1)           # cały środek do okna


        # Tutaj się znajduje dolny kontainer

        buttom_layout = QHBoxLayout()          # bez argumentu, bo rodzicem będzie main_layout
        buttom_layout.setSpacing(20)

        # SAVE button
        self.save_button = QPushButton("SAVE", self)
        self.save_button.clicked.connect(self.zapisz_dane) 
        self.save_button.setFixedSize(200, 60)
        self.save_button.setFont(buttom_text_font)
        self.save_button.setStyleSheet(button_style)
        
        buttom_layout.addWidget(self.save_button, 1)
        buttom_layout.addStretch()

        # EXIT button 
        self.exit_button = QPushButton("EXIT", self)
        self.exit_button.clicked.connect(self.close) 
        self.exit_button.setFixedSize(200, 60)
        self.exit_button.setFont(buttom_text_font)
        self.exit_button.setStyleSheet(button_style)

        buttom_layout.addWidget(self.exit_button, 2)

        
        main_layout.addLayout(buttom_layout)

        page_layout.addLayout(main_layout, 1)  # treść zajmuje całe miejsce nad stopką


        # Stopka - pasek na całą szerokość okna, przyklejony do dolnej krawędzi
        self.authors_label = QLabel("Autorzy: Aleksander Wróbel, Kamil Czyżowicz", self)
        self.authors_label.setFont(small_font)
        self.authors_label.setFixedHeight(22)
        self.authors_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.authors_label.setStyleSheet("""
            color: #bbf7d0;                     /* Jasnozielony tekst */
            background-color: #0f3d24;          /* Ciemnozielone tło paska */
            border-top: 1px solid #4ade80;      /* Cienka linia oddzielająca stopkę */
        """)

        page_layout.addWidget(self.authors_label)



        # tworzymy gniazdo do nasłuchiwania danych z nadajnika
        self.gniazdo = QUdpSocket(self)
        self.gniazdo.bind(QHostAddress.SpecialAddress.Any, 5005)
        self.gniazdo.readyRead.connect(self.odbierz_dane)

        # Sygnał
        self.time_slider.valueChanged.connect(self.zmiana_zakresu)


    def zmiana_opcji_wykresu(self, tekst):
        #print("Wybrano:", tekst)
        match tekst:
            case "Temperatura":
                self.mode = "temp"
                self.plot_widget.setLabel('left', 'Temperatura [°C]', **self.styl_osi)
            case "Wilgotność":
                self.mode = "wilg"
                self.plot_widget.setLabel('left', 'Wilgotność [%]', **self.styl_osi)
            case "PM1.0":
                self.mode = "pm1.0"
                self.plot_widget.setLabel('left', 'Stężenie PM1.0 [µg/m³]', **self.styl_osi)
            case "PM2.5":
                self.mode = "pm2.5"
                self.plot_widget.setLabel('left', 'Stężenie PM2.5 [µg/m³]', **self.styl_osi)
            case "PM10":
                self.mode = "pm10"
                self.plot_widget.setLabel('left', 'Stężenie PM10 [µg/m³]', **self.styl_osi)
        

        self.rysuj_wykres()



    # Zapętlona funkcja zbierania danych
    def odbierz_dane(self):
        while self.gniazdo.hasPendingDatagrams():
            pakiet = self.gniazdo.receiveDatagram()
            self.data_pack = json.loads(bytes(pakiet.data()))
            
            print(self.data_pack)
            
            for klucz in self.dane:
                self.dane[klucz].append(self.data_pack[klucz])
            self.czas.append(time.time() - self.start)

            self.pokaz_dane()
            self.rysuj_wykres()

            
    def pokaz_dane(self):
        self.temp_label.setText(f"Temperatura: {self.dane["temp"][-1]:.2f} °C")
        self.wilg_label.setText(f"Wilgotność: {self.dane["wilg"][-1]:.2f} %")
        self.PM1_0_label.setText(f"PM1.0: {self.dane["pm1.0"][-1]:.2f} µg/m³")
        self.PM2_5_label.setText(f"PM2.5: {self.dane["pm2.5"][-1]:.2f} µg/m³")
        self.PM10_label.setText(f"PM10: {self.dane["pm10"][-1]:.2f} µg/m³")
        # pozostałe cztery analogicznie


    def rysuj_wykres(self):
        if not self.czas:      # brak danych, np. suwak ruszony przed pierwszym pakietem
            return
        
        n = self.time_slider.value()
        self.curve.setData(self.czas, self.dane[self.mode])
        poczatek = max(0, self.czas[-1] - n)
        zapas = 0.1 * n        # 10% zakresu wolnego miejsca po prawej
        self.plot_widget.setXRange(poczatek, poczatek + n + zapas, padding=0)

        
    def zmiana_zakresu(self, wartosc):
        self.time_label.setText(f"Zakres czasu na wykresie: {wartosc} s")
        self.rysuj_wykres()


    def zapisz_dane(self):
        if not self.czas:
            return
        okno = OknoZapisu(self.czas[-1], self)
        if okno.exec():        # True po Save, False po Cancel
            od, do = okno.zakres.value()      # zakres wybrany suwakiem
            tabela = pd.DataFrame({"czas": self.czas, **self.dane})
            tabela = tabela[(tabela["czas"] >= od) & (tabela["czas"] <= do)]


            # tutaj trzeba sobie z tej tabeli wybrać tylko te kolumny, które zaznaczył użytkownik
            kolumny = []
            nazwy = ("czas", "temp", "wilg", "pm1.0", "pm2.5", "pm10")
            for nazwa in nazwy:
                if okno.pola[nazwa].isChecked():
                    kolumny.append(nazwa)

            if not kolumny or tabela.empty:
                QMessageBox.information(self, "Zapis", "Brak danych do zapisania.")
                return
            tabela = tabela[kolumny].round(2)

            format_pliku = okno.wybor.currentText()
            sciezka, _ = QFileDialog.getSaveFileName(
                self, "Zapisz pomiary", f"pomiary.{format_pliku}", f"Pliki {format_pliku} (*.{format_pliku})")
            if not sciezka:        # użytkownik kliknął Anuluj
                return
            if not sciezka.endswith(f".{format_pliku}"):
                sciezka += f".{format_pliku}"      # gdy ktoś wpisze nazwę bez rozszerzenia
            
            try:
                if format_pliku == "xlsx":
                    tabela.to_excel(sciezka, index=False)
                elif format_pliku == "csv":
                    tabela.to_csv(sciezka, index=False)
                elif format_pliku == "json":
                    tabela.to_json(sciezka, index=False)
            except OSError as blad:
                QMessageBox.warning(self, "Zapis", f"Nie udało się zapisać pliku: {blad}")
            



class OknoZapisu(QDialog):
    def __init__(self, czas_max, parent=None):
        super().__init__(parent)

        self.setFixedSize(450, 550)
        self.setWindowTitle("Save data")
        self.setWindowFlag(Qt.WindowType.WindowMaximizeButtonHint, False)


        # Tło okna - szary gradient, od lewego dolnego do prawego górnego rogu
        gradient = QLinearGradient(0, 550, 450, 0)
        gradient.setColorAt(0.0, QColor("#25282a"))    # lewy dolny - ciemnoszary
        gradient.setColorAt(1.0, QColor("#53595d"))    # prawy górny - jaśniejszy szary

        palette = self.palette()
        palette.setBrush(QPalette.ColorRole.Window, QBrush(gradient))
        self.setPalette(palette)


        # Fonty:
        font = QFont("Segoe UI", 16)

        button_font = QFont("Segoe UI", 14)
        button_font.setBold(True)

        middle_font = QFont("Segoe UI", 12)


        layout = QVBoxLayout(self)
        layout.setContentsMargins(25, 20, 25, 20)
        layout.setSpacing(12)


        self.data_pick_label = QLabel("Wybierz dane do zapisu:", self)
        self.data_pick_label.setFont(font)
        self.data_pick_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.data_pick_label.setStyleSheet("color: white;")

        layout.addWidget(self.data_pick_label)


        # Ramka z kwadracikami - taka sama jak ramka z danymi w głównym oknie
        self.pola_frame = QFrame()
        self.pola_frame.setObjectName("polaFrame")
        self.pola_frame.setStyleSheet("""
            #polaFrame {
                background-color: rgba(15, 61, 36, 200);
                border: 2px solid #4ade80;
                border-radius: 15px;
            }
        """)

        pola_layout = QGridLayout(self.pola_frame)   # siatka: 3 wiersze, 2 kolumny
        pola_layout.setContentsMargins(20, 15, 20, 15)
        pola_layout.setVerticalSpacing(12)

        # Tworzenie check boxów do wyboru
        self.pola = {}
        nazwy = {"czas": "Czas", "temp": "Temperatura", "wilg": "Wilgotność", "pm1.0": "Stężenie PM1.0", "pm2.5": "Stężenie PM2.5", "pm10": "Stężenie PM10"}
        for i, (klucz, nazwa) in enumerate(nazwy.items()):
            pole = QCheckBox(nazwa)
            pole.setChecked(True)
            pole.setFont(middle_font)
            pole.setCursor(Qt.CursorShape.PointingHandCursor)
            pole.setStyleSheet(checkbox_style)
            pola_layout.addWidget(pole, i % 3, i // 3)   # wiersz, kolumna
            self.pola[klucz] = pole

        layout.addWidget(self.pola_frame)
        layout.addStretch()


        self.time_pick_label = QLabel("Wybierz zakres czasu do eksportu:", self)
        self.time_pick_label.setFont(font)
        self.time_pick_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.time_pick_label.setStyleSheet("color: white;")

        layout.addWidget(self.time_pick_label)

        self.zakres_label = QLabel()
        self.zakres_label.setFont(middle_font)
        self.zakres_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.zakres_label.setStyleSheet("color: #bbf7d0;")

        layout.addWidget(self.zakres_label)

        self.zakres = QRangeSlider(Qt.Orientation.Horizontal)
        self.zakres.setStyleSheet(slider_style + "QRangeSlider { qproperty-barColor: #4ade80; }")   # kolor paska między znacznikami
        self.zakres.setCursor(Qt.CursorShape.PointingHandCursor)
        self.zakres.valueChanged.connect(self.zmiana_zakresu)
        self.zakres.setRange(0, int(czas_max) + 1)
        self.zakres.setValue((0, int(czas_max) + 1))      # domyślnie cały zakres

        layout.addWidget(self.zakres)
        layout.addStretch()


        self.export_pick_label = QLabel("Wybierz rodzaj pliku do eksportu:", self)
        self.export_pick_label.setFont(font)
        self.export_pick_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.export_pick_label.setStyleSheet("color: white;")

        layout.addWidget(self.export_pick_label)


        self.wybor = QComboBox()
        self.wybor.setView(QListView())   # zwykła lista - dzięki temu działa styl ::item (hover, odstępy)
        self.wybor.addItems(["xlsx", "csv", "json"])
        self.wybor.setFont(font)
        self.wybor.view().setFont(middle_font)
        self.wybor.setFixedHeight(50)
        self.wybor.setCursor(Qt.CursorShape.PointingHandCursor)
        self.wybor.setStyleSheet(combo_style)

        layout.addWidget(self.wybor)
        layout.addStretch()


        # Przyciski na dole: SAVE po lewej, CANCEL po prawej (tak jak w głównym oknie)
        self.save_button = QPushButton("SAVE")
        self.save_button.clicked.connect(self.accept)

        self.cancel_button = QPushButton("CANCEL")
        self.cancel_button.clicked.connect(self.reject)

        for przycisk in (self.save_button, self.cancel_button):
            przycisk.setFixedSize(150, 50)
            przycisk.setFont(button_font)
            przycisk.setCursor(Qt.CursorShape.PointingHandCursor)
            przycisk.setStyleSheet(button_style)

        button_layout = QHBoxLayout()
        button_layout.addWidget(self.save_button)
        button_layout.addStretch()
        button_layout.addWidget(self.cancel_button)

        layout.addLayout(button_layout)


    def zmiana_zakresu(self, wartosc):
        od, do = wartosc
        self.zakres_label.setText(f"Od {od} s do {do} s")


app = QApplication(sys.argv)

window = AppWindow()
window.show()

app.exec()

