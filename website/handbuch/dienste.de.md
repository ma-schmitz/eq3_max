# Optionen und Rechte

Alle Aktionen (früher „Dienste“) mit Feldern und Beispielen stehen jetzt unter
[Aktionen und Automationen](aktionen.md).

## Gerät löschen

Auf der Geräteseite „Gerät löschen“ entfernt ein Gerät nur aus HA (kein Funkbefehl). Sinnvoll
für Geräte, die physisch nicht mehr existieren. Soll ein defektes Gerät durch ein neues ersetzt
werden, nicht löschen, sondern [Gerät ersetzen](anlernen.md#gerat-ersetzen) – Entitäten und Verlauf bleiben.

## Optionen

Einstellungen → Geräte & Dienste → eQ-3 MAX! → Konfigurieren. Das Menü bietet
„Einstellungen“ (Tabelle unten), „Verbindung ändern“: USB-Stick oder Netzwerk (CUN,
geflashter Cube, Host und Port, Standard 2323), und „Funkmodule“ (weitere Module, siehe
[Mehrere Funkmodule](funkmodule.md)). Die neue Verbindung wird mit `V` geprüft; eine geänderte Verbindung startet die
Integration neu, die Einstellungen nicht.

| Option | Standard | Bedeutung |
|---|---|---|
| Sendezeit auf 36 s pro Stunde begrenzen | an (neue Einträge) | hält die gesetzliche Grenze von 36 s pro Stunde (1 %) ein; Befehle warten dann ggf. |
| Urlaubstemperatur | 18,0 °C | für das Preset „Abwesend“ |
| Urlaubsdauer (Stunden) | 24 h | für das Preset „Abwesend“ |
| Benutzer ohne Admin-Rechte dürfen Geräteeinstellungen ändern | an | Komfort/Eco, Offset, Fenster, Boost, Ventil, Anzeige (Entitäten, Thermostatkarte); ab 0.8.0 |
| Benutzer ohne Admin-Rechte dürfen Wochenprogramme ändern | an | `set_week_profile`, `copy_week_profile`, Thermostatkarte; ab 0.8.0 |
| Sollwerte 4,5 und 30,5 °C als „Off“ und „On“ anzeigen | aus | nur auf der Seite „eQ-3 MAX!“, wie auf dem Display der Geräte; die Thermostat-Entitäten melden weiter die Temperatur; ab 0.9.1 |
| Hydraulischer Abgleich light | aus | aus, nur Vorschläge oder automatisch, siehe [Hydraulischer Abgleich](abgleich.md) |
| Außentemperatur | leer | freiwillig; Aufheizvorgänge ab 15 °C draußen zählen dann nicht |

## Wer darf was (ab 0.8.0)

Home Assistant kennt keine Rechte je Entität: Jeder Benutzer darf jeden Dienst aufrufen.
eq3_max prüft deshalb selbst, wer aufruft:

- **Nur Administratoren:** `factory_reset`, `link`, `unlink`, die Auswahl des Funkmoduls und der
  Anlern-Knopf (ab 0.8.2), die Seite „eQ-3 MAX!“ mit allem darauf (Gerät ersetzen,
  hydraulischer Abgleich) und die Verwaltungskarte. Die Hauskarte geht ohne Admin-Rechte, sie
  nutzt nur `set_away`.
- **Nach Option** (siehe oben, Vorgabe frei): Geräteeinstellungen und Wochenprogramme.
- **Immer frei:** Temperatur, Modus, Presets, `set_away`, `set_time`.

Automationen, die durch ihren Auslöser laufen, haben keinen Benutzer und dürfen alles.
Startet ein Benutzer ein Skript oder eine Automation von Hand (Dashboard-Knopf, „Ausführen“),
gilt der Aufruf als dieser Benutzer und wird wie er geprüft. Ein abgelehnter Aufruf
meldet „Das dürfen nur Administratoren“ bzw. den Hinweis auf die Option.
