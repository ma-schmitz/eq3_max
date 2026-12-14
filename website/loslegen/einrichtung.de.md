# Einrichtung

Einstellungen → Geräte & Dienste → **Integration hinzufügen** → „eQ-3 MAX!“. Der Dialog
fragt der Reihe nach:

## 1. Verbindung

=== "USB-Stick"

    Den Stick unter `/dev/serial/by-path/…` wählen. **Nie `by-id`**: viele CUL-Sticks
    haben keine Seriennummer, zwei gleiche Sticks wären darüber nicht zu unterscheiden.

=== "Im Netzwerk suchen (ab 0.7.0)"

    Fragt alle Adressen im Netz von Home Assistant auf Port **2323** ab (höchstens 254,
    wenige Sekunden) und listet, was als culfw antwortet, mit Adresse und Firmware-Kennung,
    etwa `192.0.2.60 – V 1.26.08 a-culfw … CUBe`. Auswählen, weiter. Bereits eingerichtete
    Module fehlen in der Liste. Nicht gefunden wird ein Modul in einem anderen Netz (VLAN)
    oder mit geändertem Port; dafür gibt es die Eingabe von Hand.

    Auch ein **ESP32 mit CC1101** (ESPHome-Komponente `eq3_max_radio`, ab 0.13.0) wird so
    gefunden; er antwortet mit `V 0.13.0 eq3_max_radio caps=zv`. Bauanleitung:
    [ESP32-Funkmodul bauen](esp32-funkmodul.md).

    Einen **geflashten MAX! Cube meldet Home Assistant auch von selbst** unter
    Einstellungen → Geräte & Dienste → „Entdeckt“ (er ist an seiner Netzwerkadresse
    `00:80:41:…` zu erkennen). Gibt es schon einen Eintrag eQ-3 MAX!, lässt sich der Cube
    dort gleich als weiteres Funkmodul hinzufügen.

=== "Netzwerk: Adresse eingeben"

    Host (nur Name oder IP, kein `http://`) und Port, Standard **2323**. Bevor es
    weitergeht, sendet der Dialog `V`; antwortet binnen 5 s keine culfw, erscheint
    „Dort antwortet keine culfw“.

## 2. Zentralen-Adresse

Sechs Hexziffern, Standard `C0FFEE`. MAX!-Geräte merken sich die Adresse ihrer Zentrale.

!!! important "Beim Umzug die bisherige Adresse übernehmen"
    Wer von Homegear, FHEM oder dem Cube kommt, trägt **dieselbe Adresse** ein wie bisher. Dann muss
    kein Gerät neu angelernt werden. Wie man sie findet, steht unter
    [Von Homegear](../umstieg/homegear.md#vorbereiten), [Von FHEM](../umstieg/fhem.md) bzw.
    [Vom MAX! Cube](../umstieg/cube.md).

## 3. Geräte übernehmen

| Quelle | Wann |
|---|---|
| **JSON** | Exportdatei aus Homegear, FHEM (`tools/fhem_export.py`), dem MAX! Cube (`tools/cube_export.py`) oder einer früheren Installation (empfohlen beim Umzug) |
| **Homegear** | Homegear direkt abfragen, solange es noch läuft |
| **keine** | Neuinstallation, Geräte werden danach [angelernt](../handbuch/anlernen.md) |

Die Entity-IDs der bisherigen `homematic`-Integration bleiben dabei erhalten.

## Optionen

Später unter **Konfigurieren**:

| Menüpunkt | Inhalt |
|---|---|
| Einstellungen | „Sendezeit auf 36 s pro Stunde begrenzen“ (je Modul, bei neuen Einträgen an), „Urlaubstemperatur“ (18,0 °C) und „Urlaubsdauer (Stunden)“ (24 h), ab 0.8.0 die Freigaben für Benutzer ohne Admin-Rechte, ab 0.9.1 die Anzeige von 4,5 und 30,5 °C als „Off“ und „On“ |
| Verbindung ändern | USB ↔ Netzwerk oder anderer Port/Host, ohne die Integration neu anzulegen |
| Funkmodule | weitere Funkmodule (Stick, Cube, ESP32) hinzufügen und entfernen, siehe [Mehrere Funkmodule](../handbuch/funkmodule.md) |

Eine geänderte Verbindung wird wie bei der Einrichtung mit `V` geprüft und lädt die
Integration neu; die Einstellungen wirken ohne Neustart.

!!! tip "Läuft alles?"
    Dann freut sich das Projekt über einen [⭐ auf GitHub](https://github.com/ma-schmitz/eq3_max).
    So finden andere MAX!-Besitzer eq3_max leichter.
