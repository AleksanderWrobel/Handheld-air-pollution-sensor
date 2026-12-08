// =====================================================================
//  Odczyt czujnika pylu PMS5003 na XIAO ESP32-S3
//
//  Podlaczenie:
//    PMS5003 VCC -> 5V      (wentylator czujnika potrzebuje 5 V)
//    PMS5003 GND -> GND
//    PMS5003 TX  -> D0      (dane z czujnika, logika 3,3 V - bezpieczne)
//
//  Czujnik sam wysyla ramke 32 bajtow mniej wiecej co 1 s (9600 bodow).
//  Wyniki leca na port szeregowy USB:  pio device monitor
//
//  Pelny program calego ukladu lezy w pelny_uklad/main_pelny_uklad.cpp
// =====================================================================

#include <Arduino.h>



const int PIN_PMS_RX = D0;  // tu wchodzi TX czujnika

// Wartosci z jednej ramki PMS5003
struct PomiarPM {
  uint16_t pm1, pm25, pm10;          // stezenie "atmosferyczne" [ug/m3]
  uint16_t pm1_cf1, pm25_cf1, pm10_cf1;  // stezenie "standardowe" CF=1 [ug/m3]
  uint16_t n03, n05, n10, n25, n50, n100;  // liczba czastek > X um w 0,1 l powietrza
};

// Sklada ramke bajt po bajcie. Zwraca true, gdy odebrano poprawna ramke.
// Format ramki: 0x42 0x4D, dlugosc (2 B), 13 wartosci po 2 B, suma kontrolna (2 B)
bool czytajPms(Stream &s, PomiarPM &wynik) {
  static uint8_t buf[32];
  static uint8_t idx = 0;

  while (s.available()) {
    uint8_t b = s.read();

    // szukamy naglowka 0x42 0x4D
    if (idx == 0 && b != 0x42) continue;
    if (idx == 1 && b != 0x4D) { idx = (b == 0x42) ? 1 : 0; continue; }

    buf[idx++] = b;
    if (idx < 32) continue;
    idx = 0;

    // suma kontrolna = suma bajtow 0..29
    uint16_t suma = 0;
    for (int i = 0; i < 30; i++) suma += buf[i];
    uint16_t sumaRamki = (buf[30] << 8) | buf[31];
    if (suma != sumaRamki) {
      Serial.println("Blad sumy kontrolnej - ramka odrzucona");
      return false;
    }

    auto slowo = [&](int i) { return (uint16_t)((buf[i] << 8) | buf[i + 1]); };
    wynik.pm1_cf1  = slowo(4);
    wynik.pm25_cf1 = slowo(6);
    wynik.pm10_cf1 = slowo(8);
    wynik.pm1      = slowo(10);
    wynik.pm25     = slowo(12);
    wynik.pm10     = slowo(14);
    wynik.n03      = slowo(16);
    wynik.n05      = slowo(18);
    wynik.n10      = slowo(20);
    wynik.n25      = slowo(22);
    wynik.n50      = slowo(24);
    wynik.n100     = slowo(26);
    return true;
  }
  return false;
}



void setup() {
  Serial.begin(115200);
  // Nie czekaj na komputer - bez tego przy zamknietym monitorze program staje
  Serial.setTxTimeoutMs(0);

  // UART1: tylko odbior z czujnika na D0, nadawanie wylaczone (-1)
  Serial1.begin(9600, SERIAL_8N1, PIN_PMS_RX, -1);

  delay(1000);
  Serial.println("Start odczytu PMS5003 (TX czujnika -> D0)");
}

void loop() {
  static PomiarPM pm;
  static unsigned long ostatniaRamka = 0;
  static unsigned long ostatniKomunikat = 0;

  if (czytajPms(Serial1, pm)) {
    ostatniaRamka = millis();
    Serial.printf("PM1.0=%3u  PM2.5=%3u  PM10=%3u ug/m3   |  czastki/0.1l: >0.3um=%u >2.5um=%u >10um=%u\n",
                  pm.pm1, pm.pm25, pm.pm10, pm.n03, pm.n25, pm.n100);
  }

  // Ostrzezenie, gdy przez 3 s nie przyszla zadna ramka
  if (millis() - ostatniaRamka > 3000 && millis() - ostatniKomunikat > 3000) {
    ostatniKomunikat = millis();
    Serial.println("Brak danych z czujnika - sprawdz zasilanie 5V, GND i polaczenie TX -> D0");
  }
}
