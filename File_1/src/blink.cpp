// =====================================================================
//  Test plytki XIAO ESP32-S3: miganie wbudowana dioda (pomaranczowa,
//  GPIO21) + komunikaty na porcie szeregowym.
//  Uwaga: dioda swieci przy stanie LOW (logika odwrocona).
//
//  Wgrywanie:  pio run -e blink -t upload
//  Monitor:    pio device monitor
// =====================================================================

#include <Arduino.h>

const int PIN_LED = LED_BUILTIN;  // GPIO21 na XIAO ESP32-S3

void setup() {
  Serial.begin(115200);
  // Nie czekaj, az komputer odbierze dane. Bez tego, gdy monitor portu jest
  // zamkniety, kazdy printf blokuje program na ~2 s.cl
  Serial.setTxTimeoutMs(0);
  pinMode(PIN_LED, OUTPUT);
}

void loop() {
  static unsigned long licznik = 0;

  digitalWrite(PIN_LED, LOW);   // wlacz
  delay(100);
  digitalWrite(PIN_LED, HIGH);  // wylacz
  delay(100);

  Serial.printf("Mrug nr %lu, czas od startu: %lu ms\n", ++licznik, millis());
}
