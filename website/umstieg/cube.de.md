# Umstieg vom MAX! Cube

Für Installationen, die heute noch am **MAX! Cube mit der Original-Firmware von eQ-3** laufen
(MAX!-Software, App oder die Home-Assistant-Integration „MAX! Cube“). Überblick und
Voraussetzungen: [Umstieg](index.md).

!!! danger "Neu in 0.12.0 – an einem echten Cube erprobt, weitere Rückmeldungen willkommen"
    Der Export ist nach dem dokumentierten Cube-Protokoll gebaut und mit den Beispieldaten
    des Projekts python-maxcube-api geprüft. Der erste Umzug von einem echten Cube (10 Geräte,
    Windows 11) ist gelungen: Export, Flashen und Übernahme haben geklappt
    ([Bericht](https://github.com/ma-schmitz/eq3_max/discussions/25)). Das ist bisher ein Cube.

    **Das Flashen des Cubes lässt sich praktisch nicht rückgängig machen.** Stimmt die
    Exportdatei nicht, müssten danach alle Geräte neu angelernt werden. Deshalb: Export
    erzeugen, Ergebnis prüfen (Schritt 2) und gern erst in einer
    [Diskussion](https://github.com/ma-schmitz/eq3_max/discussions) zeigen, bevor du flashst.
    Jede Rückmeldung hilft allen anderen – danke!

## Zwei Rollen des Cubes

Der Cube kommt beim Umstieg zweimal vor, in zwei verschiedenen Rollen:

1. **Vorher, mit Original-Firmware: Quelle.** Er kennt alle Geräte, Räume und
   Wochenprogramme und seine eigene Funkadresse. Das Skript liest sie aus.
2. **Nachher, mit a-culfw geflasht: Funkmodul.** Dann ist er nur noch das Funkteil von
   eq3_max, so wie ein nanoCUL ([Hardware](../loslegen/hardware.md)). Statt ihn zu flashen,
   kann man ihn auch in die Schublade legen und einen nanoCUL nehmen.

Kein Gerät muss neu angelernt werden, weil eq3_max danach mit **derselben Funkadresse**
sendet wie vorher der Cube.

## Was übernommen wird

| Aus dem Cube | In eq3_max |
|---|---|
| Funkadresse des Cubes | dieselbe Zentralen-Adresse, kein Neuanlernen |
| Funkadresse, Seriennummer, Typ, Name jedes Geräts | Gerät in Home Assistant |
| Raum | Gruppe; die Raumnamen stehen in der Exportdatei (`room`) |
| Geräte eines Raums | Verknüpfungen (abgeleitet, siehe unten) |
| Konfiguration der Heizkörperthermostate (Komfort, Eco, Maximal, Minimal, Offset, Fenster-auf-Temperatur und -Dauer, Boost, Entkalkung, Maximalventil, Ventil-Offset) | `number.*`/`select.*` |
| Konfiguration der Wandthermostate (Komfort, Eco, Maximal, Minimal, Offset, Fenster-auf-Temperatur, Boost) | `number.*`/`select.*` |
| Wochenprogramme der Thermostate | Wochenprogramm auf der Seite „eQ-3 MAX!“ und in der Karte |

!!! warning "Verknüpfungen sind abgeleitet"
    Der Cube meldet nur, welches Gerät in welchem Raum steht, nicht die Verknüpfungen selbst.
    Das Skript nimmt an, dass der Cube innerhalb eines Raums verknüpft hat: Thermostate
    untereinander und mit dem Wandthermostat, Fensterkontakte mit allen Thermostaten und dem
    Wandthermostat. Eco-Taster bekommen keine Verknüpfungen. Ob das stimmt, ist der erste
    Punkt beim Prüfen nach dem Umzug (Schritt 4).

Wer bisher die Home-Assistant-Integration „MAX! Cube“ (`maxcube:`) hatte, behält seine
**Entity-IDs**: Nach der Einrichtung listet eine Reparatur die alten Entitäten (Thermostate,
Fensterkontakte, Batterie); mit der Bestätigung treten die Entitäten von eq3_max an ihre Stelle,
samt Bereich, Name, Symbol, Aliassen und Labels. Automationen, Dashboards und der Verlauf laufen
weiter. Das gilt auch für [MassiPi/maxcube](https://github.com/MassiPi/maxcube), das die eingebaute
Integration unter gleichem Namen ersetzt: Sein Ventilsensor (`…_valve_aperture`) und seine
Verbindungsstörung (`…_link_error`) werden mit übernommen.

## 1. Exportdatei erzeugen

!!! tip "Alles in einem: der Cube-Assistent"
    [`tools/cube_flash.py`](../loslegen/cube-flashen.md) führt im Browser durch Export, Flashen
    und Prüfen. Wer ihn nutzt, kann Schritt 1 und 3.1 dort erledigen.

[`tools/cube_export.py`](https://github.com/ma-schmitz/eq3_max/blob/main/tools/cube_export.py)
braucht nur Python 3 und läuft auf jedem Rechner im selben Netz wie der Cube.

1. Alles beenden, was mit dem Cube spricht: die MAX!-Software, die App und in Home
   Assistant die Integration „MAX! Cube“ (`maxcube:` aus der `configuration.yaml` nehmen und
   neu starten; ihre Entitäten bleiben für die Übernahme stehen). Der Cube bedient nur eine
   Verbindung zur Zeit.
2. Exportieren:

   ```bash
   python3 cube_export.py --host 192.0.2.50 --dump cube_dump.txt
   ```

Das Skript verbindet sich mit Port 62910 und liest nur, was der Cube jedem Programm beim
Verbinden schickt; es sendet nichts an ihn. Es schreibt `eq3_max_export.json`, gibt die
**Zentralen-Adresse** aus und listet die Räume mit ihren Geräten. `cube_dump.txt` enthält die
Rohdaten; mit `--from-dump cube_dump.txt` lässt sich der Export später ohne Cube wiederholen.

Exportdatei und Dump enthalten Adressen und Seriennummern deiner Geräte – nicht öffentlich
ablegen. Für Rückfragen genügt die Ausgabe des Skripts.

## 2. Prüfen, bevor du flashst

- **Geräteanzahl:** so viele, wie die MAX!-Software zeigt?
- **Räume:** Stehen alle Geräte im richtigen Raum?
- **Zentralen-Adresse:** sechs Hex-Zeichen, notieren.
- In `eq3_max_export.json` bei einem Thermostat `week_profile` ansehen: entspricht es dem
  Wochenprogramm aus der MAX!-Software?

Passt etwas nicht, nicht flashen, sondern in einer
[Diskussion](https://github.com/ma-schmitz/eq3_max/discussions) melden.

## 3. Umziehen

1. **Funkmodul vorbereiten:** den Cube mit a-culfw flashen
   ([MAX! Cube flashen](../loslegen/cube-flashen.md), am einfachsten mit dem Cube-Assistenten) oder einen nanoCUL
   anschließen. Ab jetzt darf kein Cube mit Original-Firmware mehr senden – nie zwei
   Zentralen gleichzeitig.
2. `eq3_max_export.json` nach `/config/eq3_max_export.json` kopieren.
3. eq3_max einrichten ([Einrichtung](../loslegen/einrichtung.md)): die
   **Zentralen-Adresse aus Schritt 1** eintragen (nicht die Vorgabe `C0FFEE`), bei
   „Geräte übernehmen“ **JSON** wählen. Solange `maxcube:` noch geladen ist, verweigert eq3_max
   die Einrichtung.
4. Unter **Einstellungen → Reparaturen** „Entitäten eines Vorgängers können übernommen
   werden“ öffnen und bestätigen.

## 4. Nach dem Umzug prüfen

1. Thermostate melden sich mit ihrer nächsten Statusmeldung, Fensterkontakte beim nächsten
   Öffnen. Eine Temperatur aus Home Assistant stellen: Das Thermostat muss quittieren.
2. **Verknüpfungen:** in einem Raum mit Fensterkontakt das Fenster öffnen. Gehen die
   Thermostate des Raums auf die Fenster-auf-Temperatur, stimmt die Annahme.
3. Wochenprogramm eines Thermostats auf der Seite „eQ-3 MAX!“ ansehen.

Bitte schreib kurz in einer
[Diskussion](https://github.com/ma-schmitz/eq3_max/discussions), ob es geklappt hat – auch
wenn alles glattging.
