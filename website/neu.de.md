# Was ist neu

Die wichtigsten Neuerungen der letzten Versionen – alle Details im [Changelog](changelog.md).

## 0.14 – Hauskarte, Gerätetausch und hydraulischer Abgleich

| Neu | Wozu | Mehr |
|---|---|---|
| **Hauskarte** | alle MAX!-Räume nach Bereichen auf einer Dashboard-Karte, mit Ist und Soll, Ventil, offenen Fenstern und schwachen Batterien; setzt das Haus oder einzelne Bereiche auf Abwesend und zeigt, wer den Befehl noch nicht bestätigt hat – auch ohne Admin-Rechte; Wunsch von Black2Jack77 | [Thermostatkarte](handbuch/karte.md#hauskarte) |
| **Verwaltungskarte** | die Seite „eQ-3 MAX!“ als Karte im eigenen Dashboard, für Admins | [Thermostatkarte](handbuch/karte.md#verwaltungskarte) |
| **Gerät ersetzen** | ein defektes Thermostat, Fensterkontakt oder Eco-Taster in einem Schritt durch ein neu angelerntes Gerät ersetzen; Name, Bereich, Einstellungen, Verknüpfungen und Entity-IDs bleiben; Wunsch von lpaolini | [Geräte anlernen](handbuch/anlernen.md#gerat-ersetzen) |
| **Hydraulischer Abgleich light** | vergleicht, wie schnell die Räume warm werden, und drosselt die schnellen über „Ventil maximal“; aus, nur Vorschläge oder automatisch; mit bewegter Grafik des Hauses auf der Seite und als Kachel; Idee von Hansjshx | [Hydraulischer Abgleich](handbuch/abgleich.md) |
| **Stumme Heizkörper sparen Sendezeit** | ein Heizkörperthermostat, das dem virtuellen Wandthermostat nicht mehr antwortet, bekommt die Raumtemperatur seltener | [Virtuelle Geräte](handbuch/virtuelle-geraete.md) |

## 0.13 – ESP32 als Funkmodul

| Neu | Wozu | Mehr |
|---|---|---|
| **Einstellungen vom Gerät lesen** (0.13.1) | unbekannte Einstellungen und fehlende Wochenprogramme fragt eq3_max beim Gerät ab, statt sie als Werksvorgaben zu raten; nur wenn ein Gerät nicht antwortet, hilft eine Reparatur | [Konfiguration](handbuch/konfiguration.md) |
| **Wochenvorschau beim Bearbeiten** (0.13.1) | die Wochenbalken zeigen gestrichelt, was gleich geschrieben wird – Beitrag von Hansjshx | [Thermostatkarte](handbuch/karte.md) |
| **Lesbarere Karte** (0.13.1) | Batterie- und Funkstörung als Hinweis mit Text statt roter Bedienung, größere Knöpfe | [Thermostatkarte](handbuch/karte.md) |
| **ESP32 + CC1101 als Funkmodul** | ein selbstgebautes Funkmodul für wenige Euro, per WLAN angebunden wie ein geflashter Cube; ESPHome-Komponente `eq3_max_radio` aus diesem Repository, Beispiele für DevKit, S3 und ESP32-CAM | [ESP32-Funkmodul bauen](loslegen/esp32-funkmodul.md) |
| **Virtueller Wandthermostat ohne USB** | ist der ESP Hauptmodul, quittiert er selbst für die virtuellen Geräte – der virtuelle Wandthermostat geht damit auch über WLAN | [Virtuelle Geräte](handbuch/virtuelle-geraete.md) |
| **Vergleich mit esphome-max** | wann welcher ESP-Weg passt | [Vergleich](vergleich.md) |

## 0.12 – Umzug vom MAX! Cube

| Neu | Wozu | Mehr |
|---|---|---|
| **Umzug vom MAX! Cube** | `cube_export.py` liest Geräte, Räume, Konfiguration und Wochenprogramme aus dem Cube mit Original-Firmware; danach den Cube mit a-culfw flashen, kein Gerät neu anlernen; Entity-IDs der Integration „MAX! Cube“ bleiben | [Vom MAX! Cube](umstieg/cube.md) |
| **Cube-Assistent** | `cube_flash.py` führt im Browser durch Export, Flashen mit a-culfw und Prüfung | [MAX! Cube flashen](loslegen/cube-flashen.md) |
| **Wärmebedarf und Blaupausen** | `sensor.eq3_max_waermebedarf` zeigt, wie stark das Haus Wärme braucht; fertige Blaupausen schalten danach den Wärmeerzeuger, senken bei Abwesenheit ab und regeln den Urlaub | [Blaupausen](handbuch/blaupausen.md) |
| **Empfangsübersicht** | welche Geräte schlecht empfangen werden und welches Funkmodul sie besser hört | [Seite](handbuch/seite.md) |
| **Niederländisch** | Einrichtung, Entitäten, Meldungen, die Seite „eQ-3 MAX!“, die Thermostatkarte und die ganze Dokumentation auf Niederländisch | [Startseite](index.md) |
| **Übernahme von MassiPi/maxcube** (0.12.1) | auch Ventilsensor und Verbindungsstörung dieser überarbeiteten „MAX! Cube“-Integration werden übernommen, Entity-ID und Verlauf bleiben | [Vom MAX! Cube](umstieg/cube.md) |
| **Vergleich** (0.12.1) | eq3_max neben der Integration „MAX! Cube“ und MAX-via-Cul | [Vergleich](vergleich.md) |

## 0.11 – Thermostatkarte inklusive

![Thermostatkarte](assets/karte/card-kompakt-de-light.png#only-light)
![Thermostatkarte](assets/karte/card-kompakt-de-dark.png#only-dark)

| Neu | Wozu | Mehr |
|---|---|---|
| **Thermostatkarte wird mitgeliefert** | nichts mehr getrennt installieren; die Integration trägt die Karte selbst als Dashboard-Ressource ein, immer in der passenden Version | [Thermostatkarte](handbuch/karte.md) |
| **Symbole aus Home Assistant** | ein eigenes Symbol (etwa für die Fußbodenheizung) und „Anzeigen als“ Tür oder Garagentor erscheinen auf der Seite und in der Karte | [Seite](handbuch/seite.md) |
| **Bereiche einklappen und anordnen** | die Seite „eQ-3 MAX!“ nach dem eigenen Haus sortieren, am Handy nur die Räume offen, die man braucht | [Seite](handbuch/seite.md) |
| **„Funkmodul wartet auf Sendezeit“** | zeigt, ob die Integration bremst oder das Funkmodul selbst ablehnt | [Seite](handbuch/seite.md) |
| **Umzug von FHEM** (0.11.2, 0.11.4) | `fhem_export.py` erzeugt die Exportdatei samt Konfiguration und Wochenprogrammen; schon Umgezogene holen die Programme mit `eq3_max.import_week_profile` nach | [Von FHEM](umstieg/fhem.md) |

!!! info "Karte bisher über HACS installiert?"
    Dort entfernen und die Integration neu laden – an den Dashboards ändert sich nichts.
    Bis dahin bleibt die alte Karte in Gebrauch, und unter Reparaturen steht ein Hinweis.

## 0.10 – Virtuelle Geräte und weniger Sendezeit

| Neu | Wozu | Mehr |
|---|---|---|
| **Virtueller Fensterkontakt** | ein beliebiger Kontakt aus Home Assistant (z. B. Zigbee) meldet „offen“ direkt an die Thermostate | [Virtuelle Geräte](handbuch/virtuelle-geraete.md) |
| **Virtuelles Wandthermostat** | ein beliebiger Temperatursensor regelt einen Raum wie ein echtes Wandthermostat | [Virtuelle Geräte](handbuch/virtuelle-geraete.md) |
| **Auto und Manuell wie am Gerät** | ein Sollwert in Automatik gilt bis zum nächsten Schaltpunkt, in Manuell dauerhaft | [Bedienung](handbuch/bedienung.md) |
| **Weniger Sendezeit** (0.10.1) | unveränderte Tage des Wochenprogramms werden nicht noch einmal gesendet; die Sendezeit übersteht einen Neustart | [Aktionen](handbuch/aktionen.md#eq3_maxset_week_profile) |
| **Installation über die HACS-Suche** | eq3_max steht im Standardkatalog von HACS | [Installation](loslegen/installation.md) |

## 0.9 – Mehr Überblick auf der Seite

| Neu | Wozu |
|---|---|
| **Warteschlange ansehen** | welcher Befehl gerade gesendet wird und was noch wartet |
| **Warnung beim Anlernen** | ein Gerät, das noch an einer anderen Zentrale hängt, wird erkannt |
| **Verknüpfungsaufträge abbrechen** | ein hängender Auftrag lässt sich zurücknehmen |
| **„On“/„Off“ statt 30,5/4,5 °C** | wahlweise wie auf dem Display der Geräte |
| **Übernahme erst nach Bestätigung** | Entitäten von Homegear oder max_cul werden erst nach einer Reparatur-Bestätigung übernommen |

## 0.8 – Räume wie beim Cube

| Neu | Wozu | Mehr |
|---|---|---|
| **Presets Komfort und Eco** | ein Klick auf die eingestellte Komfort- bzw. Eco-Temperatur, wie die Tasten am Gerät | [Bedienung](handbuch/bedienung.md#presets) |
| **Gruppen-ID** | ein Sollwert an den Wandthermostat erreicht den ganzen Raum aus einem Telegramm | [Verknüpfungen](handbuch/verknuepfungen.md#gruppen-id-ab-080) |
| **Raumwerte** | Komfort, Eco, Fenster und Boost gelten für alle Thermostate eines Raums | [Gerätekonfiguration](handbuch/konfiguration.md) |
| **Anzeige Soll/Ist am Wandthermostat** | das Display zeigt die Ist-Temperatur | [Gerätekonfiguration](handbuch/konfiguration.md) |
| **Ist-Temperatur abfragen** | Heizkörper melden ihre Temperatur regelmäßig – für Verlaufskurven | [Gerätekonfiguration](handbuch/konfiguration.md#ist-temperatur-abfragen-ab-080) |
| **Freigaben** | Geräteeinstellungen und Wochenprogramme für Benutzer ohne Admin-Rechte sperrbar | [Wer darf was](handbuch/dienste.md#wer-darf-was-ab-080) |
| **Eigene Thermostatkarte** | Ventil, Batterie, Funk und Fenster auf einen Blick, Einstellungen und Wochenprogramm im Pop-up | [Thermostatkarte](handbuch/karte.md) |
