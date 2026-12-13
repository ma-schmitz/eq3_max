---
title: eQ-3 MAX! weiter nutzen
description: eQ-3 hat MAX! abgekündigt, die Cloud ist seit Juli 2023 abgeschaltet. Was das für Cube, Thermostate und Fensterkontakte heißt und wie sie lokal in Home Assistant weiterlaufen.
---

# eQ-3 MAX! weiter nutzen

Die Thermostate, Wandthermostate und Fensterkontakte von MAX! funktionieren weiter, auch nachdem eQ-3 die Produktreihe eingestellt hat. Sie brauchen keine Cloud, nur eine Zentrale, die ihr Funkprotokoll spricht. Diese Seite erklärt, was eingestellt wurde und welche Wege es mit Home Assistant gibt.

## Was eQ-3 eingestellt hat

Am 1. Juli 2020 hat eQ-3 MAX! offiziell abgekündigt und auf Homematic IP verwiesen
([Pressemitteilung](https://www.presseportal.de/en/download/document/5efc52643e00002dec62ebef-pi-wechsel-max-hmip.pdf)). Daraus:

- Die **Cloud für MAX!** lief bis zum **1. Juli 2023**. Seitdem gehen App und Fernzugriff über eQ-3 nicht mehr.
- **Lokale Bedienung und die Programmierung per PC** sollten laut eQ-3 auch danach möglich bleiben.
- Neue Geräte gab es über ELV nur noch, solange der Vorrat reichte. Gebraucht sind sie günstig zu bekommen.

Die Geräte selbst haben also kein Verfallsdatum. Was fehlt, ist eine gepflegte Zentrale.

## Die Wege mit Home Assistant

| Du hast … | Weg | Neu anlernen? |
|---|---|---|
| einen MAX! Cube mit Original-Firmware und bist zufrieden | Kern-Integration „MAX! Cube“ (`maxcube`): Einrichtung nur per YAML, keine Gerätekonfiguration, kein Anlernen in HA, in HA als „legacy“ eingestuft | nein |
| einen MAX! Cube und willst alles in Home Assistant | [Umstieg vom Cube](umstieg/cube.md): Der Cube wird ausgelesen, mit a-culfw geflasht und dient danach eq3_max als Funkmodul | nein |
| Homegear oder FHEM | [Umstieg von Homegear](umstieg/homegear.md) oder [von FHEM](umstieg/fhem.md) | nein |
| nur Geräte, keine Zentrale (oder einen defekten Cube) | einen [CUL-Stick](loslegen/hardware.md) besorgen oder ein [ESP32-Funkmodul bauen](loslegen/esp32-funkmodul.md) und die Geräte in eq3_max [anlernen](handbuch/anlernen.md) | ja |

Welche Funktionen welcher Weg bietet, zeigt der [Vergleich](vergleich.md).

## Häufige Fragen

??? question "Die MAX!-App zeigt nichts mehr an. Ist der Cube kaputt?"
    Wahrscheinlich nicht. Die App lief über die Cloud von eQ-3, und die ist seit Juli 2023 abgeschaltet. Der Cube regelt lokal weiter und lässt sich von Home Assistant ansprechen, entweder mit der Original-Firmware über die Kern-Integration oder geflasht über eq3_max.

??? question "Mein Cube ist defekt. Muss ich alles neu anlernen?"
    Die Geräte merken sich die Funkadresse ihrer Zentrale. Ist der Cube noch lesbar, nimmt der [Umstieg vom Cube](umstieg/cube.md) diese Adresse mit, und nichts muss neu angelernt werden. Lässt er sich gar nicht mehr auslesen, ist die Adresse verloren: Dann die Geräte zurücksetzen und in eq3_max neu anlernen. Ein nanoCUL am USB-Port der HA-Box oder ein ESP32 mit CC1101 ersetzt den Cube.

??? question "Lohnt sich das noch, oder sollte ich auf Homematic IP wechseln?"
    Funktionierende MAX!-Geräte wegzuwerfen ist teuer und unnötig. Mit eq3_max laufen sie lokal, ohne Cloud und ohne Zusatzdienst, mit Wochenprogrammen, Verknüpfungen und Gerätekonfiguration aus Home Assistant. Wer später ohnehin auf Homematic IP umsteigt, kann beides in Home Assistant nebeneinander betreiben und Raum für Raum tauschen.

??? question "Kann ich gebrauchte MAX!-Geräte dazukaufen?"
    Ja. Gebrauchte Thermostate und Fensterkontakte lassen sich nach einem Werksreset in eq3_max [anlernen](handbuch/anlernen.md), auch wenn sie vorher an einer anderen Zentrale hingen.
