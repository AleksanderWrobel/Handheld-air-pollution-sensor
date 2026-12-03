# Symulacja wysyłania danych z ESP32

# Będziemy używać wysyłu danych przy użyciu: UDP, czyli ESP32, będzie wysyłać dane bez pośrednio na adres IP komputera, będąc jednocześnie podłaczone do wifi z hotspotu, bo na wifi aghowym, nie będzie to działać


import socket
import json
import random as rd
import time

adress = "127.0.0.1"  # to trzeba ustawić pod urządzenie
port = 5005

# Start values:
temp = 21.8
wilg = 45.1
PM1_0 = 8.2
PM2_5 = 12.1
PM10 = 18.7

gniazdo = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

while True:
    dane = {"temp": round(temp, 2), "wilg": round(wilg, 2), "pm1.0": round(PM1_0, 2), "pm2.5": round(PM2_5, 2), "pm10": round(PM10, 2)}

    gniazdo.sendto(json.dumps(dane).encode(), (adress, port))
    
    # Aktualizacja wartości:
    temp += rd.uniform(-0.1, 0.1)
    wilg += rd.uniform(-0.1, 0.1)
    PM1_0 += rd.uniform(-0.1, 0.1)
    PM2_5 += rd.uniform(-0.1, 0.1)
    PM10 += rd.uniform(-0.1, 0.1)

    time.sleep(1)

    print(dane)


