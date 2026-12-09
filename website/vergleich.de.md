---
title: Vergleich
description: eq3_max im Vergleich mit der Integration „MAX! Cube“, Homegear, FHEM und MAX-via-Cul – welcher Weg zu wem passt.
---

# eq3_max im Vergleich

Es gibt mehrere Wege, eQ-3-MAX!-Geräte mit Home Assistant zu betreiben. Diese Seite vergleicht sie
so fair wie möglich – Stand Dezember 2026. Ist etwas falsch oder veraltet, bitte in den
[Diskussionen](https://github.com/ma-schmitz/eq3_max/discussions) melden.

## Die Wege im Überblick

| | Funkhardware | Was läuft wo |
|---|---|---|
| **eq3_max** | CUL-Stick (USB oder Netzwerk) oder ein mit a-culfw geflashter MAX! Cube | Eine Integration in Home Assistant, die das MAX!-Funkprotokoll selbst spricht |
| **„MAX! Cube“ (HA-Kern, `maxcube`)** | MAX! Cube mit Original-Firmware von eQ-3 | Der Cube ist die Zentrale, Home Assistant fragt ihn übers Netz ab |
| **Homegear + `homematic`** | CUL-Stick | Homegear als eigener Dienst, angebunden über die Legacy-Integration `homematic` |
| **FHEM** | CUL-Stick oder geflashter Cube | FHEM als eigenes Hausautomationssystem, Home Assistant höchstens daneben |
| **[MAX-via-Cul](https://github.com/thnow/MAX-via-Cul)** | CUL/CUNO oder ein mit a-culfw geflashter MAX! Cube | Eine Integration in Home Assistant wie eq3_max – ein Schwesterprojekt |

## Funktionen

Homegear und FHEM sind eigene Systeme mit eigenen Werkzeugen und fehlen deshalb hier.

| | eq3_max | MAX! Cube (Kern) | MAX-via-Cul |
|---|:-:|:-:|:-:|
| Einrichtung in der Oberfläche | ✓ | – (YAML) | ✓ |
| Läuft mit der Original-Firmware des Cubes | – | ✓ | – |
| Neue Geräte in Home Assistant anlernen | ✓ | – (eQ-3-Software) | ✓ |
| Gerätekonfiguration (Komfort, Eco, Offset, Fenster, Boost …) | ✓ | – | ✓ |
| Wochenprogramme bearbeiten | ✓ | – | ✓ |
| Verknüpfungen zwischen Geräten | ✓ | – | ✓ |
| Fensterkontakt / Wandthermostat aus einem beliebigen HA-Sensor | ✓ | – | ✓ |
| Mehrere Funkmodule mit **einer** Zentralen-Adresse | ✓ | – | – (ein Eintrag je CUL) |
| Sendezeit-Sensor und 1-%-Bremse | ✓ | – | ✓ (Sendebudget) |
| Eigene Seite und Dashboard-Karte | ✓ | – | ✓ (mehrere Karten) |
| Urlaub | Preset „Abwesend“ + [Blaupause](handbuch/blaupausen.md) | Preset „Abwesend“ | ✓ (eigene Karte) |
| Sommerbetrieb (Ventile auf oder aus) | – | – | ✓ |
| Sensor Wärmebedarf | ✓ | – | – |
| Sprachen | DE, EN, NL | HA-Sprachen | DE, EN |
| Lizenz | MIT | Apache 2.0 (HA-Kern) | GPL-3.0 |

## Umsteigen ohne Neuanlernen

MAX!-Geräte merken sich ihre Zentrale. Wer neu anlernt, muss mit der Leiter an jedes Thermostat und
jede Verknüpfung neu einrichten. Hier unterscheidet sich eq3_max:

| Herkunft | eq3_max | MAX-via-Cul |
|---|---|---|
| **Homegear** | übernimmt Kopplungen, Verknüpfungen und Entity-IDs ([Anleitung](umstieg/homegear.md)) | neu anlernen |
| **FHEM** | übernimmt Kopplungen, Verknüpfungen und Wochenprogramme ([Anleitung](umstieg/fhem.md)) | neu anlernen |
| **MAX! Cube (original)** | liest den Cube aus, flasht ihn im Browser, behält die Entity-IDs der Integration „MAX! Cube“ ([Anleitung](umstieg/cube.md)) – *neu in 0.12.0, Tester gesucht* | neu anlernen |

## Welcher Weg passt zu wem?

- **Du betreibst einen Original-Cube und bist zufrieden:** Die Kern-Integration „MAX! Cube“ läuft,
  solange der Cube läuft. eQ-3 entwickelt MAX! nicht mehr weiter; fällt der Cube oder seine Software
  aus, gibt es keinen Weg zurück – der [Umstieg auf eq3_max](umstieg/cube.md) nimmt deine Einrichtung mit.
- **Du kommst von Homegear, FHEM oder einem Cube und willst deine Kopplungen behalten:** eq3_max.
- **Du fängst mit einem CUL neu an:** eq3_max und MAX-via-Cul passen beide. MAX-via-Cul hat fertige
  Karten für Wochenprogramm, Urlaub und Sommerbetrieb; eq3_max hat die eigene Seite, die
  Thermostatkarte, mehrere Funkmodule unter einer Adresse und den Wärmebedarf. Probier das aus,
  dessen Bilder dir besser gefallen – beide laufen lokal und kostenlos.
