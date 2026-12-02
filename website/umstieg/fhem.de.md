# Umstieg von FHEM

Für FHEM-Installationen mit **CUL_MAX** (nanoCUL oder CUL). Kein Gerät muss neu angelernt
werden. Überblick und Voraussetzungen: [Umstieg](index.md).

!!! note "Neu in 0.11.2"
    Der Konverter ist neu; an einer echten FHEM-Installation ist er bisher einmal gelaufen
    (#21). Rückmeldungen sind willkommen.

## Was übernommen wird

| Aus FHEM | In eq3_max |
|---|---|
| Adresse des CUL_MAX | dieselbe Zentralen-Adresse, kein Neuanlernen |
| Funkadresse, Seriennummer (Reading `SerialNr`), Typ | Gerät in Home Assistant |
| Attribut `alias` (sonst der FHEM-Name) | Gerätename |
| Reading `groupid` | Gruppe |
| Readings `peers`/`peerIDs` | Verknüpfungen |
| Konfiguration (Komfort, Eco, Maximal, Minimal, Offset, Fenster-auf-Temperatur und -Dauer, Boost, Entkalkung, Maximalventil, Ventil-Offset) | `number.*`/`select.*` |
| Readings `weekprofile-<n>-<Tag>-time/-temp` der Thermostate (ab 0.11.4) | Wochenprogramm auf der Seite „eQ-3 MAX!“ und in der Karte |

Entity-IDs gibt es aus FHEM keine zu übernehmen; Automationen in FHEM baut man in Home
Assistant neu.

## 1. Exportdatei erzeugen

[`tools/fhem_export.py`](https://github.com/ma-schmitz/eq3_max/blob/main/tools/fhem_export.py)
braucht nur Python 3 und läuft direkt auf dem FHEM-Rechner. Zwei Wege, einer genügt:

- **Über die FHEM-Befehlszeile** (geht auch mit configDB): `jsonlist2 TYPE=MAX,TYPE=CUL_MAX`
  ausführen, die Ausgabe als `jsonlist.json` speichern, dann

  ```bash
  python3 fhem_export.py --jsonlist jsonlist.json
  ```

- **Aus den Dateien:** in FHEM erst `save` ausführen (die Readings stehen in `fhem.save`), dann

  ```bash
  python3 fhem_export.py --cfg /opt/fhem/fhem.cfg --save /opt/fhem/log/fhem.save
  ```

Das Skript schreibt `eq3_max_export.json` und gibt die **Zentralen-Adresse** aus.

Geräte ohne `SerialNr` (in FHEM per autocreate statt per Anlernen entstanden) listet es auf.
Die Seriennummer steht auf dem Geräteaufkleber und wird nachgereicht:
`--serial MAX_0a1b2c=KEQ0123456` (mehrfach möglich).

Die Exportdatei enthält Adressen und Seriennummern deiner Geräte – nicht öffentlich ablegen.

## 2. Umziehen

1. **FHEM stoppen** oder die MAX!-Geräte dort abschalten. Nie zwei Zentralen gleichzeitig.
2. `eq3_max_export.json` nach `/config/eq3_max_export.json` kopieren.
3. eq3_max einrichten ([Einrichtung](../loslegen/einrichtung.md)): dieselbe Zentralen-Adresse
   eintragen, bei „Geräte übernehmen“ **JSON** wählen.
4. Prüfen: Thermostate melden sich mit ihrer nächsten Statusmeldung, Fensterkontakte beim
   nächsten Öffnen. Auf der Seite „eQ-3 MAX!“ stehen die Verknüpfungen je Gerät.

## Schon umgezogen?

Wer vor 0.11.4 umgezogen ist, hat die Wochenprogramme noch nicht in eq3_max. Sie lassen sich
nachträglich übernehmen, ohne neu einzurichten: Exportdatei mit dem aktuellen
`fhem_export.py` neu erzeugen (FHEM muss dafür nicht laufen, `--cfg`/`--save` oder eine
gespeicherte `jsonlist2`-Ausgabe genügen), nach `/config/eq3_max_export.json` legen und die
Aktion [`eq3_max.import_week_profile`](../handbuch/aktionen.md#eq3_maximport_week_profile)
ausführen. Es wird nichts gesendet. Fenster-auf-Dauer, maximale Ventilöffnung und
Ventil-Offset (vor 0.11.2 nicht übernommen) stellt man in eq3_max von Hand nach.
