# Blaupausen

Fertige Automationen für die häufigsten Fälle. Importieren mit dem Knopf (öffnet Home
Assistant), dann unter **Einstellungen → Automationen & Szenen → Blaupausen** eine Automation
daraus erstellen. Die Dateien liegen im Repository unter `blueprints/automation/eq3_max/`.

## Wärmeerzeuger nach Wärmebedarf

[![Blaupause importieren](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fma-schmitz%2Feq3_max%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Feq3_max%2Fwaermebedarf.yaml)

Schaltet Kessel, Pelletofen, die Freigabe der Wärmepumpe oder eine Umwälzpumpe ein, solange die
Heizkörperthermostate Wärme anfordern, und aus, wenn nicht mehr. Grundlage ist
`sensor.eq3_max_waermebedarf`: die **am weitesten geöffnete Ventilstellung** aller
Heizkörperthermostate in Prozent (ein kalter Raum genügt, damit Wärme gebraucht wird).

| Eingabe | Vorgabe | Bedeutung |
|---|---|---|
| Wärmeerzeuger | – | `switch`, `input_boolean` oder alles mit Ein/Aus |
| Ein ab Ventilöffnung | 25 % | einschalten, wenn ein Ventil so weit offen ist … |
| Ein nach | 5 min | … und das so lange bleibt |
| Aus unter Ventilöffnung | 10 % | ausschalten, wenn kein Ventil mehr so weit offen ist … |
| Aus nach | 15 min | … und das so lange bleibt |
| Nur wenn | – | zusätzliche Bedingung zum Einschalten, z. B. Heizperiode oder Außentemperatur |

Die zwei Schwellen und Verzögerungen verhindern häufiges Takten. Nach einem Neustart von Home
Assistant entscheidet die Automation nach dem aktuellen Wert.

!!! tip "Attribute des Sensors"
    `mittel` (mittlere Ventilöffnung), `offen` (Zahl der offenen Ventile), `thermostate` und
    `bereiche` (höchste Ventilöffnung je Home-Assistant-Bereich), `am_limit` (Heizkörper am
    „Ventil maximal“) und `median` (Median der Ventilöffnung), siehe
    [Hydraulischer Abgleich](abgleich.md#sensor-warmebedarf). Für einen Bereich allein:
    `{{ state_attr('sensor.eq3_max_waermebedarf', 'bereiche')['Wohnzimmer'] }}` in einem
    Template-Sensor.

## Absenken bei Abwesenheit

[![Blaupause importieren](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fma-schmitz%2Feq3_max%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Feq3_max%2Fabwesenheit.yaml)

Stellt die gewählten Thermostate auf **Eco**, wenn niemand zu Hause ist, und zurück, sobald
jemand heimkommt – wahlweise ins Wochenprogramm (Auto) oder auf die Komforttemperatur.
Anwesenheit ist eine Person, eine Gruppe, `zone.home` (Zahl der Personen zu Hause) oder ein
Binärsensor; abwesend heißt `not_home`, `off` oder `0`. Vorgabe: abwesend nach 30 Minuten.

## Urlaub

[![Blaupause importieren](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fma-schmitz%2Feq3_max%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Feq3_max%2Furlaub.yaml)

Ein `input_boolean` (Urlaubsschalter) und ein `input_datetime` (Ende) als Helfer anlegen. Beim
Einschalten setzt die Automation die Thermostate mit
[`eq3_max.set_away`](aktionen.md#eq3_maxset_away) bis zum Ende auf eine feste Temperatur. Die
Thermostate kehren zur Endzeit **von selbst** zurück, auch wenn Home Assistant dann nicht
läuft. Ausschalten beendet den Urlaub vorzeitig.

## Fenster über einen fremden Sensor

Dafür braucht es keine Blaupause: Ein [virtueller Fensterkontakt](virtuelle-geraete.md) spiegelt
einen beliebigen Fenstersensor (Zigbee, Homematic IP …) und wird mit den Thermostaten verknüpft.
Die Thermostate senken dann selbst ab, ohne dass eine Automation laufen muss.
