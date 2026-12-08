// =====================================================================
//  Czujnik zanieczyszczenia powietrza - program testowy calego ukladu
//  XIAO ESP32-S3 + PMS5003 + DHT22/DHT11 + LCD1602 (przez 74HC595)
//  + pasek 3 diod WS2812 + przelacznik trybow + 2 przyciski
//
//  Biblioteki (Library Manager): LiquidCrystal_74HC595,
//  DHT sensor library, Adafruit NeoPixel
// =====================================================================

#include <Arduino.h>
#include <LiquidCrystal_74HC595.h>
#include <DHT.h>
#include <Adafruit_NeoPixel.h>

// ---------------- Piny ----------------
const int PIN_SR_DS    = D0;   // 74HC595 DS
const int PIN_SR_SHCP  = D1;   // 74HC595 SHCP
const int PIN_SR_STCP  = D2;   // 74HC595 STCP
const int PIN_LEDS     = D3;   // pasek WS2812 DIN
const int PIN_BTN_VIEW = D6;   // przycisk 1: widok (wszystko / jedna wartosc)
const int PIN_PMS_RX   = D7;   // PMS5003 TX -> tu
const int PIN_DHT      = D8;   // DHT data
const int PIN_MODE     = D9;   // przelacznik trybu
const int PIN_BTN_NEXT = D10;  // przycisk 2: nastepna wartosc

// W Wokwi DHT22, na prawdziwym sprzecie zmien na DHT11
#define DHT_TYPE DHT22

// ---------------- Urzadzenia ----------------
// DS, SHCP, STCP, a potem wyjscia rejestru Q dla RS, E, D4, D5, D6, D7
LiquidCrystal_74HC595 lcd(PIN_SR_DS, PIN_SR_SHCP, PIN_SR_STCP, 0, 1, 2, 3, 4, 5);
DHT dht(PIN_DHT, DHT_TYPE);
Adafruit_NeoPixel leds(3, PIN_LEDS, NEO_GRB + NEO_KHZ800);

// ---------------- Dane pomiarowe ----------------
struct Pomiary {
  uint16_t pm1 = 0, pm25 = 0, pm10 = 0;
  float temp = NAN, hum = NAN;
  unsigned long ostatniPms = 0;   // millis() ostatniej poprawnej ramki PMS
  bool sapms = false;             // czy przyszla juz jakakolwiek ramka
} pom;

// ---------------- Stan interfejsu ----------------
bool trybZdalny = false;    // false = tryb ekranu, true = tryb zdalny (laptop)
bool widokWszystko = true;  // true = wszystkie wartosci, false = jedna
int  wybranaWartosc = 0;    // 0..4: PM1.0, PM2.5, PM10, temperatura, wilgotnosc

const char *NAZWY[5] = {"PM1.0", "PM2.5", "PM10", "Temperatura", "Wilgotnosc"};

// ---------------- Odczyt PMS5003 ----------------
// Sklada 32-bajtowa ramke z UART; true gdy przyszla poprawna ramka
bool czytajPms(Stream &s) {
  static uint8_t buf[32];
  static uint8_t idx = 0;

  while (s.available()) {
    uint8_t b = s.read();
    if (idx == 0 && b != 0x42) continue;
    if (idx == 1 && b != 0x4D) { idx = 0; continue; }

    buf[idx++] = b;
    if (idx < 32) continue;
    idx = 0;

    uint16_t suma = 0;
    for (int i = 0; i < 30; i++) suma += buf[i];
    if (suma != ((buf[30] << 8) | buf[31])) return false;

    pom.pm1  = (buf[10] << 8) | buf[11];
    pom.pm25 = (buf[12] << 8) | buf[13];
    pom.pm10 = (buf[14] << 8) | buf[15];
    pom.ostatniPms = millis();
    pom.sapms = true;
    return true;
  }
  return false;
}

// ---------------- Przyciski z eliminacja drgan stykow ----------------
struct Przycisk {
  int pin;
  bool stabilny = HIGH;
  bool ostatni = HIGH;
  unsigned long czasZmiany = 0;

  // zwraca true w chwili wcisniecia (zbocze HIGH -> LOW)
  bool wcisniety() {
    bool odczyt = digitalRead(pin);
    if (odczyt != ostatni) { ostatni = odczyt; czasZmiany = millis(); }
    if (millis() - czasZmiany > 30 && odczyt != stabilny) {
      stabilny = odczyt;
      return stabilny == LOW;
    }
    return false;
  }
};

Przycisk btnView{PIN_BTN_VIEW};
Przycisk btnNext{PIN_BTN_NEXT};
Przycisk przelacznik{PIN_MODE};

// ---------------- Wyswietlacz ----------------
// Wypisuje linie dopelniona spacjami do 16 znakow (bez migania jak przy clear())
void linia(int nr, const char *tekst) {
  char buf[17];
  snprintf(buf, sizeof(buf), "%-16s", tekst);
  lcd.setCursor(0, nr);
  lcd.print(buf);
}

