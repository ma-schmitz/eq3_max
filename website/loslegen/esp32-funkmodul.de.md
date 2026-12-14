---
title: ESP32-Funkmodul bauen
description: Bauanleitung für ein eq3_max-Funkmodul aus ESP32 und CC1101 – Teile, Verkabelung, ESPHome, Einbinden in eq3_max.
---

# ESP32-Funkmodul bauen

Ein ESP32 mit einem CC1101-Funkmodul ersetzt Stick oder Cube: Er hängt per WLAN am Netz und
spricht für eq3_max dasselbe wie ein geflashter Cube (Port 2323). Als **Hauptmodul** kann er mehr:
Er quittiert selbst für die [virtuellen Geräte](../handbuch/virtuelle-geraete.md), so geht der
virtuelle Wandthermostat auch ohne USB-Stick. Die Firmware ist ESPHome mit der Komponente
`eq3_max_radio` aus diesem Repository.

**Aufwand:** etwa eine Stunde. Gelötet wird höchstens an den Stiftleisten; mit Steckbrücken
(Dupont-Kabeln) geht es ganz ohne Lötkolben.

!!! note "Erprobt ist bisher die ESP32-CAM"
    Für den Test lag nur eine ESP32-CAM bereit, damit ist die Komponente im Dauerbetrieb erprobt.
    DevKit und S3 nutzen die üblichen SPI-Pins ihres Chips und dieselbe Komponente, sind aber noch
    nicht am Gerät getestet – Rückmeldungen gern in den
    [Diskussionen](https://github.com/ma-schmitz/eq3_max/discussions).

## 1. Teile

| Teil | Worauf achten |
|---|---|
| ESP32 | klassisches DevKit (ESP32-WROOM), ESP32-S3 (DevKitC-1 und Nachbauten, S3-Zero) oder ESP32-CAM (AI-Thinker) |
| CC1101-Modul | die **868-MHz-Ausführung**. Die häufigere 433-MHz-Ausführung sieht gleich aus, empfängt MAX! aber nicht – auf Aufdruck oder Angebot achten |
| Antenne | für 868 MHz; meist liegt eine Feder- oder Stabantenne bei |
| 8 Steckbrücken | Buchse–Buchse, möglichst kurz |
| USB-Netzteil und -Kabel | 5 V, ein einfaches Handy-Netzteil genügt |
| nur ESP32-CAM: USB-Seriell-Adapter | zum ersten Flashen (die CAM hat keinen USB-Anschluss) |

## 2. Verkabeln

![CC1101 an ESP32](../assets/esp32/verkabelung.svg)

| CC1101 | ESP32 DevKit | ESP32-S3 | ESP32-CAM |
|---|---|---|---|
| VCC | 3V3 | 3V3 | 3V3 |
| GND | GND | GND | GND neben IO0 |
| SCK | GPIO18 | GPIO12 | IO14 |
| MOSI | GPIO23 | GPIO11 | IO13 |
| MISO | GPIO19 | GPIO13 | IO12 |
| CSN | GPIO5 | GPIO10 | IO15 |
| GDO0 | GPIO26 | GPIO4 | IO2 |
| GDO2 | frei | frei | frei |

!!! danger "Nur 3,3 V an den CC1101"
    VCC des CC1101 an **3V3**, nie an 5V – 5 V zerstören das Modul.

- **ESP32-CAM:** Der Pin mit der Aufschrift **GND/R** ist auf vielen Boards keine Masse. Den GND-Pin
  neben IO0 nehmen. Kamera und SD-Karte nicht einstecken.
- **ESP32-S3:** Die Pins 0, 3, 45, 46 (Startverhalten), 19/20 (USB), 26–37 (Flash und PSRAM),
  43/44 (Konsole) und den Pin der RGB-LED nicht verwenden. Die Tabelle oben vermeidet sie.
- Steckbrücken kurz halten und die Antenne nicht direkt am ESP entlangführen.

## 3. Firmware aufspielen

1. In Home Assistant das Add-on **ESPHome Device Builder** installieren (oder ESPHome auf einem
   anderen Rechner).
2. **Neues Gerät** anlegen, Name z. B. `eq3-max-radio`, Typ passend zum Board.
3. Den Inhalt des passenden Beispiels übernehmen:
   [`esp32.yaml`](https://github.com/ma-schmitz/eq3_max/blob/main/esphome/examples/esp32.yaml),
   [`esp32-s3.yaml`](https://github.com/ma-schmitz/eq3_max/blob/main/esphome/examples/esp32-s3.yaml) oder
   [`esp32-cam.yaml`](https://github.com/ma-schmitz/eq3_max/blob/main/esphome/examples/esp32-cam.yaml).
   Die Komponente holt ESPHome selbst aus diesem Repository (`external_components`, `ref: v0.13.1`).
4. Unter **Secrets** WLAN-Name und -Passwort sowie Schlüssel für `api_key` und `ota_password`
   eintragen (ESPHome schlägt beim Anlegen eines Geräts selbst einen API-Schlüssel vor).
5. **Installieren.** Das erste Mal per USB am Rechner („Plug into this computer“), danach geht
   jede weitere Installation über WLAN.
   - **ESP32-CAM:** über den USB-Seriell-Adapter (TX↔RX, RX↔TX, GND, **5 V an den 5-V-Pin der CAM**
     – der 3,3-V-Ausgang des Adapters ist zu schwach). Zum Flashen IO0 mit GND verbinden und kurz
     Reset drücken; danach die Brücke wieder entfernen.

Zwei Einstellungen in den Beispielen müssen bleiben:

- `reboot_timeout: 0s` unter `api:` – sonst startet ESPHome das Modul alle 15 Minuten neu, solange
  es nicht als ESPHome-Gerät in Home Assistant eingebunden ist. eq3_max spricht über Port 2323, nicht
  über die ESPHome-API.
- `power_save_mode: none` beim WLAN – hält die Quittungen schnell (gemessen: 21 ms nach dem
  Telegramm).

## 4. Prüfen

Im ESPHome-Log (Schaltfläche **Logs**) erscheint nach dem Start etwa:

```text
[C][eq3_max_radio]: eq3_max_radio 0.13.1:
[C][eq3_max_radio]:   CC1101-Version: 0x14
[I][eq3_max_radio]: wartet auf eq3_max an Port 2323
```

Steht dort **„CC1101 antwortet nicht“**, stimmt die Verkabelung nicht (meist MISO, CSN oder 3,3 V)
oder eine Lötstelle am Modul ist schlecht. Sobald ein Thermostat sendet, zeigt das Log
(Stufe DEBUG) jedes Telegramm mit Absender, Empfänger, Signalstärke und Frequenzabweichung.
Die Meldungen der Komponente sind derzeit deutsch.

Die Beispiele bringen außerdem den Sensor **Uptime** mit (Zeit seit dem letzten Start). Fällt er in
Home Assistant auf null, ist das Modul neu gestartet – etwa bei wackliger Stromversorgung.

## 5. In eq3_max einbinden

Die Geräte bleiben angelernt: Auch der ESP sendet mit der Zentralen-Adresse von eq3_max.

- **Als weiteres Funkmodul** (zum Ausprobieren empfohlen): Optionen → **Funkmodule** →
  **„Netzwerk-CUL hinzufügen“**, Host = IP des ESP, Port 2323. Danach einzelne Geräte über ihre
  Auswahl „Funkmodul“ dem ESP zuweisen, siehe [Mehrere Funkmodule](../handbuch/funkmodule.md).
- **Als Hauptmodul:** Optionen → **„Verbindung ändern“**, Host = IP des ESP, Port 2323. Nur dann
  quittiert der ESP für die virtuellen Geräte. Die Thermostate eines virtuellen Wandthermostats
  müssen dann am Hauptmodul hängen.

„Im Netzwerk suchen“ findet den ESP ebenfalls. Im Router dem ESP am besten eine feste IP-Adresse
geben.

## Gut zu wissen

- **Funkbudget:** Der ESP führt sein Sendeguthaben wie ein Cube (Vorrat 36 s, nach dem Start 18 s)
  und lehnt das Senden ab, wenn es leer ist (`LOVF`). Die Bremse in eq3_max bleibt an.
- **Eine Verbindung:** Der ESP nimmt nur eine Verbindung auf Port 2323 an; eine neue verdrängt die
  alte, eq3_max verbindet danach von selbst neu.
- **Virtuelle Geräte:** Als Hauptmodul quittiert der ESP aus einer Tabelle, die eq3_max nach jedem
  Verbindungsaufbau schickt. Sie fasst bis zu 32 virtuelle Geräte. Als Zusatzmodul quittiert der
  ESP nicht.
- **Sicherheit:** Port 2323 hat – wie beim Cube – kein Passwort. Den ESP nur im Heimnetz betreiben.
- **Lizenz:** Die Komponente steht unter MIT wie eq3_max. Die gebaute Firmware enthält ESPHome
  (GPL-3.0); für den eigenen Gebrauch ändert das nichts.
- **esphome-max** nutzt dieselbe Hardware, ist aber ein eigenes System mit eigener Integration;
  dort müssen angelernte Geräte neu angelernt werden. Siehe [Vergleich](../vergleich.md).
