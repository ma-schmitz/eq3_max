# Betrieb und Störungen


## Was man im Blick behalten sollte

- `binary_sensor.*_funkfehler` — einzelne kurze „Problem“-Phasen sind normal (Funkkollision),
  dauerhaft an deutet auf ein unerreichbares Gerät (Batterie, Reichweite).
- `sensor.eq3_max_sendezeit_1h` — normal deutlich unter 36 s.
- `binary_sensor.*_lowbat` — Batterien tauschen.

## Selbstheilung

| Situation | Reaktion der Integration |
|---|---|
| Stick abgezogen / Port weg / Netzwerk-CUL nicht erreichbar | Wiederverbindung alle 30 s; nach 15 min Reparaturmeldung „CUL nicht erreichbar“ |
| Stick empfängt nach dem Senden nichts mehr | Port wird **sofort** neu geöffnet (höchstens einmal je Funkstille), ausstehende Befehle gehen danach erneut raus |
| Ein einzelnes Gerät antwortet nicht, der Funk funktioniert aber (andere Geräte werden gehört) | Gerät gilt als **stumm**: kein weiteres Neuöffnen seinetwegen, Log-Warnung „antwortet nicht … Gerät prüfen“; sein Befehl geht mit seiner nächsten Meldung erneut raus |
| 10 min gesendet, aber nichts empfangen | Wächter öffnet den Port neu; beim zweiten Mal Reparaturmeldung „Stick empfängt nichts“ |
| HA-Neustart | alle Werte sofort wieder da; die Sendezeit der letzten Stunde zählt weiter (ab 0.10.1); ausstehende Befehle werden erneut gesendet, abgelaufene „Abwesend“-Befehle verworfen |

Entitäten werden bei einem Ausfall **nicht** „nicht verfügbar“, sondern behalten ihren letzten
Wert — Automationen kippen dadurch nicht.

## Reparaturmeldungen

| Meldung | Bedeutung |
|---|---|
| CUL nicht erreichbar | seit 15 min keine Verbindung zum CUL (Pfad bzw. `host:port` steht in der Meldung) |
| CUL-Stick empfängt nichts | auch nach zwei Neustarts kein Empfang → anderer USB-Port; Netzwerk-CUL stromlos neu starten |
| Homematic-Integration noch aktiv | `homematic:` aus der YAML entfernen, neu starten |

## Diagnose

Geräte & Dienste → eQ-3 MAX! → ⋮ → „Diagnose herunterladen“: Verbindungsart und -ziel, Stick-Version, Verbindung, Sendezeit,
Warteschlange, alle Gerätezustände, die letzten Rohtelegramme je Gerät, die Tabelle des hydraulischen Abgleichs
(`balancing`) und stumme Heizkörperthermostate virtueller Wandthermostate (`silent_room_mates`).

**Telegramm-Trace.** Der Logger `custom_components.eq3_max.trace` schreibt auf Stufe `info`
jede Zeile zum (`-> Zs…`) und vom Funkmodul (`<- Z…`) sowie das Sendefenster schlafender
Geräte ins `home-assistant.log`. Einschalten in der `configuration.yaml`:

```yaml
logger:
  logs:
    custom_components.eq3_max: debug
```

oder zur Laufzeit mit dem Dienst `logger.set_level`. Das ist das Log, das bei „Gerät reagiert
nicht“ weiterhilft (etwa ein Fensterkontakt, der seine Verknüpfung nicht annimmt). Bewusst
`info` statt `debug`: Home Assistant OS schreibt keine `debug`-Zeilen in die Logdatei.

## Fensterkontakte und Zeitstempel (ab 0.8.3)

eq3_max merkt sich, wann ein Fenster wirklich auf- oder zuging, und trägt nach Neuladen oder
Neustart diesen Zeitpunkt als `last_changed` ein. Automationen, die mit „Fenster seit X Minuten
zu“ rechnen (z. B. der Blueprint Advanced Heating Control), sehen also kein „gerade geschlossen“,
nur weil die Integration neu geladen wurde. Gilt ab der ersten echten Änderung nach dem Update.

## Grenzen

- Temperaturen, Ventil-Einstellungen und Wochenprogramme liest eq3_max vom Gerät, wenn es sie nicht
  kennt (ab 0.13.1, siehe [Gerätekonfiguration](konfiguration.md)). Andere Einstellungen wie Gruppe
  und Verknüpfungen lassen sich nicht lesen; der Wandthermostat meldet aber, ob er Soll- oder
  Ist-Temperatur anzeigt.
- Ein Wandthermostat verlangt nach einem Batteriewechsel Datum und Uhrzeit am Gerät; in
  dieser Eingabe nimmt es keine Funkantwort an. Seine Funkfehler-Anzeige geht wieder aus,
  sobald es eine Meldung erfolgreich losgeworden ist.
- Beobachtet, Ursache offen: Nach einer neuen Ventilkonfiguration (Boost, Entkalkung,
  Ventilgrenzen) quittierten die Heizkörperthermostate eines Raums die Temperaturmeldungen
  ihres Wandthermostats etwa eine Viertelstunde lang nicht, das Wandthermostat setzte
  Funkfehler. Mit dem nächsten Sollwertwechsel am Wandthermostat lief es wieder.