void rysujEkran() {
  char l1[24], l2[24];

  if (!pom.sapms) {
    linia(0, "Czujnik PM...");
    linia(1, "czekam na dane");
    return;
  }

  if (widokWszystko) {
    snprintf(l1, sizeof(l1), "PM %u/%u/%u", pom.pm1, pom.pm25, pom.pm10);
    if (isnan(pom.temp)) snprintf(l2, sizeof(l2), "T --   H --");
    else snprintf(l2, sizeof(l2), "T%.1fC  H%.0f%%", pom.temp, pom.hum);
  } else {
    snprintf(l1, sizeof(l1), "%d/5 %s", wybranaWartosc + 1, NAZWY[wybranaWartosc]);
    switch (wybranaWartosc) {
      case 0: snprintf(l2, sizeof(l2), "%u ug/m3", pom.pm1);  break;
      case 1: snprintf(l2, sizeof(l2), "%u ug/m3", pom.pm25); break;
      case 2: snprintf(l2, sizeof(l2), "%u ug/m3", pom.pm10); break;
      case 3:
        if (isnan(pom.temp)) snprintf(l2, sizeof(l2), "-- C");
        else snprintf(l2, sizeof(l2), "%.1f C", pom.temp);
        break;
      default:
        if (isnan(pom.hum)) snprintf(l2, sizeof(l2), "-- %%");
        else snprintf(l2, sizeof(l2), "%.0f %%", pom.hum);
        break;
    }
  }
  linia(0, l1);
  linia(1, l2);
}

// ---------------- Diody ----------------
// Dioda 0: stan czujnika PM (zielony = dane OK, zolty = czekam, czerwony = brak danych > 5 s)
// Dioda 1: tryb ekranu (niebieski)
// Dioda 2: tryb zdalny (fioletowy)
void ustawDiody() {
  uint32_t status;
  if (!pom.sapms)                                status = leds.Color(25, 16, 0);
  else if (millis() - pom.ostatniPms > 5000)     status = leds.Color(25, 0, 0);
  else                                           status = leds.Color(0, 25, 0);

  leds.setPixelColor(0, status);
  leds.setPixelColor(1, trybZdalny ? 0 : leds.Color(0, 0, 255/10));
  leds.setPixelColor(2, trybZdalny ? leds.Color(180/10, 0, 255/10) : 0);
  leds.show();
}

// ---------------- Program glowny ----------------
void setup() {
  Serial.begin(115200);
  Serial1.begin(9600, SERIAL_8N1, PIN_PMS_RX, -1);  // PMS5003: tylko odbior

  pinMode(PIN_BTN_VIEW, INPUT_PULLUP);
  pinMode(PIN_BTN_NEXT, INPUT_PULLUP);
  pinMode(PIN_MODE, INPUT_PULLUP);

  lcd.begin(16, 2);
  dht.begin();
  leds.begin();
  leds.setBrightness(4);

  trybZdalny = (digitalRead(PIN_MODE) == LOW);
  przelacznik.stabilny = przelacznik.ostatni = digitalRead(PIN_MODE);

  linia(0, "Czujnik PM");
  linia(1, "SKNF Bozon");
  Serial.println("Start. Format danych: pm1,pm25,pm10,temp,hum");
  delay(1500);
}

void loop() {
  // 1. Odczyt czujnika PM (co ok. 1 s przychodzi ramka)
  if (czytajPms(Serial1)) {
    if (trybZdalny) {
      // Tymczasowo przez USB; pozniej w tym miejscu wysylka przez WiFi
      Serial.printf("%u,%u,%u,%.1f,%.1f\n", pom.pm1, pom.pm25, pom.pm10, pom.temp, pom.hum);
    } else {
      Serial.printf("PM1.0=%u PM2.5=%u PM10=%u  T=%.1f H=%.0f\n",
                    pom.pm1, pom.pm25, pom.pm10, pom.temp, pom.hum);
    }
  }

  // 2. Odczyt DHT co 2 s (czujnik nie pozwala czesciej)
  static unsigned long ostatniDht = 0;
  if (millis() - ostatniDht >= 2000) {
    ostatniDht = millis();
    float t = dht.readTemperature();
    float h = dht.readHumidity();
    if (!isnan(t) && !isnan(h)) { pom.temp = t; pom.hum = h; }
  }

  // 3. Przelacznik trybu (reaguje na obie zmiany)
  przelacznik.wcisniety();
  bool nowyTryb = (przelacznik.stabilny == LOW);
  if (nowyTryb != trybZdalny) {
    trybZdalny = nowyTryb;
    Serial.println(trybZdalny ? "== Tryb ZDALNY ==" : "== Tryb EKRANU ==");
  }

  // 4. Przyciski
  if (btnView.wcisniety()) widokWszystko = !widokWszystko;
  if (btnNext.wcisniety() && !widokWszystko) wybranaWartosc = (wybranaWartosc + 1) % 5;

  // 5. Odswiezanie ekranu i diod co 200 ms
  static unsigned long ostatniEkran = 0;
  if (millis() - ostatniEkran >= 200) {
    ostatniEkran = millis();
    rysujEkran();
    ustawDiody();
  }
}