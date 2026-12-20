# Changelog

[English](https://github.com/ma-schmitz/eq3_max/blob/main/CHANGELOG.md) (ab 0.7.0) · **Deutsch**

Format nach [Keep a Changelog](https://keepachangelog.com/de/1.1.0/),
Versionierung nach [Semantic Versioning](https://semver.org/lang/de/).

## [0.14.0] – 2026-12-20

Eine Karte für das ganze Haus, ein defektes Gerät in einem Schritt ersetzen und ein zuschaltbarer hydraulischer
Abgleich light, der schnelle Räume drosselt, damit bei den langsamen mehr Wasser ankommt.

### Neu
- **Gerät ersetzen** (#29, Wunsch von lpaolini): Ein defektes oder getauschtes Thermostat, Fensterkontakt
  oder Eco-Taster lässt sich jetzt in einem Schritt durch ein frisch angelerntes Gerät desselben Typs ersetzen.
  Auf der Seite „eQ-3 MAX!“ beim alten Gerät im Reiter „Verknüpfungen“ unter „Gerät ersetzen“ das neue wählen.
  Das neue übernimmt Namen, Bereich, Funkmodul, Gruppe, Verknüpfungen, Einstellungen, Temperaturabfrage und die
  bekannten Tage des Wochenprogramms; Entity-IDs und Verlauf bleiben. Das alte bekommt einen Werksreset, falls es
  antwortet, und verschwindet; seine Partner werden angewiesen, es zu lösen. Ein frisch angelerntes Gerät zeigt
  eine Woche lang den Hinweis, dass es vielleicht ein altes ersetzt.
- **Hauskarte und Verwaltungskarte** (#27, Wunsch von Black2Jack77): Die neue Dashboard-Karte
  `eq3-max-overview-card` zeigt alle MAX!-Räume nach Bereichen mit Ist- und Soll-Temperatur, Ventil, offenen
  Fenstern und schwachen Batterien und setzt das ganze Haus oder einzelne Bereiche auf Abwesend. Sie zeigt,
  welche Räume den Befehl noch nicht bestätigt haben, und beendet die Abwesenheit wieder. Sie braucht keine
  Admin-Rechte. `eq3-max-panel-card` bettet die Seite „eQ-3 MAX!“ für Admins in ein eigenes Dashboard ein.
  Thermostate haben dafür das neue Attribut `abwesend_temperatur`.
- **Hydraulischer Abgleich light** (#30, Idee und Dank an Hansjshx): eq3_max vergleicht, wie schnell die Räume
  warm werden und wie weit ihre Ventile im Mittel offen stehen, und schlägt je Raum ein „Ventil maximal“ vor,
  in Schritten von 10 %. Räume ohne Wandthermostat werden nur nach dem Ventil beurteilt. In den Optionen
  wählbar: aus (Vorgabe), nur Vorschläge (Reiter „Abgleich“ auf der Seite „eQ-3 MAX!“ mit „Übernehmen“ nach
  Rückfrage) oder automatisch (nachts, ein Raum pro Nacht). Der Reiter zeigt in einer bewegten Grafik, wie das
  warme Wasser verteilt wird: ein Haus nach den Etagen von Home Assistant, ohne Etagen ein Rohrstrang, und je
  Raum eine Kurve der Aufheizraten. Die neue Kachel `eq3-max-balancing-card` bringt die Grafik aufs Dashboard,
  auch für Nutzer ohne Adminrechte. Bremsen: ein Schritt je Raum und Woche, Einfrieren bei Hin
  und Her, 28 Tage Ruhe nach einer Änderung von Hand, kein Schreiben ohne gelesenen Ventil-Satz, Räume
  ausnehmbar. Der Abgleich drosselt nur, er ersetzt keinen Abgleich durch den Heizungsbauer. Der Sensor
  Wärmebedarf hat dazu die Attribute `am_limit` und `median`, die Diagnose die Tabelle mit Verlauf.
- **Stumme Heizkörper bremsen die Sendezeit nicht mehr aus:** Ein Heizkörperthermostat, das die
  Raumtemperatur eines virtuellen Wandthermostats dreimal hintereinander nicht beantwortet (Batterie leer,
  außer Reichweite), bekommt sie nur noch nach 10, dann 20, dann alle 30 Minuten. Jedes dieser Telegramme kostet
  gut eine Sekunde der 36 Sekunden pro Stunde. Die anderen Heizkörper des Raums laufen im normalen Takt weiter.
  Sobald das Gerät wieder etwas sendet, ist es sofort wieder dabei. Das Log meldet beides, die Diagnose listet
  die betroffenen Geräte (`silent_room_mates`). Die Idee stammt aus MAX-via-Cul.

### Behoben
- **Kartenauswahl:** Haus- und Verwaltungskarte hießen in jeder Sprache deutsch; Namen und Beschreibungen aller drei Karten folgen jetzt der Sprache von Home Assistant.
- **Website:** Knöpfe und Kacheln der deutschen und niederländischen Startseite führten auf die englischen Seiten.
- **Quittungstabelle des ESP32-Funkmoduls nach einem Neustart:** Eine Zeitmeldung eines Wandthermostats wird
  vor dem ersten Verbinden nicht mehr doppelt quittiert. Kommt das Hauptmodul nach dem Start 10 Minuten lang
  nicht, quittiert Home Assistant wieder selbst für die virtuellen Geräte. Ein USB-Hauptmodul übernimmt keine
  gespeicherte Tabelle. Bricht das Schreiben der Tabelle mittendrin ab, gilt das bereits Geschriebene.
- **Thermostatkarte:** Bildschirmleser sagen „Batterie schwach“ und „Funkfehler“ jetzt an (der Ansagebereich
  wurde bisher bei jeder Aktualisierung neu gebaut). Hinweise in Warnfarbe werden auch so dargestellt. Die
  Kachel bleibt in sehr schmalen Spalten (etwa 155 px) bedienbar: Symbole und Ventil rutschen unter den Wert.

## [0.13.1] – 2026-12-14

Feinschliff nach dem Dauerlauf des ESP32-Funkmoduls, eine besser lesbare Thermostatkarte und Einstellungen,
die vom Gerät gelesen statt geraten werden.

### Neu
- **Thermostatkarte:** Die Wochenbalken zeigen schon beim Bearbeiten eine Vorschau (gestrichelt umrandet) –
  für den geöffneten Tag und die unter „Schreiben auf“ gewählten Tage. Danke an Hansjshx (#26, #28).
- **ESP32-Funkmodul:** Die Beispielkonfigurationen bringen den Sensor **Uptime** mit – fällt er auf null,
  ist das Modul neu gestartet (etwa bei wackliger Stromversorgung).

### Geändert
- **Thermostatkarte:** „Batterie schwach“ und „Funkfehler“ stehen jetzt als Hinweis mit Text auf der Karte,
  statt die ganze Bedienung rot zu färben; der Streifen am linken Rand entfällt. Der aktive Modus ist hell
  hinterlegt und umrandet statt weiß auf Orange, Warn- und Fehlerfarben sind in hellen und dunklen Themes
  lesbar (Kontrast nachgemessen). Modus-Knöpfe, Plus/Minus und Zahnrad sind 44 px hoch – leichter zu treffen.

### Geändert (bitte lesen)
- **Einstellungen und Wochenprogramm werden vom Gerät gelesen statt geraten.** Ein MAX!-Gerät nimmt seine
  Einstellungen nur als ganzen Satz an (Temperaturen bzw. Ventil). Bisher gingen beim Ändern eines Werts die
  Werte des Satzes, die eq3_max nie erfahren hatte, als Werksvorgaben mit – am Gerät eingestellte Werte gingen
  so still verloren. Jetzt fragt eq3_max sie beim Gerät ab: Eine Minute nach dem Start liest es nacheinander
  (mit Pausen, als Hintergrund-Telegramm innerhalb der Sendezeit) bei jedem Heizkörper- und Wandthermostat die
  Sätze, die es nicht selbst gesetzt hat, und fehlende Wochenprogramme – das ganze Programm mit einer Abfrage.
  Gelesene Werte stehen danach mit der Quelle `gemeldet` da. Das betrifft auch Werte, die aus Cube, Homegear
  oder FHEM übernommen wurden. Den Weg hat Wzut im FHEM-Forum gefunden (Typ des Satzes mit Flag 08).
- **Antwortet ein Gerät nicht** (dreimal, im Abstand von 15 Minuten), bleiben seine unbekannten Werte unbekannt:
  Eine Änderung über eine Entität wird dann abgelehnt, ein Thermostat übernimmt keine Werte seines Raums, und
  unter **Einstellungen → Reparaturen** erscheint „Einstellungen unbekannt bei N Geräten“. **OK** schreibt dort
  für alle die angezeigten Werksvorgaben, bekannte Werte bleiben; andere Werte stellt man auf der Seite
  **eQ-3 MAX!** ein. Solange noch gelesen wird, lehnt eine Entität die Änderung mit dem Hinweis ab, es in ein
  paar Minuten noch einmal zu versuchen; Automationen, die Konfigurationswerte setzen, bekommen bis dahin
  einen Fehler.
- **Neu angelernte Geräte** werden genauso gelesen; geschrieben wird beim Anlernen nichts.
- **Nicht lesbar** sind Gruppen-ID (Raum), Verknüpfungen und Firmware: Darauf antwortet ein MAX!-Gerät nicht.

### Behoben
- **Quittungstabelle des ESP-Hauptmoduls:** Stehen mehr als 32 virtuelle Geräte an, quittiert eq3_max die
  übrigen selbst, statt sie unbeantwortet zu lassen. Nach einem Neustart von Home Assistant antwortet eq3_max
  nicht zusätzlich über ein anderes Funkmodul, solange der ESP noch aus seiner Tabelle quittiert (keine
  doppelte Quittung). Die Warnung „Tabelle voll“ kommt wieder, wenn sie nach Platzschaffen erneut voll läuft.
- **ESP32-Funkmodul:** Ein Befehl, der wegen voller Warteschlange nicht rausging, verbraucht keine Sendezeit
  mehr; fehlerhafte Sendezeilen werden verworfen; der Empfangszeitpunkt wird sicher gegen Unterbrechungen
  gelesen.
- **Import von Wochenprogrammen** (Aktion `import_week_profile` und Einrichtung aus einer JSON-Datei) liest
  nur noch Dateien im Konfigurationsordner oder in einem unter `allowlist_external_dirs` freigegebenen Ordner.
- **Fehlstart:** Scheitert der Start der Funkverbindung auf halbem Weg, wird das bereits Gestartete wieder
  beendet, statt weiterzulaufen und den Anschluss belegt zu halten.

## [0.13.0] – 2026-12-13

Ein selbstgebautes Funkmodul aus ESP32 und CC1101 ersetzt Stick oder Cube – und quittiert als Hauptmodul
selbst für die virtuellen Geräte, sodass der virtuelle Wandthermostat auch über WLAN geht.

### Neu
- **ESP32 + CC1101 als Funkmodul:** eigene ESPHome-Komponente `eq3_max_radio` im Repo
  (`esphome/components`). Der ESP ist für eq3_max ein Netzwerkmodul wie ein geflashter Cube und quittiert
  zusätzlich für die **virtuellen Geräte** – damit geht der virtuelle Wandthermostat auch über WLAN, wenn der
  ESP Hauptmodul ist. eq3_max erkennt das an der Versionszeile (`caps=zv`), schickt die Quittungs-Tabelle nach
  jedem Verbindungsaufbau und hält die Sollwerte darin aktuell. Gemessen: Quittung 21 ms nach dem Telegramm.
  Die Beispielkonfigurationen setzen `reboot_timeout: 0s` bei `api:` – sonst startet ESPHome das Modul alle
  15 Minuten neu, solange es nicht in Home Assistant eingebunden ist (im Dauertest gefunden).
  Beispiele für ESP32-DevKit, ESP32-S3 und ESP32-CAM; erprobt ist bisher die ESP32-CAM.
  Nach einer unabhängigen Code-Prüfung zusätzlich abgesichert: Der Empfangspuffer des CC1101 wird vor dem Senden
  geleert und je Signal ganz abgearbeitet, ein hängender Funkchip setzt sich selbst zurück, eine fällige Quittung
  geht vor einem Befehl raus, und ein ESP als Zusatzmodul quittiert nicht mehr aus einer alten Tabelle.
- Virtueller Wandthermostat: Mit einem ESP-Funkmodul als Hauptmodul entfällt die Sperre „nur an USB“; die
  Thermostate müssen dann am Hauptmodul hängen.
- Die Menüs zum Hinzufügen eines Netzwerk-Funkmoduls nennen jetzt auch den ESP32.

### Behoben
- Zwei Aufrufe der Geräteverwaltung, die Home Assistant als veraltet meldet und mit 2027.8 entfernt
  (Wärmebedarf-Sensor, Entfernen virtueller und zurückgesetzter Geräte).

### Dokumentation
- **Neue Seite „ESP32-Funkmodul bauen“** (DE/EN/NL): Bauanleitung Schritt für Schritt mit Teileliste,
  Schaltbild, Verkabelung für DevKit, S3 und ESP32-CAM, Firmware, Prüfen und Einbinden, mit den Fallen aus
  dem Test; die Hardware-Seite verweist darauf. **Vergleich:** esphome-max aufgenommen.
- **Neue Seite „MAX! weiter nutzen“** (DE/EN/NL): was eQ-3 2020 abgekündigt und 2023 abgeschaltet hat (nur die
  Cloud), welche Wege es mit Home Assistant gibt und Antworten auf typische Fragen (App zeigt nichts mehr, Cube
  defekt, gebrauchte Geräte).
- FAQ: Der Eintrag zum Cube sagte noch, ein Cube mit Original-Firmware gehe nicht; er verweist jetzt auf den
  Umstieg vom Cube.

## [0.12.1] – 2026-12-11

Der erste Umzug von einem echten MAX! Cube hat geklappt (10 Geräte, Windows 11, #25): Export, Flashen und
Übernahme. Diese Version behebt die beiden Punkte, die der Test gefunden hat; Doku und Werkzeuge sagen jetzt
„an einem echten Cube erprobt“ statt „noch nicht erprobt“.

### Neu
- **Übernahme von MassiPi/maxcube:** Diese überarbeitete „MAX! Cube“-Integration (gleiche Domain `maxcube`)
  legt je Gerät zusätzlich einen Ventilsensor und eine Verbindungsstörung an. eq3_max übernimmt jetzt auch diese
  (`…_valve_aperture` → Ventil, `…_link_error` → Funkfehler); Entity-ID und Verlauf bleiben. Gemeldet beim ersten
  Test an einem echten Cube (#25).

### Behoben
- **Cube-Assistent:** Ein fehlgeschlagener Firmware-Upload zeigte unter dem Dateinamen nichts an, und der
  Bootloader-Schritt verlangte danach erneut die Firmware (#25). Jeder Fehler erscheint jetzt auf der Seite, mit
  dem Hinweis, ihn zu posten, und das Konsolenfenster zeigt den vollständigen Ablauf; auch eine abgerissene
  Verbindung zum Assistenten wird gemeldet.
- **Cube-Assistent, Arbeitsordner:** Ursache in #25 war ein Startordner ohne Schreibrecht (unterhalb der
  Python-Installation in `C:\Program Files`). Der Assistent prüft den Ordner jetzt beim Start und weicht, wenn er
  dort nicht schreiben darf, auf `eq3_max-cube` im Benutzerordner aus; Konsole und Seite nennen den Ordner. Ein
  mit `--work` angegebener Ordner ohne Schreibrecht bricht den Start mit klarer Meldung ab.

### Dokumentation
- **Cube-Umzug:** Die Hinweise in den Anleitungen, auf der Startseite, in der README und in `cube_export.py` /
  `cube_flash.py` nennen jetzt den ersten echten Test statt „noch nicht erprobt“; die Warnung, dass das Flashen die
  eQ-3-Firmware endgültig löscht, bleibt.
- **Vergleichsseite** ([Vergleich](https://ma-schmitz.github.io/eq3_max/de/vergleich/), DE/EN/NL): eq3_max neben
  der Integration „MAX! Cube“, Homegear, FHEM und MAX-via-Cul – Funktionen, Umstieg ohne Neuanlernen,
  welcher Weg zu wem passt. Verlinkt aus der Umstiegs-Übersicht.
- **README:** ein animierter Rundgang (Seite, Empfangsübersicht, Thermostatkarte, Wochenprogramm) ersetzt das
  Standbild; `tools/screenshots.py tour` erzeugt ihn.
- **Linkvorschau:** Bild für geteilte Links der Website und des Repositorys (`tools/screenshots.py social`).

## [0.12.0] – 2026-12-09

### Neu
- **Umzug vom MAX! Cube mit Original-Firmware – noch nicht an einem echten Cube erprobt,
  Tester gesucht.** `tools/cube_export.py` liest aus dem Cube (Port 62910, nur lesend) seine
  Funkadresse, Geräte, Räume, die Konfiguration der Thermostate und ihre Wochenprogramme und
  schreibt die Exportdatei für „Geräte übernehmen“. Danach wird der Cube mit a-culfw geflasht
  (oder ein nanoCUL genommen); mit derselben Zentralen-Adresse muss kein Gerät neu angelernt
  werden. Verknüpfungen leitet das Skript aus den Räumen ab. Gebaut nach dem dokumentierten
  Cube-Protokoll, geprüft mit den Beispieldaten von python-maxcube-api. Vor dem Flashen
  Ergebnis prüfen: [Vom MAX! Cube](https://ma-schmitz.github.io/eq3_max/de/umstieg/cube/).
- **Cube-Assistent zum Flashen – ebenfalls noch ungetestet:** `tools/cube_flash.py` öffnet im
  Browser eine Seite, die durch Export, Löschen der eQ-3-Firmware (J1), Bootloader (bossac),
  a-culfw (USB-Laufwerk) und die Prüfung im Netz führt; Firmware-ZIP per Prüfsumme kontrolliert,
  nur auf `127.0.0.1` mit Zufallstoken. Anleitung samt Weg von Hand und Warnung vor
  fensoft/a-culfw: [MAX! Cube flashen](https://ma-schmitz.github.io/eq3_max/de/loslegen/cube-flashen/).
- **Entitäten der Integration „MAX! Cube“ übernehmen:** Wer bisher `maxcube:` nutzte, behält
  Entity-IDs, Bereich, Name, Symbol, Aliasse und Labels – wie beim Umstieg von Homegear über
  eine Reparatur, die erst nach Bestätigung etwas ändert. Solange `maxcube:` geladen ist,
  verweigert eq3_max die Einrichtung (Reparatur „Integration „MAX! Cube“ noch aktiv“).
- **Wärmebedarf** (`sensor.eq3_max_waermebedarf`): die am weitesten geöffnete Ventilstellung
  aller Heizkörperthermostate in %, dazu als Attribute Mittel, Zahl offener Ventile und Bedarf
  je Bereich. Zum Schalten von Kessel, Pelletofen oder Wärmepumpe nach Bedarf.
- **Blaupausen** zum Importieren: Wärmeerzeuger nach Wärmebedarf (zwei Schwellen, Verzögerung,
  Zusatzbedingung), Absenken bei Abwesenheit, Urlaub bis zu einem Enddatum.
  [Blaupausen](https://ma-schmitz.github.io/eq3_max/de/handbuch/blaupausen/).
- **Empfangsübersicht** auf der Seite „eQ-3 MAX!“: alle Geräte nach Empfangsstärke, die
  schwächsten zuerst, mit „schwach“ und – bei mehreren Funkmodulen – „besser über …“, wenn ein
  anderes Modul das Gerät deutlich besser hört als das zugeordnete.
- **Niederländisch:** Einrichtung, Entitäten, Meldungen, die Seite „eQ-3 MAX!“, die
  Thermostatkarte und die Dokumentation.

### Dokumentation
- Bilder der Pop-ups neu (Wochenprogramm mit Stunden- und Minutenauswahl);
  `tools/screenshots.py` erzeugt auch die Pop-ups.

## [0.11.6] – 2026-12-08

### Neu
- **Ist-Temperatur als eigener Sensor** (#23): `sensor.<name>_temperatur` (°C, Geräteklasse
  Temperatur) für Wand- und Heizkörperthermostate. Home Assistant nimmt als Raumtemperatur
  eines Bereichs nur einen Sensor, das Attribut `current_temperature` der `climate`-Entität
  reicht dafür nicht. Beim Wandthermostat ist er eingeschaltet; beim Heizkörperthermostat
  standardmäßig aus, weil das Gerät die Temperatur nur mit seinem Status meldet (bei Bedarf
  einschalten, am besten zusammen mit „Ist-Temperatur abfragen“).

### Dokumentation
- README: Verweis auf das Schwesterprojekt [MAX-via-Cul](https://github.com/thnow/MAX-via-Cul).

## [0.11.5] – 2026-12-06

### Behoben
- **Lösen einer Verknüpfung galt als abgelehnt, obwohl es geklappt hatte.** Ging die
  Quittung von RemoveLinkPartner verloren, beantwortet das Gerät die Wiederholung mit
  „abgelehnt“ (der Partner steht nicht mehr in seiner Tabelle). eq3_max zeigte die
  Verknüpfung dann als „fehlgeschlagen (abgelehnt)“; eine erst bei der Wiederholung
  abgelehnte Entfernung zählt jetzt als erledigt. Eine Ablehnung beim ersten Versuch bleibt
  eine Ablehnung.
- Reparatur „Thermostatkarte doppelt installiert“ und Handbuch: Nach dem Entfernen der
  getrennten Karte genügt es, die Integration neu zu laden; ein Neustart von Home Assistant
  ist nicht nötig.

## [0.11.4] – 2026-12-02

### Neu
- **FHEM-Umzug: Wochenprogramme** (#21). `tools/fhem_export.py` nimmt auch das
  Wochenprogramm der Thermostate mit (Readings `weekprofile-<n>-<Tag>-time/-temp`), die
  Einrichtung übernimmt es: jeden Tag, den das Gerät annehmen würde, die übrigen bleiben
  unbekannt. Bisher kannte eq3_max ein Programm erst, nachdem es selbst geschrieben hatte.
- **Wochenprogramme nachträglich übernehmen:** neue Aktion `eq3_max.import_week_profile`
  liest die Wochenprogramme aus einer Exportdatei in schon eingerichtete Installationen ein,
  zugeordnet über die Seriennummer. Sie sendet nichts – die Programme sind auf den Geräten,
  eq3_max lernt sie nur kennen; ohne `overwrite` nur noch unbekannte Tage.

### Behoben
- **Ein per Hostname eingetragener Cube wurde erneut als gefunden gemeldet** (#21). Home
  Assistant meldet einen Cube mit seiner IP-Adresse (DHCP), auch die Suche findet ihn über
  die Adresse; eq3_max verglich das nur mit dem Hostnamen. Jetzt löst es Hostnamen vorher
  auf – und verbindet sich auch nicht mehr zur Probe mit einem Cube, der in Betrieb ist.

## [0.11.3] – 2026-12-02

### Geändert
- **Virtuelle Geräte folgen einer umbenannten Quelle.** Bekommt die Quell-Entität eines
  virtuellen Fensterkontakts oder Wandthermostats in Home Assistant eine neue Entity-ID,
  übernimmt eq3_max sie als neue Quelle. Bisher war das virtuelle Gerät danach nicht
  verfügbar, bis man die Quelle von Hand neu wählte.

## [0.11.2] – 2026-12-02

### Neu
- **Umzug von FHEM** (#21): `tools/fhem_export.py` macht aus einer FHEM-Installation mit
  CUL_MAX die Exportdatei, die die Einrichtung übernimmt („JSON“). Es liest entweder fhem.cfg
  und fhem.save oder die Ausgabe von `jsonlist2 TYPE=MAX,TYPE=CUL_MAX` (geht auch mit
  configDB) und übernimmt Adresse, Seriennummer, Typ, Name (alias), Gruppe, Verknüpfungen und
  Konfiguration; die CUL_MAX-Adresse gibt es als Zentralen-Adresse aus. Nur
  Standardbibliothek, läuft direkt auf dem FHEM-Rechner.
- Import: Fenster-auf-Dauer, maximale Ventilöffnung und Ventil-Offset werden aus der
  Exportdatei übernommen, wenn sie drinstehen (der FHEM-Export hat sie, Homegear nicht).

### Dokumentation
- Neue Handbuchseite **„Umstieg von FHEM“** (Umstieg → Von FHEM): Exportdatei erzeugen,
  umziehen, was übernommen wird.

## [0.11.1] – 2026-11-26

### Geändert
- **Ist-Temperatur abfragen: Pause ab halber Sendezeit** (#20). Die Abfrage ist der
  verzichtbarste Funkverkehr. Hat ein Funkmodul in der letzten Stunde 18 s oder mehr gesendet
  (die Hälfte der erlaubten 36 s), stößt eq3_max über dieses Modul keine Thermostate mehr an,
  bis wieder Sendezeit frei ist; Bedienbefehle und Wochenprogramme gehen weiter sofort hinaus.
  Das gilt auch bei ausgeschalteter Sendezeitbremse. Bisher setzte die Abfrage erst aus, wenn
  das Funkmodul schon auf Sendezeit wartete – sechs Thermostate im 15-Minuten-Abstand konnten
  so allein die ganze Sendezeit aufbrauchen.

### Dokumentation
- README: eigener Abschnitt „Thermostatkarte“; Projektseite: „Neu in 0.8“ ersetzt durch
  „Was ist neu“ (0.8 bis 0.11), Startseite mit den Neuerungen von 0.10 und 0.11.
- Handbuch: neue Seite **„Aktionen und Automationen“** – alle Aktionen (eq3_max und die
  Standard-Aktionen von Home Assistant an MAX!-Geräten) mit Feldern, Rechten, Rückmeldung und
  Beispielen, dazu Auslöser, Attribute und fertige Automationen. Die bisherige Seite „Dienste“
  heißt jetzt „Optionen und Rechte“.
- Neue Bildschirmfotos (Stand 0.11): Seite „eQ-3 MAX!“ mit Tür- und Garagentor-Symbol und
  eigener Reihenfolge, „Anordnen“ am Handy, Karte mit neuer Kachel-Zeile; Seite und
  Startbild jetzt auch auf Englisch. Erzeugt mit `tools/screenshots.py` aus Testseiten mit
  Beispieldaten (`tests/card/panel-harness.html`).

## [0.11.0] – 2026-11-25

Die Thermostatkarte gehört jetzt zur Integration, und Seite wie Karte übernehmen die
Symbole aus Home Assistant.

### Hinzugefügt
- **Thermostatkarte wird mitgeliefert.** Die Karte `eq3-max-thermostat-card` liegt jetzt in
  der Integration und wird von ihr als Dashboard-Ressource eingetragen; sie ist damit immer
  in der passenden Version da und muss nicht mehr getrennt installiert werden. Karte und
  Integration tragen ab jetzt dieselbe Versionsnummer. Bestehende Dashboards laufen
  unverändert weiter (`type: custom:eq3-max-thermostat-card`). Werden die Ressourcen in
  `configuration.yaml` gepflegt, lädt die Integration die Karte selbst nach. Wird die
  Integration entfernt, verschwindet auch der Eintrag.
- **Symbole aus Home Assistant** (Diskussion #18). Die Seite „eQ-3 MAX!“ und die Karte
  zeigen das Symbol, das für die Entität in Home Assistant gewählt ist, etwa ein eigenes
  für eine Fußbodenheizung. Ein Fensterkontakt mit der Geräteklasse „Tür“ oder „Garagentor“
  erscheint als Tür bzw. Tor, offen wie geschlossen; die Karte nennt ihn dann auch
  „Tür offen“. Eingestellt wird beides wie gewohnt in den Einstellungen der Entität
  („Symbol“ und „Anzeigen als“).
- **Bereiche einklappen und anordnen** (Diskussion #18). Auf der Seite „eQ-3 MAX!“ klappt
  ein Klick auf die Überschrift eines Bereichs dessen Geräte ein und wieder auf; das merkt
  sich der Browser, am Handy können also andere Bereiche zu sein als am Rechner. Über
  „Anordnen“ lassen sich Bereiche und die Geräte darin mit Pfeilknöpfen verschieben. Die
  Reihenfolge wird je Benutzer in Home Assistant gespeichert und gilt auf allen Geräten;
  neue Bereiche und Geräte reihen sich dahinter ein, „Reihenfolge zurücksetzen“ stellt die
  alphabetische wieder her.

### Geändert
- **„Funkmodul wartet auf Sendezeit“** (#20). Die Seite unterscheidet jetzt, wer einen
  Befehl zurückhält: die Sendezeit-Grenze der Integration („wartet auf Sendezeit“) oder
  das Funkmodul selbst, dessen Firmware die 1-%-Regel einhält und den Befehl mit `LOVF`
  ablehnt („Funkmodul wartet auf Sendezeit“). Der Hinweis am Funkmodul sagt dazu, dass die
  Einstellung „Sendezeit begrenzen“ daran nichts ändert.

### Behoben
- **Karte, Layout „Kachel“: Text lief in die Sollwert-Knöpfe.** Mit externem Fühler und
  Luftfeuchte ragte die Zeile unter dem Messwert („47 % · Thermostat 20,5 °C“) auf schmalen
  Karten, etwa am Handy, in die Knöpfe für den Sollwert. Sie steht jetzt unter der Zeile mit
  Messwert und Knöpfen und hat die volle Breite.

### Umstieg von der getrennt installierten Karte
Wer die Karte bisher als eigenes Repository in HACS (oder von Hand unter `/config/www/`)
installiert hat, behält sie zunächst: Die Integration erkennt den vorhandenen Eintrag, lädt
ihre eigene Karte nicht zusätzlich und meldet das unter Einstellungen → Reparaturen. Karte
in HACS entfernen und Home Assistant neu starten – danach trägt die Integration ihre Karte
ein, an den Dashboards ist nichts zu ändern.

## [0.10.1] – 2026-11-22

Weniger Sendezeit, und die Sendezeit-Grenze hält auch über einen Neustart.

### Geändert
- **Virtuelles Wandthermostat: Takt nach Zahl der Räume.** Bis zwei Räume je Funkmodul geht
  die Raumtemperatur weiter alle 5 Minuten hinaus. Mit mehr Räumen wird der Takt für alle
  Räume dieses Moduls im gleichen Verhältnis länger (drei Räume: alle 7,5 Minuten), höchstens
  8 Minuten. Drei Räume brauchen damit rund 27 statt 40 s Sendezeit je Stunde und passen
  in die 36 s eines Funkmoduls. Ein Raum, der ohne Gruppe einzeln adressiert sendet, zählt
  je Thermostat. Ein Thermostat wartet knapp 10 Minuten auf sein Wandthermostat: Geht beim
  längeren Takt ein Telegramm verloren, regelt es bis zum nächsten nach dem eigenen Fühler.
  Das Protokoll nennt den Takt, sobald er sich ändert.
- **Wochenprogramm: unveränderte Tage werden nicht noch einmal gesendet.** Hat ein
  Thermostat einen Tag schon genau so quittiert, bekommt es ihn nicht erneut; das gilt je
  Gerät, auch für die übrigen Thermostate des Raums. Ein Tag, dessen Telegramme hinausgingen,
  ohne dass er quittiert wurde (fehlgeschlagenes oder abgebrochenes Schreiben, auch vor
  einem Neustart), geht immer hinaus. Der Dienst `eq3_max.set_week_profile` hat dafür
  das neue Feld `force` (auch unveränderte Tage schreiben), etwa wenn das Programm am Gerät
  geändert wurde. „Werksprogramm schreiben“ und „Feste Temperatur schreiben“ auf der Seite
  schreiben immer alles.

### Behoben
- **Die Sendezeit der letzten Stunde übersteht einen Neustart.** Bisher begann die
  Buchführung nach einem Neustart von Home Assistant oder der Integration bei null; mit
  „Sendezeit begrenzen“ konnten so innerhalb einer Stunde bis zu 72 s hinausgehen. Die
  Sendungen der letzten Stunde werden jetzt gespeichert und beim Start wieder angerechnet.
- **`ZERR…`-Zeilen des Funkmoduls zählen nicht mehr als Empfang.** culfw meldet damit den
  Zustand seines Senders nach einem Telegramm. Die Zeile galt bisher als empfangenes
  Telegramm und konnte verdecken, dass ein Funkmodul nichts mehr hört.

## [0.10.0] – 2026-11-21

### Hinzugefügt
- **Virtueller Fensterkontakt.** Auf der Seite „eQ-3 MAX!“ legt „Virtuelles Gerät anlegen“ einen
  Fensterkontakt an, der nur in Home Assistant existiert. Quelle ist ein beliebiger
  `binary_sensor` (z. B. ein Zigbee-Kontakt); „offen“ und „geschlossen“ gehen mit Quittung (das Thermostat bestätigt den Empfang) an
  jedes verknüpfte Heizkörperthermostat. Quittiert eines nicht, wird der Zustand alle 5 Minuten
  wiederholt, nach drei Fehlschlägen in Folge alle 15 Minuten, und einmal, wenn das Funkmodul
  wieder da ist; zwei Zustandswechsel an dasselbe Thermostat liegen mindestens eine Minute
  auseinander, und je Thermostat gehen höchstens 12 Telegramme je Stunde hinaus. Periodisch
  wird nichts gesendet. Nach einem Neustart wird nur gesendet, wenn der Zustand vom zuletzt
  zugestellten abweicht. Funktioniert mit jedem Funkmodul. Beim Anlegen wählt man kein
  Funkmodul: Ein virtuelles Gerät sendet über das Modul des jeweiligen Thermostats.
- **Virtuelles Wandthermostat.** Quelle ist ein Temperatur-`sensor` (°F und K werden
  umgerechnet). Die Thermostate eines Raums regeln nach dieser Temperatur statt nach ihrem
  eigenen Fühler. Eine Quelle, die sich 3 Stunden lang nicht gemeldet hat, gilt als nicht
  verfügbar; Sensoren, die nur bei einer Änderung neu schreiben (Template- oder
  Hilfssensoren), können deshalb zeitweise ausfallen; besser ein Gerätesensor, der
  regelmäßig meldet.
- **Virtuelles Wandthermostat: Temperatur.** Die Temperatur geht fest alle 5 Minuten raus,
  pünktlich. Ein Thermostat wartet knapp 10 Minuten auf sein Wandthermostat und regelt danach
  nach seinem eigenen Fühler (mit Funkfehler), bis das nächste Telegramm kommt. Ein
  Fensterwechsel geht sofort hinaus (höchstens einmal je Minute). Ein Telegramm
  (eine Funknachricht) genügt für den ganzen Raum, wenn alle seine Thermostate Gruppe und
  Funkmodul teilen (die Gruppe vergibt die Integration beim Verknüpfen), sonst geht sie an
  jedes Thermostat einzeln (etwa 13 s je Stunde und Thermostat; bei mehr als einem Thermostat
  regeln sie zeitweise nach ihrem eigenen Fühler; die Seite zeigt dann einen Hinweis und
  bietet „Für den Raum vergeben“ an). Ein Thermostat, das den virtuellen Raum
  verlässt, verliert seine Gruppen-ID. Eine fallende Temperatur wird in Schritten von
  höchstens 1,0 °C je Telegramm weitergegeben, damit die eingebaute Fenster-auf-Erkennung
  der Thermostate nicht anspringt.
- **Virtuelles Wandthermostat: Sollwert und Boost.** Sollwerte gleichen sich im Raum ab: Eine
  Änderung am Handrad erreicht nach wenigen Sekunden alle Thermostate des Raums, ebenso ein in
  Home Assistant gesetzter Sollwert. Automatik gibt es nur mit einem vollständigen, über
  eq3_max geschriebenen Wochenprogramm (jedes Temperaturtelegramm gibt den Thermostaten auch
  den Sollwert vor); ohne eines läuft der Raum manuell, und die Seite sagt das. In Automatik
  folgt der Raum dem Wochenprogramm; eine Änderung am Handrad oder in Home Assistant gilt bis
  zum nächsten Schaltpunkt. Eine Abwesenheit endet von selbst zur eingestellten Zeit; danach
  gilt wieder, was vorher galt. Boost bleibt beim Thermostat, an dem
  er ausgelöst wurde (das Wandthermostat zeigt weiter den Modus des Raums); ein Boost am
  virtuellen Wandthermostat gilt für den ganzen Raum und endet mit der Boost-Dauer der
  Thermostate, spätestens nach einer Stunde.
- **Virtuelles Wandthermostat: erstes Verknüpfen.** Das erste verknüpfte Thermostat gibt Sollwert,
  Modus, Wochenprogramm und Komfort-/Eco-/Fenster-Einstellungen an ein virtuelles
  Wandthermostat ab, das noch keinen eigenen Sollwert hat; was dort schon eingetragen ist,
  bleibt, und eine Fenster-auf-Temperatur oder ein Boost wird nicht zum Sollwert des Raums;
  später verknüpfte bekommen Sollwert und Modus des Raums. Ihr Wochenprogramm wird nicht
  ungefragt überschrieben (die Seite zeigt einen Hinweis und bietet an, das Raumprogramm zu
  kopieren).
- **Virtuelle Geräte: Gut zu wissen.** Ein virtuelles Wandthermostat kostet etwa 13 s
  Sendezeit je Stunde (von 36 s je Funkmodul); ein Funkmodul reicht für zwei. Mit der Option
  „Sendezeit auf 36 s begrenzen“ bleiben 10 s je Stunde für Befehle frei; ohne sie entscheidet
  das Funkmodul selbst. Die mit einem virtuellen Wandthermostat verknüpften Thermostate müssen
  an einem per USB oder seriell angeschlossenen Funkmodul hängen, nicht an einem
  Netzwerkmodul; einen Eco-Taster gibt es nicht. Ein langer Auftrag kann einen Raum bis zu
  etwa einer Stunde ohne Temperatur lassen. Läuft Home Assistant nicht, antwortet niemand für das Wandthermostat: Die
  Thermostate heizen weiter mit ihrem eigenen Fühler, eine Sollwertänderung am Handrad kann
  sie aber bis zu einer Stunde stumm machen; eine technische Abhilfe gibt es nicht. Dasselbe
  gilt, solange die Integration nicht geladen ist (Funkmodul fehlt, Integration deaktiviert
  oder wird neu geladen). Vor dem Wechsel auf eine Version vor 0.10.0 alle virtuellen Geräte
  entfernen: Eine ältere Version hält sie für echte Geräte an einer Adresse, unter der
  niemand antwortet.
  „Entfernen“ löst zuerst die Verknüpfungen. „Trotzdem entfernen“ löscht sofort; ein
  Thermostat, das die Verknüpfung noch kennt, kann dann bis zu einer Stunde verstummen.
  Einzelheiten im Handbuch unter „Virtuelle Geräte“.

### Geändert
- **Geändertes Verhalten: Ein Sollwert in Automatik gilt bis zum nächsten Schaltpunkt.** Wer in
  Home Assistant (oder auf der Thermostat-Karte) die Temperatur eines Thermostats ändert, das
  in Automatik läuft, bekommt jetzt dasselbe wie am Handrad: Der Wert gilt bis zum nächsten
  Schaltpunkt des Wochenprogramms, das Thermostat bleibt in Automatik und folgt danach wieder
  seinem Programm. Bisher schaltete jede Änderung aus Home Assistant dauerhaft auf manuell.
  Das gilt auch für die Presets „Komfort“ und „Eco“. Wer einen Wert dauerhaft halten will,
  schaltet zuerst auf „Heizen“ (manuell) oder schickt `hvac_mode: heat` mit der Temperatur.
  `hvac_mode: auto` mit einer Temperatur kehrt zum Programm zurück und hält diese Temperatur
  bis zum nächsten Schaltpunkt (bisher wurde die Temperatur dabei übergangen). Das Preset
  „keins“ beendet in Automatik eine solche Änderung und kehrt zum Programm zurück; „Komfort“
  und „Eco“ bleiben in Automatik angezeigt, solange der Wert gilt. Kommt der Befehl beim
  Thermostat nicht rechtzeitig an – bis zum nächsten Schaltpunkt oder, wenn eq3_max das
  Wochenprogramm nicht kennt, innerhalb von 15 Minuten –, wird er nicht mehr wiederholt;
  stattdessen geht das Thermostat zurück in die reine Automatik (sein Programm). Solange eine
  solche Änderung aus Home Assistant gilt, pausiert die Abfrage der Ist-Temperatur für dieses
  Thermostat (höchstens 12 Stunden). Im manuellen Betrieb und bei „Abwesend“ oder „Boost“ ändert sich nichts. Im Raum
  eines virtuellen Wandthermostats ohne Wochenprogramm bleibt jeder Sollwert manuell.
- **Installation über die HACS-Suche.** eq3_max steht seit dem 19.11.2026 im Standardkatalog
  von HACS. README und Website beschreiben deshalb zuerst die Suche nach „eQ-3 MAX!“ in HACS;
  der Umweg über „Benutzerdefinierte Repositories“ entfällt.

### Behoben

- **Wochenprogramm tageweise für einen Raum: kein Thermostat des Raums bleibt mehr mit
  fehlenden Tagen zurück.** Wurden kurz nacheinander Tage für einen Raum geschrieben (etwa
  erst Montag bis Freitag, dann das Wochenende), bekam ein Thermostat des Raums, das noch mit
  den ersten Tagen beschäftigt war, die weiteren nicht – nur eine Warnung im Log. Jetzt
  schreibt die Integration sie ihm im Anschluss; der Reiter „Wochenprogramm“ zeigt sie bis
  dahin als offen. Beim virtuellen Wandthermostat wartet der Aufruf, bis die Thermostate des
  Raums fertig sind; scheitert eines, steht der Grund an diesem Thermostat.
- **Wochenprogramm für einen ganzen Raum: jedes Thermostat wird nur einmal beschrieben.**
  Waren Wandthermostat und Heizkörper zusammen ausgewählt (etwa per Bereich im Reiter
  „Wochenprogramm“ oder beim Kopieren), bekamen die Heizkörper das Programm doppelt – einmal
  als Raummitglied, einmal als eigenes Ziel; das kostete Funkzeit. Die Quelle einer Kopie
  innerhalb eines Raums wird nicht mehr neu beschrieben.

## [0.9.3] – 2026-11-19

### Hinzugefügt
- **Warteschlange ansehen.** „Warteschlange N“ im Kopf der Seite „eQ-3 MAX!“ ist jetzt ein
  Knopf: ein Klick klappt die Liste der anstehenden Befehle auf – je Befehl das Gerät, die
  Art (Sollwert / Betriebsart, Wochenprogramm mit Wochentag, Einstellungen, Verknüpfung mit
  Partner, Uhrzeit, Werksreset …) und der Zustand („wird gesendet“, „wartet auf Sendezeit“,
  „wartet“, ab dem zweiten Versuch mit Zähler). Die Reihenfolge ist die Sendereihenfolge;
  der Befehl, der gerade auf Sendung ist, steht zuerst. Bei mehreren Funkmodulen ist die
  Liste je Modul gegliedert. Die WebSocket-Übersicht (`eq3_max/overview`) liefert dafür je
  Funkmodul das neue Feld `pending`.

### Behoben
- **Seite: „wartet auf Sendezeit“ nicht mittig.** Der Hinweis am Funkmodul brach bei wenig
  Platz im Inneren um und stand dann linksbündig. Er bleibt jetzt einzeilig und mittig; wird
  es eng, rutscht er als Ganzes in die nächste Zeile.

## [0.9.2] – 2026-11-19

### Hinzugefügt
- **Anlernen: Warnung bei Geräten, die noch an einer anderen Zentrale angelernt sind.** Ein
  solches Gerät (gebraucht gekauft, aus einem anderen MAX!-System) schickt seine
  Anlernanfrage an seine alte Zentrale; die Integration beantwortet sie nie – bisher ohne
  jeden Hinweis. Bei offenem Anlernfenster steht jetzt pro Gerät einmal eine Warnung im Log,
  und die Seite „eQ-3 MAX!“ zeigt unter dem Anlern-Knopf einen Hinweis: Gerät auf
  Werkseinstellungen zurücksetzen und neu anlernen. Bei geschlossenem Fenster bleibt es
  still, damit MAX!-Geräte der Nachbarn das Log nicht füllen.
- **Verknüpfungsaufträge abbrechen.** Ein offener oder fehlgeschlagener Auftrag lässt sich
  jetzt verwerfen, ohne dass etwas gesendet wird: Knopf „Auftrag abbrechen“ auf der Seite
  „eQ-3 MAX!“ (Reiter Verknüpfungen), Dienst `eq3_max.cancel_link` und WebSocket-Befehl
  `eq3_max/cancel_link`. Bisher blieb ein Auftrag, der nie abgeschlossen werden kann – z. B.
  ein vom Gerät abgelehntes Lösen zu einem inzwischen gelöschten Partner –, für immer stehen
  und ließ sich nur durch Stoppen von Home Assistant und Bearbeiten der Speicherdatei entfernen.

### Geändert
- **Verknüpfungen und Aufträge zu gelöschten Geräten fallen beim Start weg,** soweit sich
  nichts mehr tun lässt: eine Verknüpfung ohne offenen Auftrag, ein vom Gerät abgelehntes Lösen,
  ein Verknüpfen. Ein noch wartendes Lösen bleibt stehen – es kann weiter ankommen (z. B. am
  Fensterkontakt, nachdem sein Thermostat zurückgesetzt und gelöscht wurde) und lässt sich
  sonst mit „Auftrag abbrechen“ verwerfen. Nach „Gerät löschen“ behielten die übrigen Geräte
  das gelöschte bisher als Partner samt offener Aufträge.
- **Seite „eQ-3 MAX!“: Verknüpfungen mit Bereich.** Partner und offene Aufträge stehen als
  „Name · Bereich“ da, wie schon die Auswahlliste (Diskussion #12).

### Behoben
- **Seite „eQ-3 MAX!“: Wochenprogramm ließ sich nicht bearbeiten.** „Punkt hinzufügen“ tat
  nichts, und bei einem Gerät ohne gültiges Programm (z. B. nach einem Werksreset) ging der
  Reiter gar nicht auf: Die Prüfung der Punkte stürzte ab, sobald sie etwas zu melden hatte
  (`t is not a function`). Die Thermostatkarte war nicht betroffen (#13).

Die Warnung beim Anlernen und das Abbrechen von Aufträgen stammen von @BSass (#14, #15).

## [0.9.1] – 2026-11-17

### Hinzugefügt
- **Seite „eQ-3 MAX!“: Sollwerte 4,5 und 30,5 °C wahlweise als „Off“ und „On“,** wie auf dem
  Display der Geräte. Einschalten unter Einstellungen → Geräte & Dienste → eQ-3 MAX! →
  Konfigurieren → Einstellungen; ohne die Option bleibt es bei den Zahlen. Die
  Thermostat-Entitäten melden weiter die Temperatur (#11).

## [0.9.0] – 2026-11-17

### Geändert
- **Entitäten eines Vorgängers werden erst nach Bestätigung übernommen.** Bisher ersetzte die
  Einrichtung die Registry-Einträge der Vorgänger (`homematic`, `max_cul`) von selbst. Jetzt
  bleiben sie unangetastet, und eine Reparatur listet sie auf; erst **Absenden** entfernt sie und
  überträgt Entity-ID, Bereich, Name, Symbol, Aliase und Labels auf die Entitäten von eQ-3 MAX!.
  Bis dahin stehen diese mit einem Zusatz (`_2`) daneben.
- **Template-Entitäten werden nie angefasst.** Eine Template-Entität auf einer ID, die eQ-3 MAX!
  gern hätte (z. B. `sensor.<name>_ventil`), behält ihren Platz; wer die ID freigeben will,
  löscht sie selbst.

## [0.8.6] – 2026-11-17

### Behoben
- **Meldet ein Fensterkontakt an einen Partner, gilt die Verknüpfung als bestätigt (#6).** Ein
  Kontakt hatte eine Verknüpfung angenommen, seine Quittung kam aber nie an: Sie blieb auf
  „wartet“ oder „fehlgeschlagen“, obwohl Heizkörper- und Wandthermostat längst auf das Fenster
  reagierten. Ein Telegramm des Kontakts (oder Eco-Tasters) an den Partner zählt jetzt als
  Quittung, gesendet wird nichts mehr.
- Der Telegramm-Mitschnitt zeigt den Zustand jeder wartenden Verknüpfungsänderung eines
  schlafenden Geräts.

### Geändert
- **Wochenprogramm kopieren: Ziele nach Bereich gruppiert, mit Häkchen „ganzer Bereich“**
  (Diskussion #9). Gleich benannte Geräte sind am Raum zu unterscheiden. Ein Hinweis sagt, dass
  verknüpfte Thermostate eines Raums das Programm mitbekommen, ein Gerät je Raum also reicht.

## [0.8.5] – 2026-11-16

### Behoben
- **Eine späte Wiederholung eines Eco-Taster-Drucks zählt nicht mehr als neuer Druck.** Ein
  Taster, der die Quittung nicht hört, sendet den Druck mit derselben Nummer erneut, am
  15.11.2026 noch 52 s später, und schaltete so ein Licht wieder an (der Filter reichte nur
  30 s). Dieselbe Nummer wie beim letzten Druck gilt jetzt 10 Minuten lang als dieser Druck;
  jede Wiederholung steht im Telegramm-Trace.
- **Eine Verknüpfung je Druck auf die Anlerntaste.** Nach einer Verknüpfung hörte ein
  Fensterkontakt nicht mehr zu, die nächste ging neunmal ins Leere (#6). Jetzt bringt der
  nächste Druck die nächste Verknüpfung; hat der Kontakt einen Partner, kommen die übrigen
  auch beim nächsten Fenster öffnen/schließen.
- **„In den Editor“ beim Wochenprogramm zeigt Temperaturen mit Nachkommastelle (#10).** 17,5 °C
  kam als „17,5“ in den Editor, das nimmt ein Zahlenfeld nicht an, es blieb leer.

## [0.8.4] – 2026-11-15

### Behoben
- **Fensterkontakte ohne Partner lassen sich verknüpfen (#6).** Ein solcher Kontakt spricht
  nur mit der Zentrale und schläft nach deren Quittung sofort wieder ein, die Verknüpfung
  blieb deshalb dauerhaft „ausstehend“. Jetzt gehen wartende Verknüpfungen raus, sobald sich
  der Kontakt neu bei seiner Zentrale meldet: Anlerntaste kurz drücken (LED blinkt). Er hört
  dann einige Sekunden zu, die Verknüpfung wird in der Zeit alle halbe Sekunde wiederholt.
  Nach 5 Runden aufgegebene Verknüpfungen werden dabei ebenfalls erneut gesendet.
  (Batteriewechsel reicht nicht: Ein Fensterkontakt meldet sich nach dem Neustart nicht bei
  seiner Zentrale.)
- Fensterkontakte bekommen nach ihrer Anmeldung keine Uhrzeit mehr: Sie haben keine Uhr und
  haben sie nie quittiert (vier unnötige Sendungen).
- **Verknüpfungsaufträge an schlafende Geräte zählen Runden je Ereignis.** Wiederholungen und
  Meldungen an Partner innerhalb weniger Sekunden zählen als eine der 5 Runden; bisher
  verbrauchte ein Fenster-Ereignis mehrere, und nach zwei Ereignissen war Schluss.
- **Das Panel nennt bei wartenden Fensterkontakten die Anlerntaste** („bitte Anlerntaste kurz
  drücken (oder Fenster öffnen und schließen)“) – für einen Kontakt ohne Partner der einzige Weg.

## [0.8.3] – 2026-11-14

### Behoben
- **Fensterkontakte behalten über Neuladen und Neustart den Zeitpunkt, zu dem sie wirklich auf-
  oder zugingen.** Home Assistant datierte jedes Fenster auf das Neuladen; Heizungssteuerungen, die
  warten, bis ein Fenster eine Weile zu ist (z. B. der Blueprint Advanced Heating Control),
  behandelten dann jeden Raum als „Fenster gerade geschlossen“ und ließen in der Zeit eine
  Absenkung aus.

### Geändert
- **Verknüpfungsaufträge an Fensterkontakte und Eco-Taster geben nach 5 Meldungen des Geräts ohne
  Quittung auf** und stehen dann als „fehlgeschlagen“ da; „Erneut senden“ auf der Seite „eQ-3 MAX!“
  beginnt neu. Vorher kostete jede Meldung eines Geräts, das den Auftrag nie annahm, dauerhaft
  Sendezeit (z. B. hinter einem Funkmodul, dessen Firmware quittiert, #6, Diskussion #8).

## [0.8.2] – 2026-11-14

### Hinzugefügt
- **Bereich direkt auf der Seite „eQ-3 MAX!“ setzen**: Im Seitenfenster eines Geräts steht neben dem
  Gerätetyp eine Bereichsauswahl (schreibt in die Geräteverwaltung von Home Assistant) – für neue
  Geräte kein Umweg über die Geräteseite mehr (#7).

### Geändert
- **Der Anlern-Knopf (`button.eq3_max_anlernen`) ist nur noch für Administratoren**, wie Verknüpfen und
  Werksreset (Automationen dürfen weiter). Das Anlernen auf der Seite „eQ-3 MAX!“ war es schon immer.

## [0.8.1] – 2026-11-14

### Hinzugefügt
- **Bereich in der Partnerliste** der Seite „eQ-3 MAX!“ („Heizkörper · Wohnzimmer“): Geräte mit
  gleichem Namen lassen sich unterscheiden (#7).
- **„Mit allen Geräten im Bereich verknüpfen“**: verknüpft ein Gerät mit allen passenden Geräten
  desselben Home-Assistant-Bereichs (Wandthermostat ↔ Heizkörper, Fensterkontakt/Taster ↔
  Thermostate); die Seite zeigt vorher, welche Verknüpfungen beauftragt werden (#7).

## [0.8.0] – 2026-11-14

### Hinzugefügt
- **Anzeige am Wandthermostat: Soll- oder Ist-Temperatur.** Neue Auswahl
  `select.<gerät>_anzeige` (Kategorie Konfiguration) und Satz **Anzeige** auf der Seite
  „eQ-3 MAX!“. Am Gerät selbst ist der Menüpunkt „S-A“ gesperrt, solange es an einer
  Zentrale angelernt ist; die Integration setzt die Anzeige deshalb per Funk (Telegramm 0x82,
  wie FHEM). Der Wandthermostat meldet die Einstellung in seinem vollen Status selbst: Bis zu
  dieser Meldung (Quelle `gemeldet`) oder der Quittung (Quelle `gesetzt`) ist der Wert
  unbekannt, eine Werksvorgabe wird nicht angenommen. Gewünscht in Discussion #5.
- **Presets „Komfort“ und „Eco“** an jedem Thermostat: Handbetrieb auf der Komfort- bzw.
  Eco-Temperatur der Gerätekonfiguration (Telegramm 0x40, wie FHEM). Wird auch angezeigt,
  wenn der Sollwert auf anderem Weg dort landet; ein offenes Fenster geht vor. Eco zählt nicht
  als Komfortwert für die Rückkehr nach Abwesend/Boost.
- **Gruppen-ID**: je Thermostat setzen (0x22) oder entfernen (0x23), oder „Für den Raum
  vergeben“ für ein Thermostat und die mit ihm verknüpften (freie oder schon gemeinsame ID).
  Gilt nach der Quittung, sonst erneut mit der nächsten Meldung, nach Werksreset
  zurückgegeben. „Für den Raum vergeben“ entfernt dieselbe ID einmal bei allen anderen Thermostaten
  (die Geräte melden ihre Gruppe nicht; eine alte aus Cube-/Homegear-Zeiten würde mitschalten). Panel:
  Reiter Verknüpfungen; WebSocket-Befehl `eq3_max/set_group`.
- **Zwischenstecker (BC-TS-Sw-Pl, Gerätetyp 8)** wird angelernt statt als unbekannter Typ
  verworfen: erscheint mit RSSI und „zuletzt gemeldet“, seine Telegramme stehen für einen
  Mitschnitt im Log (INFO). Steuerung folgt.
- **Attribute für die Thermostatkarte** (`eq3-max-thermostat-card`, eigenes Repo) an jedem
  Thermostat: `fenster` (Fensterkontakte des Geräts und seines Raums), `raum` (Thermostate
  des Raums), `wochenprogramm`, `wochenprogramm_schreibt`, `wochenprogramm_fehler`,
  `einstellungen_frei`, `wochenprogramm_frei`. Nicht im Recorder.
- **Optionen „Benutzer ohne Admin-Rechte dürfen Geräteeinstellungen / Wochenprogramme
  ändern“** (beide Vorgabe an). Die Integration setzt sie durch: Entitäten und Dienste lehnen
  Benutzer ohne Admin-Rechte ab, wenn aus; Automationen und Admins dürfen immer.
- **Ist-Temperatur abfragen** bei Heizkörperthermostaten: `select.<gerät>_ist_abfragen`
  (aus, alle 15/30/60/120/240 min). Nur wenn das Gerät nicht von selbst gemeldet hat: Sollwert
  +0,5 °C, bis es seinen Status schickt (etwa 1 min), dann zurück; in HA unsichtbar.
- **Erklärtexte** zu jedem Einstellwert auf der Seite „eQ-3 MAX!“: Mouseover-Text und ein ⓘ,
  das ihn aufklappt (für Handy und Tablet).
- WakeUp-Telegramm (0xF1) im Protokoll und im Hub (`wake_up`); noch nicht von selbst
  genutzt, ob es bei Telegrammserien hilft, wird erst gemessen.

### Behoben
- **Mehrere Funkmodule senden nicht mehr gleichzeitig.** Jedes Modul hatte seine eigene
  Warteschlange; eine raumweite Änderung (Wandthermostat an einem Modul, Heizkörper am anderen)
  ging auf beiden innerhalb von Millisekunden raus, die Telegramme überlagerten sich, und mit
  gleichem Wiederholtakt bei jedem Versuch erneut – keins der Geräte quittierte, beide zeigten
  Funkfehler. Jetzt sendet immer nur ein Modul und wartet seine Quittung ab.

### Geändert
- **Werksreset, Verknüpfen, Lösen und die Funkmodul-Auswahl nur noch für Administratoren.**
  Automationen, die durch ihren Auslöser laufen (ohne Benutzer), dürfen weiter; ein von einem
  Benutzer gestartetes Skript gilt als dieser Benutzer. Bisher konnte jeder HA-Benutzer
  diese Dienste aufrufen.

## [0.7.2] – 2026-11-13

### Behoben
- Ein Eco-Taster wiederholt einen Druck, dessen Quittung er nicht angenommen hat, mit
  derselben Nummer, manchmal erst 8–12 s später. Wiederholungen wurden nur 5 s lang
  herausgefiltert; eine späte zählte als zweiter Druck, und eine Automation, die ein Licht
  umschaltet, schaltete es gleich wieder zurück. Wiederholungen werden jetzt 30 s lang
  erkannt; ein neuer Druck hat immer eine neue Nummer.

### Hinzugefügt
- Community-Dateien: Issue-Formulare (Fehlerbericht, Wunsch), Vorlage für Pull Requests,
  CONTRIBUTING.md, Verhaltenskodex (Contributor Covenant 2.1), SECURITY.md mit vertraulicher
  Meldung von Sicherheitslücken; GitHub Discussions für Fragen.

## [0.7.1] – 2026-11-11

### Behoben

- Die Wochentags-Auswahl der Wochenprogramm-Aktionen hatte Schlüssel mit Großbuchstaben
  (`Montag`), die Home Assistant für Übersetzungen nicht annimmt (hassfest schlug fehl, die
  Auswahl blieb unübersetzt). Die Werte sind jetzt klein geschrieben (`montag` …); die Aktionen
  nehmen wie bisher jede Schreibweise an.

## [0.7.0] – 2026-11-11

### Hinzugefügt

- **Deutsch und Englisch:** Geräte- und Entitätsnamen, Auswahlwerte, Fehlermeldungen,
  Einrichtungs- und Optionsdialoge sowie die Seite „eQ-3 MAX!“ folgen der Sprache von Home
  Assistant bzw. des Benutzers. Entity-IDs bestehender Installationen bleiben, wie sie sind.
  Projektseite und README gibt es auf Englisch und Deutsch, den Changelog auf Englisch ab
  dieser Version.
- **Funkmodule umbenennen**, auch das Hauptmodul: Stift an der Kachel des Moduls auf der Seite
  „eQ-3 MAX!“ oder Optionen → „Funkmodule“ → „Funkmodul umbenennen“ (WebSocket
  `eq3_max/rename_radio`), etwa „EG“ statt „Hauptmodul“. Entity-IDs, die Attribute `rssi_<modul>` und die
  Zuordnung der Geräte bleiben.
- **Anlernen über ein gewähltes Funkmodul:** Auf der Seite „eQ-3 MAX!“ lässt sich neben
  „Anlernen“ das Modul wählen; nur dieses antwortet, das Gerät wird ihm zugeordnet
  (WebSocket `eq3_max/pair` mit `radio`, Übersicht `pairing_radio`).
- **Im Netzwerk suchen:** Einrichtung, „Funkmodule“ und „Verbindung ändern“ fragen auf Wunsch
  alle Adressen im Netz von Home Assistant auf Port 2323 ab (höchstens 254, wenige Sekunden)
  und listen, was als culfw antwortet. Bereits eingerichtete Module werden nicht angefragt.
- **Geflashter MAX! Cube wird von selbst entdeckt:** a-culfw gibt dem Cube eine
  Netzwerkadresse `00:80:41:…`; Home Assistant meldet ihn unter „Entdeckt“. Von dort wird er
  eine neue Zentrale oder ein weiteres Funkmodul eines bestehenden Eintrags.
- Bekommt ein so entdeckter Cube per DHCP eine neue IP-Adresse, trägt die Integration sie
  selbst nach und lädt neu.
- **Raumwerte gelten für den ganzen Raum.** Die Geräte speichern ihre Einstellungen jedes
  für sich und gleichen sie nicht untereinander ab; an einer Zentrale angelernt ist das Menü
  des Wandthermostats gesperrt. Ändert man an einem Thermostat einen Raumwert, übernehmen ihn
  jetzt alle Thermostate, die über ein Wandthermostat mit ihm verknüpft sind: Komfort- und
  Eco-Temperatur, Minimal- und Maximaltemperatur, Fenster-auf-Temperatur und -Dauer,
  Boost-Dauer und -Ventilöffnung, Entkalkung sowie das **Wochenprogramm**. Je Gerät bleiben
  Temperatur-Offset und Ventilgrenzen.
- **Boost-Dauer am Wandthermostat:** Es zählt den Boost nach seiner eigenen Dauer herunter und
  bekommt dafür `select.<wt>_boost_dauer`.
- **Zurückgesetztes Gerät wird wiederhergestellt:** Lernt man ein bekanntes Gerät nach einem
  Werksreset neu an (es behält Adresse und Seriennummer, sein Name und seine Entitäten
  bleiben), spielt die Integration ihm alles wieder auf, was sie von ihm weiß: seine Seite
  der Verknüpfungen, beide Einstellungssätze, den Sollwert, das gespeicherte Wochenprogramm
  und die Uhrzeit. Der Weg, alte unbekannte Verknüpfungen in einem Gerät loszuwerden.
- **Uhr eines Thermostats stellen:** Dienst `eq3_max.set_time` und Knopf „Uhr jetzt stellen“
  im Reiter „Wochenprogramm“. Stellt auf die Ortszeit von Home Assistant, das Gerät
  quittiert. Die Thermostate schalten ihr Wochenprogramm nach der eigenen Uhr; nach einem
  Batteriewechsel mit Eingabe von Hand geht sie oft falsch.
- **Altverknüpfung an einem Gerät löschen:** `eq3_max.unlink` mit `force: true` entfernt einen
  Partner nur am genannten Gerät, auch wenn die Integration die Verknüpfung nicht kennt. Für
  Überbleibsel getauschter oder umgezogener Thermostate: Das Gerät funkt sonst weiter an den
  alten Partner, ein Wandthermostat meldet deshalb bei jeder Sollwertänderung Funkfehler, ein
  Fensterkontakt wiederholt minutenlang.
- **Netzwerkmodul wird überwacht:** Kam 20 s lang nichts, fragt die Integration das Modul
  nach seinem Zustand (`X`). Antwortet es nicht oder hat es seine Einstellungen verloren
  (Neustart des Cubes), wird es sofort neu verbunden und eingerichtet. Bisher blieb ein neu
  gestarteter Cube bis zu anderthalb Minuten „verbunden“ und taub.

### Geändert

- Die Integration hängt jetzt von Home Assistants `network`-Integration ab (für die Suche).
- Logmeldungen und Modellnamen der Geräte sind englisch („Radiator thermostat“,
  „Wall thermostat+“ …). Die Dienste nehmen Wochentage deutsch oder englisch, in beliebiger
  Schreibweise (`montag`, `Monday`, `alle`, `all`); die Auswahl im Aktionsdialog zeigt sie in der Sprache des Benutzers.
- Nach einem Verbindungsabbruch kommt der erste neue Versuch nach 3 s statt nach 30 s.
- **Quittungen: genau eine je Meldung.** Mit einem **USB-Hauptmodul** beantwortet nicht mehr
  die Firmware (`Za`) die Meldungen von Fensterkontakten, Tastern und Wandthermostaten,
  sondern die Integration: sofort und vor jeder weiteren Verarbeitung, ohne Weckpräambel
  (`Zf`), über das Funkmodul, das das Telegramm zuerst geliefert hat, in der Form von
  Homegear (Flags `02`); alle Module bekommen `Za000000`. Mit einem **Netzwerk-Hauptmodul**
  (Cube, CUN) quittiert weiter dessen Firmware, weil der Weg über das Netzwerk für einen
  Fensterkontakt zu lange dauert; Zusatzmodule quittieren in keinem Fall mehr selbst.

### Behoben

- **Mehrere Funkmodule: Geräte meldeten Funkfehler.** Jedes Modul quittierte Telegramme an
  die Zentrale selbst (`Za`); zwei Quittungen im selben Augenblick störten sich, das Gerät
  wiederholte und meldete Funkfehler (Wandthermostat). Jetzt ist die Auto-Quittung der
  Firmware bei allen Modulen abgeschaltet, und die Integration quittiert selbst (siehe
  „Geändert“).
- **Neustart eines Geräts (Batteriewechsel):** Es fragt die Uhrzeit an und meldet sich gleich
  danach wieder bei seiner Zentrale an. Die Zeitantwort mit ihren Wiederholungen (12 s) stand
  der Anmeldeantwort im Weg. Jetzt wird bei der Anmeldung die laufende Zeitantwort aufgegeben,
  die Anmeldung sofort beantwortet und die Uhrzeit danach geschickt. Ein Wandthermostat
  verlangt Datum und Uhrzeit trotzdem am Gerät: Während dieser Eingabe nimmt es keine
  Funkantwort an.
- **Wandthermostat meldete Funkfehler, nachdem seine Uhr von Hand gestellt wurde.** Es gibt
  seine Uhrzeit dann an die Zentrale weiter und erwartet eine Quittung; ohne Antwort
  wiederholt es dreimal und setzt den Funkfehler, der bis zum nächsten Batteriewechsel stehen
  bleibt. Die Integration quittiert diese Zeitmeldung jetzt und schickt die richtige Uhrzeit
  zurück, wenn die gemeldete mehr als eine Minute abweicht.
- **nanoCUL hing nach zwei Sendebefehlen kurz hintereinander.** Wurde eine Antwort zugunsten
  einer dringenderen aufgegeben (Zeitantwort für die Anmeldung eines neu gestarteten Geräts),
  bekam der Stick das nächste Telegramm, während er das vorige noch sendete, und blieb bis zum
  Aus- und Einstecken stumm. Das nächste Telegramm wartet jetzt, bis das vorige gesendet ist.
- **Seite „eQ-3 MAX!“ auf dem Handy:** Aus dem Gerätefenster kam man nicht zurück (es füllt
  dort den Bildschirm, das Schließen-Kreuz lag unter der Statusleiste). Jetzt gibt es oben
  links einen Zurück-Knopf, Abstand zur Statusleiste, und die Zurück-Geste schließt das
  Fenster, statt die Seite zu verlassen. Die Reiter lassen sich seitlich schieben, und ein
  Wisch nach links oder rechts wechselt den Reiter.
- Ein abgelehnter Löschauftrag für einen Partner, den auch die Integration nicht kennt, blieb
  als „abgelehnt“ stehen und ließ das Gerät als ausstehend erscheinen.
- Home Assistant 2026.11 meldete bei Diensten und auf der Seite „eQ-3 MAX!“ den veralteten
  Zugriff `DeviceEntry.config_entries` (Abschaltung 2027.10); die Integration nimmt jetzt
  `config_entry_id`.
- Doku: Die FAQ beschrieb noch die Quittung durch die Firmware; neu ist ein Eintrag zu
  Thermostaten, die plötzlich auf 12 °C stehen (eigene Fenster-auf-Erkennung,
  Heizungs-Automationen mit Schnappschuss). Die Funkfehler-Anzeige eines Wandthermostats
  geht auch ohne Batteriewechsel wieder aus.
- Doku: Der Sendezeit-Vorrat der Firmware hängt vom Gerät ab (nanoCUL/CUL 9 s, Cube und
  MapleCUN 36 s); 0.6.4 nannte pauschal 9 s.
- Doku: Ein geflashter Cube, der am LAN hängt und aus einem USB-Anschluss von Router, NAS
  oder Rechner versorgt wird, startet im Funkbetrieb immer wieder neu (Fehler in a-culfw);
  er gehört an ein Netzteil.

## [0.6.4] – 2026-11-10

### Behoben

- **Wochenprogramm brach nach einigen Tagen ab** (GitHub #2). culfw/a-culfw lässt am
  nanoCUL/CUL höchstens 9 s Sendezeit am Stück zu (am Cube 36 s; in der ersten Fassung dieses
  Eintrags stand pauschal 9 s) und lehnt danach mit `LOVF` ab, bis wieder Zeit nachgelaufen
  ist (10 ms je Sekunde). Eine ganze Woche braucht mehr; der Dienst gab nach 10 Minuten auf und
  ließ die restlichen Tage weg. Jetzt gibt es keine Frist mehr: Das Schreiben läuft als Auftrag
  der Integration weiter, auch wenn die Seite geschlossen wird oder der Aufrufer nicht mehr
  wartet, und dauert bei leerem Vorrat eben eine Viertelstunde und mehr.
- Bei `LOVF` fragte die Integration jede Sekunde neu an und schrieb jedes Mal eine Warnung ins
  Log. Jetzt wartet sie 10 s und meldet es einmal je Befehl. Ein abgelehntes Telegramm zählt
  nicht mehr als Sendezeit und nicht mehr als Sendeversuch.
- „Werksprogramm schreiben“ schickte Werktage und Wochenende als zwei Aufträge nacheinander
  von der Seite aus; wurde sie dazwischen geschlossen, fehlte das Wochenende. Jetzt ist es ein
  Auftrag.
- Zusätzliche Funkmodule wurden beim Anlegen noch mit dem veralteten Parameter `via_device`
  verknüpft; Home Assistant meldete bei jedem Start „deprecated `via_device` parameter … stops
  working in 2027.8.0“. Das Funkmodul wird jetzt direkt mit `via_device_id` unter das Hauptmodul
  gehängt. (Danke an BSass, GitHub #3.)

### Hinzugefügt

- Reiter „Wochenprogramm“: zeigt ein laufendes Schreiben (noch offene Tage, auch nach dem
  Wiederöffnen der Seite) und den Grund, wenn das letzte Schreiben abgebrochen ist.
- Funkmodul-Kachel: „wartet auf Sendezeit“, solange ein Befehl wegen der 1-%-Regel zurückgehalten
  wird (Bremse der Integration oder `LOVF` der Firmware).
- Übersicht (WebSocket): `week_profile_writing`, `week_profile_error` je Gerät, `waiting_budget`
  je Funkmodul; `eq3_max/set_week_profile` nimmt mit `days` ein eigenes Programm je Wochentag.

### Geändert

- Solange ein Wochenprogramm auf ein Thermostat geschrieben wird, wird ein zweites Schreiben
  für dasselbe Gerät abgelehnt („wird gerade geschrieben“).

## [0.6.3] – 2026-11-09

### Hinzugefügt

- Reiter „Wochenprogramm“, Abschnitt **Löschen** mit zwei Knöpfen (je mit Nachfrage, alle sieben
  Tage): **Werksprogramm schreiben** (das Programm ab Werk, wie in FHEM hinterlegt) und **Feste
  Temperatur schreiben** (ein Punkt bis 24:00). Das Werksprogramm liefert die Übersicht als
  `factory_week_profile` mit; die Dienste-Doku zeigt dieselben Programme als YAML.

## [0.6.2] – 2026-11-09

### Entfernt

- „Wochenprogramm vergessen“ aus 0.6.1 (Dienst `eq3_max.forget_week_profile`, ✕ je Tag und „Alle
  vergessen“ im Reiter) wieder entfernt: Es leerte nur das Gedächtnis der Integration und sah
  nach Löschen aus, obwohl das Gerät sein Programm behielt. Ein Thermostat hat immer ein
  Programm; wer es „löschen“ will, schreibt ein neues.

## [0.6.1] – 2026-11-09

### Hinzugefügt

- Wochenprogramm vergessen: Dienst `eq3_max.forget_week_profile` und im Reiter „Wochenprogramm“
  ein ✕ je gespeichertem Tag sowie „Alle vergessen“ – verwirft nur das Gedächtnis der
  Integration, es wird nichts gesendet. Ein Thermostat hat immer ein Programm; „löschen“ am
  Gerät heißt: einen einzigen Punkt schreiben (z. B. 17 °C bis 24:00).

### Geändert

- Reiter „Wochenprogramm“: Bis-Uhrzeit ohne Tastatur-Einschränkung, der Doppelpunkt kommt nach
  zwei Ziffern von selbst (`06` → `06:`, `0600` → `06:00`), die Cursorposition übersteht einen
  Neuaufbau der Seite; „Alle vergessen“ fragt vorher nach.

## [0.6.0] – 2026-11-09

### Hinzugefügt

- **Wochenprogramme schreiben** (GitHub #2): Dienst `eq3_max.set_week_profile` schreibt ganze
  Tage (bis zu 13 Punkte „Temperatur bis Uhrzeit“, 5-Minuten-Schritte, letzter Punkt bis
  24:00) auf ein oder mehrere Thermostate und wartet auf die Quittungen (Telegramm 0x10
  `ConfigWeekProfile`, je Tag ein oder zwei Teile, wie FHEM). `eq3_max.copy_week_profile`
  überträgt das für ein Thermostat gespeicherte Programm auf andere. Die Geräte melden ihr
  Programm nicht; die Integration merkt sich die zuletzt quittierten Tage je Gerät
  (Diagnose, Seite „eQ-3 MAX!“ als `week_profile`).
- Seite „eQ-3 MAX!“: Reiter **Wochenprogramm** im Seitenfenster eines Thermostats mit den
  gespeicherten Tagen, einem Editor (Tage ankreuzen, Punkte mit Temperatur und Bis-Uhrzeit,
  „In den Editor“ übernimmt einen gespeicherten Tag) und „Auf andere Thermostate kopieren“;
  WebSocket-Befehle `eq3_max/set_week_profile` und `eq3_max/copy_week_profile`.
- Telegramm-Trace: der Logger `custom_components.eq3_max.trace` protokolliert auf Stufe
  `info` jede Zeile zum und vom Funkmodul (`-> Zs…`, `<- Z…`) und das Sendefenster schlafender
  Geräte – das Log, das bei „Gerät reagiert nicht“ gebraucht wird. Einschalten mit
  `logger: logs: custom_components.eq3_max: debug` (oder nur den Trace-Logger auf `info`).
  Bewusst `info`, weil Home Assistant OS keine `debug`-Zeilen in `home-assistant.log` schreibt.

### Geändert

- Verknüpfung mit Fensterkontakt oder Taster (GitHub #1): Der schnelle Sendeversuch (`Zf`)
  ging 80 ms nach dem Telegramm des Kontakts an uns raus – mitten in dessen Burst, denn der
  Kontakt meldet sich danach noch bei jedem Partner-Thermostat (40–110 ms Abstand, Mitschnitt
  vom 09.11.2026) und hört erst danach zu. Jetzt startet jedes Telegramm vom oder zum Kontakt
  die Wartezeit neu, der Versuch geht also nach dem letzten Telegramm des Bursts raus; auch ein
  Wiederholungsversuch des Kontakts bei einem unerreichbaren Partner ist eine Gelegenheit.
  Sendet der Kontakt, während unser schneller Versuch noch auf Quittung wartet, wird der
  Versuch sofort aufgegeben (er kann nicht gehört worden sein) und nach dem Burst neu
  gesendet. Kein Rückfall auf die Weckpräambel (`Zs`) mehr: Ein Kontakt hört nach eigenem
  Senden nur einen Moment zu, ein `Zs`-Telegramm kommt nach seiner 1-s-Präambel immer zu
  spät (zwölf Versuche am 09.11.2026 ohne Quittung) und blockiert dabei die nächsten
  Gelegenheiten. Am Haus bestätigt: Verknüpfung nach einem Fenster-Ereignis quittiert.
- Ein zweites Funkmodul erkennt dieselbe Aussendung jetzt auch am Ziel (Kontakt an zwei
  Partner mit gleichem Zähler und Inhalt sind zwei Telegramme).

### Dokumentation

- MAX! Cube mit a-culfw: in zwei weiteren Installationen mit geflashten Cubes bestätigt
  (November 2026); die Hinweise „am echten Cube noch nicht getestet“ sind raus.

## [0.5.1] – 2026-11-09

### Behoben

- Home Assistant 2026.11 meldete beim Start drei veraltete Climate-Angaben
  (`_attr_temperature_unit`, `current_temperature`, `target_temperature`; Abschaltung mit
  HA 2027.11). Die Thermostate liefern Ist- und Solltemperatur jetzt über die neuen
  `native_*`-Angaben; die alten Namen bleiben als Alias für HA 2026.8 bis 2026.10.

## [0.5.0] – 2026-10-21

### Behoben

- Integration nur über die Oberfläche einrichtbar, als `CONFIG_SCHEMA` erklärt (Hinweis von
  hassfest); ein `eq3_max:`-Block in der `configuration.yaml` wird jetzt mit einer Warnung
  übergangen.
- Ein einzelnes unerreichbares Gerät hielt die Taubheitserkennung für einen tauben Stick: Nach
  jedem gehörten Telegramm eines anderen Geräts durfte der Port erneut „schnell“ neu geöffnet
  werden, und nach jedem Neuverbinden ging der fehlgeschlagene Befehl wieder raus – eine
  Schleife aus Senden, keiner Quittung und Neu-Öffnen (gesehen am 19.10.2026 mit einem
  Thermostat bei −90 dBm). Hört das Modul nach dem Neu-Öffnen andere Geräte, gilt das Gerät
  jetzt als stumm: seine Befehle öffnen den Port nicht mehr neu und gehen erst mit seiner
  nächsten Meldung wieder raus; einmalige Warnung „antwortet nicht … Gerät prüfen“.
- Die Warnung „Port wird neu geoeffnet“ erscheint nur noch, wenn der Port wirklich neu geöffnet
  wird (vorher auch, wenn die Funkverbindung das Neu-Öffnen ablehnte).
- Nach einem Neustart ging ein ausstehender, schon einmal gescheiterter Befehl doppelt raus:
  einmal beim Start und noch einmal beim ersten Verbinden, weil er laut Speicher noch als
  gescheitert galt.

### Geändert

- Seite „eQ-3 MAX!“ neu gestaltet: Kopf mit Zustands-Pille und einer Kachel je Funkmodul,
  Kennzahlen-Leiste (Thermostate, heizen gerade, Fenster offen, Batterie schwach, auffällig),
  Bereichsüberschriften mit Anzahl, Karten mit farbigem Zustand (orange = Ventil bzw. Fenster
  offen, rot = Problem), großer Ist-Temperatur, Sollwert als Pille und Fußzeile mit Symbolen;
  Seitenfenster mit farbigem Gerätesymbol, Merkmalen als Chips und Reitern als Umschalter.
  Farben aus dem HA-Theme (hell/dunkel), Bewegung abschaltbar über „weniger Bewegung“.

- Neue Einträge starten mit eingeschalteter Sendezeit-Bremse (1 % = 36 s pro Stunde je Modul);
  bestehende Einträge ohne gespeicherte Option laufen unverändert weiter.

### Hinzugefügt

- Prüfungen für HACS: GitHub-Workflow mit HACS-Action und hassfest; Manifest-Schlüssel sortiert.
- MIT-Lizenz; README mit Markenhinweis, Hinweis zur 1-%-Grenze und Quellen der Anregungen.

### Dokumentation

- README und Projektseite ohne den früheren Namen `max_cul` (Umzugsanleitung bleibt im
  internen Wiki; der Umzug selbst funktioniert weiter).
- Funkbudget neutral beschrieben (Standard-culfw, Bremse an); kein Hinweis mehr auf culfw-Builds
  ohne Budgetprüfung als erprobte Firmware.

- Projektseite mit Material for MkDocs (Ordner `website/`, `mkdocs.yml`): Startseite mit
  Funktionsübersicht und Bildschirmfoto, Doku in „Loslegen“, „Umstieg“, „Handbuch“ (in
  Einzelseiten aufgeteilt), FAQ und Changelog; Suche, Hell/Dunkel, Schriften selbst
  ausgeliefert (privacy-Plugin). Veröffentlichung über GitHub Pages
  (`.github/workflows/pages.yml`), Versionen fest in `requirements_docs.txt`.
- `docs/handbuch.md` und `docs/migration.md` entfallen, die Website ist jetzt die Quelle.
  Das Gitea-Wiki bleibt als interne Fassung.
- Seite „eQ-3 MAX!“: Funkmodul-Angabe auf den Karten mit kleinerem Symbol auf der Textlinie.

## [0.4.0] – 2026-10-19

Mehrere Funkmodule mit einer Zentralen-Adresse; Geräte lassen sich ohne Neuanlernen einem
anderen Modul zuordnen. Am echten Funk mit zwei Modulen noch nicht erprobt.

### Hinzugefügt

- Mehrere Funkmodule in einem Eintrag, alle mit derselben Zentralen-Adresse (wie die
  Interfaces bei Homegear): Optionen → „Funkmodule“ fügt USB-Sticks oder Netzwerk-CULs mit
  Namen hinzu (geprüft mit `V`) oder entfernt sie (ihre Geräte gehen zurück aufs Hauptmodul).
- Jedes Gerät hat ein zugeordnetes Funkmodul (`radio` in den Eintragsdaten, leer = Hauptmodul).
  Alle Befehle an das Gerät gehen darüber; empfangen wird über alle Module. Umstellen sendet
  nichts an das Gerät, wartende Befehle wechseln mit. Neue Geräte bleiben auf dem Modul, das
  ihre Anmeldung zuerst gehört hat.
- Ein Telegramm, das ein zweites Modul binnen 1 s hört, wird nicht noch einmal ausgewertet;
  die Empfangsstärke steht je Modul im Gerät (`rssi_by_radio`). Die RSSI-Entität zeigt das
  zugeordnete Modul.
- Entität `select.<gerät>_funkmodul` (nur bei mehr als einem Modul) mit den Attributen
  `rssi_<modul>`; Seite „eQ-3 MAX!“: Module im Kopf des Eintrags, Modul auf jeder Karte,
  Reiter „Funkmodul“ mit Empfangsstärke je Modul und „Zuordnen“; WebSocket-Befehl
  `eq3_max/set_radio`.
- Jedes Zusatzmodul ist ein eigenes HA-Gerät; die MAX!-Geräte hängen unter ihrem Modul.
- Eigenes Funkbudget, eigene Reparaturmeldungen (`port_lost_<id>`, `stick_deaf_<id>`) und
  eigene Taubheitserkennung je Modul. `binary_sensor.eq3_max_verbunden` ist an, wenn alle
  Module verbunden sind; `sensor.eq3_max_sendezeit_1h` zeigt das meistbelastete,
  `sensor.eq3_max_warteschlange` die Summe, je mit Attribut `funkmodule`. Diagnose mit
  Modulen und ihrem Zustand.

### Geändert

- Anlernen braucht nur noch irgendein verbundenes Modul, ein Werksreset nur das Modul des
  Geräts.
- Alle Module teilen einen Telegrammzähler (eine Quittung passt nie zu Befehlen zweier
  Module). „Stick empfängt nichts“ verschwindet nur, wenn genau dieses Modul wieder empfängt.
- Entfernen eines Moduls: seine Geräte wechseln sofort aufs Hauptmodul (kein Zurückschreiben
  bis zum Neuladen), seine Reparaturmeldungen und RSSI-Werte gehen mit, seine ID wird nie
  wieder vergeben.

- Homegear-Host hat keine Vorgabe mehr (Einrichtungsdialog und `tools/homegear_export.py`,
  dort jetzt Pflichtangabe `--host`).

### Dokumentation

- README: Installation über HACS (benutzerdefiniertes Repository), Verweis auf die Migrationsanleitung.
- Migrationsanleitung Homegear → eq3_max ergänzt: Tabelle, was woraus wird (Entitäten,
  Konfiguration, Verknüpfungen, Taster-Ereignisse) und was auf Werksvorgabe bleibt
  (Fenster-auf-Dauer, Maximalventil, Ventil-Offset); Zentralen-Adresse aus dem Homegear-Log
  ermitteln; Live-Quelle „Homegear“ im Einrichtungsdialog; Abnahme über die Seite „eQ-3 MAX!“;
  zwei neue Stolperstellen.
- Migration neu gegliedert (Übersicht, Homegear, max_cul; im Wiki als eigene Seiten mit
  Seitenleiste).
- Handbuch Abschnitt 6a „Mehrere Funkmodule“, README-Abschnitt dazu.
- MAX! Cube mit a-culfw als zweites Funkmodul neben dem nanoCUL beschrieben (Wiki: Hardware,
  Einrichtung, Migration, FAQ): austauschbar ohne Neuanlernen, weil die Zentralen-Adresse
  zählt; Prüfen mit `nc` und `V`; Sendezeit-Bremse wegen `LOVF` einschalten.

## [0.3.0] – 2026-10-09

Seite „eQ-3 MAX!“ in der Seitenleiste: Übersicht aller Geräte nach Bereich, Funkmodul-Status mit
Sendezeit und Anlernen, Verknüpfungen und Gerätekonfiguration im Seitenfenster. Im echten HA
(2026.9.4) vom Betreiber gesichtet. Dazu: Gerätesuche ohne veraltetes `async_get_device`.

### Hinzugefügt
- Seite **„eQ-3 MAX!“** in der Seitenleiste (nur Administratoren): Kopfzeile je Funkmodul
  (Verbindung, Sendezeit gegen 36 s, Warteschlange, Anlernen mit Countdown), Gerätekarten nach
  HA-Bereich, Seitenfenster mit Verknüpfungen (Zustand, Lösen, Partner hinzufügen nur mit
  erlaubten Geräten, Hinweise für Fensterkontakt/Taster) und Gerätekonfiguration je Satz
  (Quelle, ausstehend, Raster der Integration, Hinweis auf mitgesendete Werksvorgaben, ein
  Telegramm je Satz). Vanilla Custom Element ohne Build und Fremdbibliotheken, hell/dunkel,
  schmale Bildschirme.
- WebSocket-Befehle `eq3_max/overview`, `subscribe` (entprellt 250 ms), `link`, `unlink`,
  `pair`, `set_config` (alle nur für Administratoren, Fehler mit deutschem Text).
- Hub-Methode `set_config_set`: mehrere Werte eines Satzes auf einmal, genau ein Telegramm;
  liefert die mitgesendeten Werksvorgaben.
- `configuration_url` am Funkmodul und an allen Geräten führt auf die Seite.

### Geändert
- Manifest: `dependencies` `http` und `websocket_api`, `after_dependencies` zusätzlich
  `frontend` und `panel_custom`.
- Bereiche und Raster der Konfigurationswerte stehen in einer gemeinsamen Tabelle
  (`config_defs.py`) für Entitäten und Seite.

## [0.2.0] – 2026-10-09

Am selben Tag nach 0.1.0: Preset „away“ und Werksreset (Block 1), Gerätekonfiguration (Block 2),
Verknüpfungen (Block 3), CUL über Netzwerk (Block 4), dazu Korrekturen aus dem Betrieb. Alles im
Haus eingespielt; Netzwerk-CUL nur simuliert getestet (kein Gerät angeschlossen).

### Gemessen
- Verknüpfungen am 09.10.2026 an der Thermostatseite abgenommen: Wandthermostat ↔ ein Heizkörperthermostat
  gelöst und neu angelegt. Der Wandthermostat quittierte das Lösen, **der Heizkörperthermostat
  lehnte das Entfernen des Wandthermostats ab (NAK)**; das erneute Hinzufügen quittierten beide.
  Fensterkontakte wurden bewusst nicht getestet.

### Hinzugefügt
- CUL über Netzwerk: Neben dem USB-Stick lässt sich ein CUL per TCP anbinden
  (a-culfw auf einem CUN oder geflashten MAX! Cube, Standardport 2323). Der
  erste Einrichtungsschritt fragt „USB-Stick“ oder „Netzwerk (CUN, geflashter
  Cube)“; Netzwerk prüft Host und Port mit `V` (Antwort binnen 5 s, sonst
  „Dort antwortet keine culfw“). Verbindungsaufbau mit 10 s Timeout,
  TCP-Keepalive und TCP_USER_TIMEOUT 120 s (wo verfügbar); Abbrüche werden wie
  beim Stick nach 30 s neu verbunden. Der Host muss ein bloßer Hostname bzw.
  eine IP-Adresse sein („Nur Hostname oder IP-Adresse angeben …“), ein von
  Hand eingegebener serieller Port ein Pfad unter `/dev/`.
- Optionen: Menü „Einstellungen“ / „Verbindung ändern“. Die Verbindung lässt
  sich ohne Neuanlegen zwischen USB und Netzwerk wechseln (geprüft wie bei der
  Einrichtung); eine geänderte Verbindung lädt die Integration neu,
  Urlaubswerte weiterhin nicht. Die gerade genutzte Verbindung wird nicht
  geprüft (die Integration belegt sie); unverändert gespeichert endet der
  Dialog ohne Prüfung und ohne Neustart.
- Diagnose enthält `connection` mit Art (`usb`/`network`) und Ziel (Pfad bzw.
  `host:port`).
- Preset „Abwesend“ (`away`) schaltet den MAX!-Modus temporär mit Endzeit:
  Urlaubstemperatur und -dauer kommen aus den neuen Optionen (Standard 18,0 °C,
  24 h), das Ende wird auf die nächste volle oder halbe Stunde aufgerundet
  (angebrochene Minuten zählen mit). Das vom Gerät gemeldete Ende steht im
  Attribut `bis` (Ortszeit mit Zeitzonenversatz). Ändern der Urlaubswerte
  startet die Integration nicht neu. Ein ausstehender Befehl, dessen Ende
  schon vorbei ist, wird verworfen statt wiederholt.
- Dienst `eq3_max.set_away`: Thermostate bis zu einem Zeitpunkt auf eine
  Temperatur setzen (ohne Temperatur gilt die Urlaubstemperatur).
- Dienst `eq3_max.factory_reset`: Werksreset eines Geräts per Funk; nur bei
  Quittung wird es aus der Integration entfernt. Ohne verbundenes Funkmodul
  wird abgelehnt; der Reset geht höchstens 30 s lang raus. Fehlermeldungen:
  „Werksreset nicht gesendet“ oder „Gerät hat den Werksreset nicht quittiert –
  es wurde eventuell trotzdem zurückgesetzt“ (dann über „Gerät löschen“
  entfernen und neu anlernen).
- Geräte lassen sich auf der Geräteseite löschen („Gerät löschen“); das
  vergisst sie nur, ohne Funk. Das Funkmodul ist ausgenommen.
- Gerätekonfiguration als Entitäten der Kategorie „Konfiguration“: Komfort-,
  Eco-, Maximal-, Minimal- und Fenster-auf-Temperatur, Temperatur-Offset und
  Fenster-auf-Dauer für Heizkörper- und Wandthermostate (Telegramm 0x11),
  zusätzlich Boost-Dauer und -Ventilstellung, Entkalkungstag und -stunde,
  maximale Ventilstellung und Ventil-Offset nur für Heizkörperthermostate
  (0x12). `number`/`select`, entity_id `<plattform>.<basis>_<schlüssel>`
  (z. B. `number.<basis>_komfort`, `select.<basis>_entkalkung_tag`);
  die Migration legt sie auch für bestehende Geräte an.
  Geräte nehmen nur ganze Sätze: Eine Änderung schickt den ganzen Satz mit
  den übrigen Werten. Die Geräte melden ihre Konfiguration nicht zurück;
  angezeigt wird der zuletzt quittierte Wert, ein gesendeter, noch nicht
  quittierter steht im Attribut `ausstehend` und geht wie Stellbefehle erneut
  raus (nächster Status nach Fehlschlag, Wiederverbinden, Start; der neueste
  gewinnt). Attribut `quelle`: `homegear` (übernommen), `werksvorgabe`
  (angenommen) oder `gesetzt` (aus HA gesendet und quittiert; gilt für alle
  Werte des quittierten Satzes). Ein unquittierter Satz zeigt sich auch am
  Funkfehler-Sensor; der Fehlschlag gilt je Satz, eine Änderung am anderen
  Satz löscht ihn nicht. Werden angenommene Werksvorgaben mitgesendet, warnt
  das Log („Sende angenommene Werksvorgaben mit: …“). Boost-Dauer wird als
  „5 min“ usw. angeboten; ungültige Werte werden mit deutscher Meldung
  abgelehnt („Wert muss zwischen 4,5 und 30,5 in Schritten von 0,5 liegen“).
- Homegear-Übernahme liest die Konfiguration aus dem Export
  (`COMFORT_TEMPERATURE`, `ECO_TEMPERATURE`, `MAX_TEMPERATURE`,
  `TEMPERATURE_OFFSET`, `WINDOW_OPEN_TEMPERATURE`, `BOOST_POSITION`,
  `BOOST_TIME_PERIOD`, `DECALCIFICATION_WEEKDAY`, `DECALCIFICATION_TIME`);
  fehlende Werte (Minimaltemperatur, Fenster-auf-Dauer, Ventil maximal,
  Ventil-Offset) gelten als Werksvorgabe. Neu angelernte Geräte und
  bestehende Einträge ohne Konfiguration bekommen die Werksvorgaben (21,0 /
  17,0 / 30,5 / 4,5 °C, Offset 0,0 K, Fenster 12,0 °C für 15 min, Boost 5 min
  bei 80 %, Entkalkung Samstag 12 Uhr, Ventil 100 % / 0 %).
- Verknüpfungen anlegen und lösen: Dienste `eq3_max.link` und
  `eq3_max.unlink` (Felder `device_id`, `partner_device_id`, Geräteauswahl)
  mit den Telegrammen 0x20 AddLinkPartner und 0x21 RemoveLinkPartner
  (Partneradresse + Gerätetyp, nach FHEM `associate`/`deassociate`). Jedes der
  beiden Geräte bekommt den anderen als Partner und quittiert einzeln; das
  Paar gilt erst als vollständig, wenn beide quittiert haben. Erlaubt sind
  Fensterkontakt und Eco-Taster mit Heizkörper- oder Wandthermostat,
  Wandthermostat mit Heizkörperthermostat und Heizkörperthermostate
  untereinander; andere Paare, Selbstverknüpfung, schon bestehende bzw. nicht
  bestehende Verknüpfungen und schon beauftragte Änderungen werden mit
  deutscher Meldung abgelehnt. Die Dienste kehren nach dem Einreihen sofort
  zurück.
- Schlafende Geräte (Fensterkontakte, Eco-Taster) bekommen ihren Auftrag erst
  nach ihrem nächsten Telegramm an die Zentrale (nicht an ihre Thermostate),
  80 ms nach dem letzten einer Folge, ohne Weckpräambel (`Zf`, Sendezeit ohne
  die 1 s): ein Versuch, spätestens 0,3 s nach dem Auslösen, 0,5 s
  Quittungswartezeit. Verpasst oder unquittiert wartet der Auftrag wieder auf
  das nächste Telegramm; nach zwei unquittierten `Zf`-Versuchen geht der
  nächste mit Präambel (`Zs`). Bis dahin zeigt die Verknüpfung „wartet auf
  Fensterkontakt – bitte Fenster einmal öffnen und schließen“ (Taster: „wartet
  auf Eco-Taster – bitte Taster einmal drücken (oder Anlerntaste)“). Wartende
  Aufträge überstehen Neustarts. Unquittierte Aufträge an Thermostate gehen wie
  Konfigurationssätze erneut raus (nächster Status, Wiederverbinden, Start);
  eine Ablehnung (NAK) ist endgültig („fehlgeschlagen (abgelehnt)“), erst ein
  neuer Dienstaufruf sendet wieder.
- Diagnosesensor `sensor.<basis>_verknuepfungen` für alle Geräte: Zahl der
  vollständigen Verknüpfungen, Attribute `partner` (Namen) und `ausstehend`
  („<Partner>: ausstehend / wartet … / fehlgeschlagen / fehlgeschlagen
  (abgelehnt) / einseitig“). Die
  Migration legt ihn auch für bestehende Geräte an.
- Quittierte Verknüpfungen (`links`, Partner-Seriennummern) stehen im
  Konfigurationseintrag und im Speicher, offene Aufträge nur im Speicher.
- Homegear-Übernahme liest die Verknüpfungen per `getLinks` (bei Fehler
  keine).
- Ein quittierter Werksreset entfernt das Gerät auch aus den Verknüpfungen der
  übrigen Geräte und verwirft offene Verknüpfungsaufträge mit ihm; Partner, die
  es quittiert kannten, bekommen RemoveLinkPartner (als ausstehendes Lösen
  angezeigt, Schläfer beim nächsten Telegramm).

### Geändert
- Bestehende Einträge ohne `connection` gelten als USB und laufen unverändert
  über den seriellen Port. Neue Einträge speichern `connection` (`usb` bzw.
  `network` mit `host`/`port`).
- Die Reparaturmeldung heißt „CUL nicht erreichbar“ und nennt das Ziel (Pfad
  bzw. `host:port`); „Stick empfängt nichts“ rät beim Netzwerk-CUL zum
  Neustart des Geräts.
- Der Handshake überspringt Zeilen vor der Antwort auf `V` (über TCP empfängt
  culfw zwischen den Sitzungen weiter), statt dafür einen Versuch zu
  verbrauchen.
- Die Fenster-auf-Temperatur ist jetzt der Konfigurationswert
  `fenster_temperatur` (ein Wert für Anzeige, Senden und die Erkennung der
  Komforttemperatur); das alte Feld `window_open_temperature` im Eintrag wird
  beim Start übernommen. „Heizen“ ohne gemerkte Komforttemperatur nimmt die
  konfigurierte Komforttemperatur, erst danach 21,0 °C.
- Tauber Funkstick wird sofort neu geöffnet: Bleibt ein Stellbefehl oder
  Werksreset nach allen Wiederholungen unquittiert und hat der Stick seit dem
  ersten Senden dieses Befehls gar nichts mehr empfangen, wird der Port gleich
  neu geöffnet (Warnung „CUL empfaengt nach dem Senden nichts mehr – Port wird
  neu geoeffnet“) statt erst nach 600 s Funkstille – höchstens einmal je
  Funkstille; erst ein empfangenes Telegramm erlaubt das nächste. Danach
  übernimmt der Wächter. Ausstehende Befehle gehen nach dem Wiederverbinden
  erneut raus. Das schnelle Neuöffnen löst keine Reparaturmeldung „Stick taub“
  aus (ein unerreichbares Gerät soll keine erzeugen). Ablehnung (NAK),
  abgelaufene und nicht gesendete Befehle, Zeitantworten und Anlern-Antworten
  lösen es nicht aus.
- Neuöffnen durch den Wächter meldet den Stick sofort als getrennt.

### Behoben
- „Heizen“ (auch Einschalten und Preset „keins“) aus „Abwesend“ oder „Boost“
  stellt wieder die letzte Komforttemperatur her statt die Urlaubs- bzw.
  Boost-Temperatur manuell festzuschreiben. Die Komforttemperatur ist der
  letzte manuelle Sollwert über 4,5 °C, aus HA gesendet oder vom Gerät
  gemeldet (zuletzt gilt); sie übersteht Neustarts (Gerätespeicher), sonst
  gilt 21,0 °C. Die Fenster-auf-Temperatur (Standard 12,0 °C, aus Homegear
  `WINDOW_OPEN_TEMPERATURE` übernommen) zählt nicht als Komforttemperatur.
- Geräte- und Entitätsnamen nach Übernahme: Die Homegear-Übernahme holt den
  Namen aus den Homegear-Metadaten (`NAME`) statt die Seriennummer zu nehmen.
  Steht trotzdem nur die Seriennummer (oder nichts) im Eintrag, übernimmt die
  Migration den Namen der Vorgänger-Entität (`homematic`/`max_cul`, ohne
  Zusatz wie „ STATE“ oder „ LOWBAT“) und speichert ihn im Eintrag. Beim
  Start werden die Gerätenamen im Geräteregister an die Namen im Eintrag
  angeglichen, außer der Nutzer hat das Gerät selbst umbenannt.

## [0.1.0] – 2026-10-09

Erste produktive Version. Seit 09.10.2026 ~14:10 ersetzt die Integration
Homegear und die legacy `homematic`-Integration im Haus (24 Geräte).

### Hinzugefügt
- Protokollschicht ohne HA-Abhängigkeit: Telegramme (Layout nach FHEM
  `14_CUL_MAX`/`10_MAX`), serieller Transport mit Wächter (tauber Stick,
  verlorener Port), Funkplaner (ein Telegramm unterwegs, Quittung über
  Absender+Zähler, Wiederholung, Sendezeit), Gerätemodell, Hub.
- HA-Integration: Einrichtungsdialog mit Übernahme aus Homegear (live oder
  JSON), Übernahme der Entity-IDs von `homematic`, Plattformen climate, sensor,
  binary_sensor, event, button, Diagnose, Reparaturmeldungen.
- Logo (Icon und Logo, hell und dunkel) unter `custom_components/eq3_max/brand/`,
  erzeugt mit `tools/make_brand.py`; HA ab 2026.9 lädt es direkt aus der
  Integration.
- Werkzeuge `tools/homegear_export.py`, `tools/mitschnitt_umwandeln.py`,
  `tools/make_brand.py`.

### Geändert
- Umbenennung max_cul → eq3_max (noch am selben Tag, nach der Umschaltung):
  Domain `eq3_max`, Name „eQ-3 MAX!“, Hub-Gerät „eQ-3 MAX! Funkmodul“ mit festen
  entity_ids `*.eq3_max_*`, Speicher `eq3_max.devices.<entry_id>`, Exportdatei
  `eq3_max_export.json`. Entitäten von `max_cul` werden wie die von `homematic`
  mit gleicher entity_id übernommen; solange `max_cul` geladen ist, bricht die
  Einrichtung mit der Reparaturmeldung `max_cul_active` ab.
- Stellbefehle gehen ohne Gruppe (Gruppe 00, Flags 00) an alle Geräte; Homegear
  hatte für drei Thermostate Gruppe 01 benutzt.

### Behoben
- Veralteter Parameter `via_device` (Bruch in HA 2027.8) ersetzt: Geräte werden
  nach dem Plattform-Setup per `via_device_id` mit dem Funkmodul verknüpft.

### Gemessen
- Mitschnitt des Funkverkehrs (1,5 h, 94 Telegramme), siehe `docs/mitschnitt.md`:
  0x60/0x70 sind Broadcasts ohne Quittung; 0x30/0x40/0x50 an die Zentrale
  quittiert die culfw per `Za`.
- Umschaltung und Abnahme, siehe `docs/umschaltung.md`: Quittung nach 2–10 s
  (inkl. 1 s Weckpräambel), Gruppe-0-Befehle funktionieren, zwei verlorene
  Quittungen bei gleichzeitiger Bedienung.
