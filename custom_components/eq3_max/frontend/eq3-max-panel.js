// Seite „eQ-3 MAX!“ – Übersicht, Verknüpfungen und Gerätekonfiguration.
// Vanilla Custom Element ohne Build-Schritt und ohne Fremdbibliotheken.
// Daten kommen ausschließlich über die WebSocket-Befehle eq3_max/*.

// --- Sprache ---------------------------------------------------------------
// Deutsch ist der Schlüssel (wie bei gettext), Englisch steht in EN, Niederländisch in NL
// (fehlt dort ein Text, gilt EN). LANG folgt der Sprache des Home-Assistant-Benutzers
// (siehe `set hass`): "de", "nl" oder sonst "en".

let LANG = "de";

const EN = {
  // Betriebsarten, Zustände, Quellen
  "Automatik": "Auto",
  "Manuell": "Manual",
  "Temporär": "Temporary",
  "Boost": "Boost",
  "Abwesend": "Away",
  "Aus": "Off",
  "Homegear": "Homegear",
  "Werksvorgabe": "Factory default",
  "gemeldet": "reported",
  "unbekannt": "unknown",
  "gesetzt": "set",
  "ausstehend": "pending",
  "wartet auf Gerät": "waiting for device",
  "fehlgeschlagen": "failed",
  "fehlgeschlagen (abgelehnt)": "failed (rejected)",
  "abgelehnt": "rejected",
  "einseitig": "one-sided",
  "wartet auf Fensterkontakt – bitte Anlerntaste kurz drücken (oder Fenster öffnen und schließen)":
    "waiting for window contact – please press its pairing button briefly (or open and close the window)",
  "wartet auf Eco-Taster – bitte Taster einmal drücken (oder Anlerntaste)":
    "waiting for eco button – please press the button once (or the pairing button)",
  "Fensterkontakte hören nur kurz zu. Am sichersten kommt eine Änderung an, wenn die Anlerntaste des Kontakts kurz gedrückt wird (LED blinkt, er bleibt angelernt). Fenster öffnen und schließen reicht nur, wenn der Kontakt schon mit einem Thermostat verknüpft ist.":
    "Window contacts only listen briefly. A change gets through most reliably when the contact's pairing button is pressed briefly (LED blinks, it stays paired). Opening and closing the window only works once the contact is linked to a thermostat.",
  "Eco-Taster hören nur kurz nach dem eigenen Senden zu: Änderungen gehen erst raus, wenn der Taster einmal gedrückt wird (oder die Anlerntaste).":
    "Eco buttons only listen briefly after they send themselves: changes go out once the button has been pressed (or the pairing button).",
  // Gerätetypen
  "Cube": "Cube",
  "Heizkörperthermostat": "Radiator thermostat",
  "Heizkörperthermostat+": "Radiator thermostat+",
  "Wandthermostat": "Wall thermostat",
  "Fensterkontakt": "Window contact",
  "Eco-Taster": "Eco button",
  "Zwischenstecker (noch nicht unterstützt)": "Plug adapter (not supported yet)",
  "Unbekannt": "Unknown",
  // Konfiguration
  "Temperaturen": "Temperatures",
  "Ventil": "Valve",
  "Komforttemperatur": "Comfort temperature",
  "Eco-Temperatur": "Eco temperature",
  "Maximaltemperatur": "Maximum temperature",
  "Minimaltemperatur": "Minimum temperature",
  "Temperatur-Offset": "Temperature offset",
  "Fenster-auf-Temperatur": "Window open temperature",
  "Fenster-auf-Dauer": "Window open duration",
  "Boost-Dauer": "Boost duration",
  "Boost-Ventilstellung": "Boost valve position",
  "Entkalkung Tag": "Decalcification day",
  "Anzeige": "Display",
  "Soll-Temperatur": "Set temperature",
  "Ist-Temperatur": "Current temperature",
  "Entkalkung Stunde": "Decalcification hour",
  "Ventil maximal": "Valve maximum",
  "Ventil-Offset": "Valve offset",
  // Wochentage
  "Montag": "Monday",
  "Dienstag": "Tuesday",
  "Mittwoch": "Wednesday",
  "Donnerstag": "Thursday",
  "Freitag": "Friday",
  "Samstag": "Saturday",
  "Sonntag": "Sunday",
  // Zeit
  "nie gemeldet": "never reported",
  "gerade eben": "just now",
  "vor {n} s": "{n} s ago",
  "vor {n} min": "{n} min ago",
  "vor {n} h": "{n} h ago",
  "vor 1 Tag": "1 day ago",
  "vor {n} Tagen": "{n} days ago",
  // Übersicht
  "kein Empfang bekannt": "no reception known",
  "Hauptmodul": "Main module",
  "Funkmodul": "Radio module",
  "Ohne Bereich": "No area",
  "Anordnen": "Arrange", "Fertig": "Done",
  "Reihenfolge der Bereiche und Geräte ändern": "Change the order of areas and devices",
  "Bereich einklappen": "Collapse area", "Bereich aufklappen": "Expand area",
  "nach oben": "move up", "nach unten": "move down", "nach vorn": "move forward", "nach hinten": "move back",
  "Reihenfolge zurücksetzen": "Reset order",
  "Reihenfolge konnte nicht gespeichert werden: {error}": "The order could not be saved: {error}",
  "Anlernen läuft … {n} s": "Pairing … {n} s",
  "Menü": "Menu",
  "Fehler: {error}": "Error: {error}",
  "Lade …": "Loading …",
  "Keine eQ-3-MAX!-Integration eingerichtet.": "No eQ-3 MAX! integration set up.",
  "{title}: Integration nicht geladen (Zustand „{state}“).": "{title}: integration not loaded (state \"{state}\").",
  "Noch keine Geräte angelernt.": "No devices paired yet.",
  "Sendezeit der letzten Stunde (Grenze {limit} s)": "Airtime of the last hour (limit {limit} s)",
  "Sendezeit": "Airtime",
  "1 Gerät": "1 device",
  "{n} Geräte": "{n} devices",
  "verbunden": "connected",
  "nicht alle verbunden": "not all connected",
  "getrennt": "disconnected",
  "Neue Geräte 60 s lang annehmen": "Accept new devices for 60 s",
  "Funkmodul nicht verbunden": "Radio module not connected",
  "{serial} ({address}) möchte sich anlernen, ist aber noch an einer anderen Zentrale ({central}) angelernt. Gerät auf Werkseinstellungen zurücksetzen (Batterien raus, alle Tasten gedrückt halten, Batterien rein bis „rES“) und erneut anlernen.": "{serial} ({address}) wants to pair but is still paired to another central ({central}). Reset the device to factory settings (batteries out, hold all buttons, batteries in until \"rES\") and pair it again.",
  "Anlernen 60 s geöffnet – jetzt am Gerät die Anlerntaste drücken.": "Pairing open for 60 s – now press the pairing button on the device.",
  "Anlernen (60 s)": "Pair (60 s)",
  "Funkmodul fürs Anlernen": "Radio module for pairing",
  "alle Funkmodule": "all radio modules",
  "Warteschlange {queue}": "Queue {queue}",
  "Warteschlange anzeigen": "Show queue",
  "Warteschlange ausblenden": "Hide queue",
  "Die Warteschlange ist leer.": "The queue is empty.",
  "wird gesendet": "being sent",
  "wartet": "waiting",
  "{n}. Versuch": "attempt {n}",
  "Sollwert / Betriebsart": "Setpoint / mode",
  "Wochenprogramm": "Week program",
  "Wochenprogramm {day}": "Week program {day}",
  "Aufwecken": "Wake-up",
  "Gruppen-ID": "Group id",
  "Verknüpfung": "Link",
  "Verknüpfung mit {name}": "Link with {name}",
  "Temperatur-Einstellungen": "Temperature settings",
  "Anzeige": "Display",
  "Ventil-Einstellungen": "Valve settings",
  "Uhrzeit": "Time",
  "Antwort an das Gerät": "Reply to the device",
  "Werksreset": "Factory reset",
  "Befehl": "Command",
  "Die Sendezeit ist aufgebraucht (1-%-Regel); Befehle gehen hinaus, sobald wieder Zeit frei ist.":
    "The airtime is used up (1 % rule); commands go out as soon as time is available again.",
  "wartet auf Sendezeit": "waiting for airtime",
  "Funkmodul wartet auf Sendezeit": "radio module waiting for airtime",
  "Das Funkmodul selbst nimmt gerade nichts an: Seine Firmware hält die 1-%-Regel (36 s je Stunde) ein. Die Einstellung „Sendezeit begrenzen“ ändert daran nichts; Befehle gehen hinaus, sobald das Modul wieder sendet.":
    "The radio module itself is not accepting anything right now: its firmware keeps the 1% rule (36 s per hour). The setting \"Limit airtime\" does not change that; commands go out as soon as the module sends again.",
  " Das Funkmodul selbst nimmt gerade nichts an (1-%-Regel in seiner Firmware); je Telegramm kann das zwei Minuten dauern, eine ganze Woche eine Viertelstunde und mehr.":
    " The radio module itself is not accepting anything right now (1% rule in its firmware); that can take two minutes per telegram, a quarter of an hour and more for a whole week.",

  "Netzwerk": "Network",
  "USB": "USB",
  "Thermostate": "Thermostats",
  "heizt gerade": "heating now",
  "heizen gerade": "heating now",
  "Fenster offen": "Windows open",
  "Batterie schwach": "Battery low",
  "auffällig": "need attention",
  "nicht quittiert": "not acknowledged",
  "Funkfehler": "Radio error",
  "Sollwert": "Target",
  "Ventilöffnung": "Valve opening",
  "unbekannt": "unknown",
  "offen": "open",
  "geschlossen": "closed",
  "Taster für Automatik und Eco": "Button for auto and eco",
  "Batterie": "Battery",
  "schwach": "low",
  "Empfangsstärke": "Signal strength",
  "zuletzt gemeldet": "last reported",
  "Verknüpfungen": "Links",
  // Seitenfenster
  "Konfiguration": "Configuration",
  "Wochenprogramm": "Week program",
  "Zurück": "Back",
  "Zurück zur Übersicht": "Back to overview",
  "Funkmodul {name}": "Radio module {name}",
  "Seriennummer {serial} · Adresse {address}": "Serial number {serial} · address {address}",
  " · Firmware {firmware}": " · firmware {firmware}",
  "Schließen": "Close",
  // Wochenprogramm
  "Punkt {n}: Temperatur muss zwischen 4,5 und 30,5 °C in 0,5-Schritten liegen":
    "Point {n}: temperature must be between 4.5 and 30.5 °C in steps of 0.5",
  "Punkt {n}: Bis-Uhrzeit fehlt (hh:mm)": "Point {n}: until time missing (hh:mm)",
  "Punkt {n}: Bis-Uhrzeit in 5-Minuten-Schritten": "Point {n}: until time in 5-minute steps",
  "Punkt {n}: Bis-Uhrzeiten müssen aufsteigend sein": "Point {n}: until times must be ascending",
  "Punkt {n}: nur der letzte Punkt gilt bis 24:00": "Point {n}: only the last point lasts until 24:00",
  "Wird geschrieben – noch offen: {days}.": "Writing – still to do: {days}.",
  " Das Funkmodul wartet gerade auf Sendezeit (1-%-Regel); je Telegramm kann das zwei Minuten dauern, eine ganze Woche eine Viertelstunde und mehr.":
    " The radio module is waiting for airtime (1 % rule); this can take two minutes per telegram, a whole week a quarter of an hour and more.",
  " Die Seite muss dafür nicht offen bleiben.": " The page does not need to stay open for this.",
  "Letztes Schreiben abgebrochen: ": "Last write aborted: ",
  " Nicht geschrieben: {days}.": " Not written: {days}.",
  "{temperature} °C bis {until}": "{temperature} °C until {until}",
  "wird geschrieben …": "writing …",
  "nicht geschrieben": "not written",
  "In den Editor": "To the editor",
  "keinen": "none",
  "alle": "all",
  "Temperatur Punkt {n}": "Temperature point {n}",
  "bis 24:00": "until 24:00",
  "Bis-Uhrzeit Punkt {n}": "Until time point {n}",
  "bis": "until",
  "Punkt entfernen": "Remove point",
  "Punkt {n} entfernen": "Remove point {n}",
  "Punkt hinzufügen": "Add point",
  "Schreiben": "Write",
  "Wochenprogramm von {name} geschrieben: {days}.": "Week program of {name} written: {days}.",
  "Wochenprogramm von {name} kopiert auf {targets}.": "Week program of {name} copied to {targets}.",
  "wird kopiert …": "copying …",
  "Kopieren": "Copy",
  "Feste Temperatur": "Fixed temperature",
  "Abbrechen": "Cancel",
  "Auftrag abbrechen": "Cancel request",
  "Verwirft den offenen Auftrag, ohne etwas an die Geräte zu senden.": "Drops the open request without sending anything to the devices.",
  "Auftrag für {name} abgebrochen.": "Request for {name} cancelled.",
  "Funkmodul umbenennen": "Rename radio module",
  "Name des Funkmoduls": "Name of the radio module",
  "Speichern": "Save",
  "Funkmodul heißt jetzt „{name}“ – die Integration lädt neu.": "The radio module is now called \"{name}\" – the integration reloads.",
  "Löschen": "Clear",
  "Ein Thermostat hat immer ein Programm. Löschen heißt deshalb: ein neues schreiben, auf alle sieben Tage.":
    "A thermostat always has a program. Clearing therefore means: writing a new one, to all seven days.",
  "Werksprogramm": "Factory program",
  "Mo–Fr 17 °C bis 06:00, 21 °C bis 09:00, 17 °C bis 17:00, 21 °C bis 23:00, 17 °C bis 24:00 · Sa/So 17 °C bis 06:00, 21 °C bis 22:00, 17 °C bis 24:00":
    "Mon–Fri 17 °C until 06:00, 21 °C until 09:00, 17 °C until 17:00, 21 °C until 23:00, 17 °C until 24:00 · Sat/Sun 17 °C until 06:00, 21 °C until 22:00, 17 °C until 24:00",
  "Werksprogramm schreiben": "Write factory program",
  "Werksprogramm auf {name} schreiben? Alle sieben Tage werden überschrieben (sieben Telegramme).":
    "Write the factory program to {name}? All seven days are overwritten (seven telegrams).",
  "Werksprogramm auf {name} geschrieben.": "Factory program written to {name}.",
  "ein Punkt bis 24:00, jeden Tag dieselbe Temperatur": "one point until 24:00, the same temperature every day",
  "Temperatur 4,5 bis 30,5 °C in 0,5-Schritten": "Temperature 4.5 to 30.5 °C in steps of 0.5",
  "Feste Temperatur schreiben": "Write fixed temperature",
  "{temperature} °C den ganzen Tag auf {name} schreiben? Alle sieben Tage werden überschrieben (sieben Telegramme).":
    "Write {temperature} °C all day to {name}? All seven days are overwritten (seven telegrams).",
  "{temperature} °C auf {name} geschrieben.": "{temperature} °C written to {name}.",
  "Das Gerät folgt dem Wochenprogramm im Modus Automatik. Es meldet sein Programm nicht; gezeigt werden die Tage, die es zuletzt quittiert hat.":
    "The device follows the week program in auto mode. It does not report its program; shown are the days it acknowledged last.",
  "Gespeichert": "Stored",
  "Jeder Punkt gilt bis zu seiner Uhrzeit (5-Minuten-Schritte), der letzte bis 24:00. Bis zu 13 Punkte je Tag.":
    "Each point lasts until its time (5-minute steps), the last one until 24:00. Up to 13 points per day.",
  "Je Tag ein bis zwei Telegramme. Geschrieben wird im Hintergrund, auch wenn die Seite geschlossen wird.":
    "One or two telegrams per day. Writing happens in the background, even if the page is closed.",
  "Uhr des Geräts": "Device clock",
  "Uhr stellen": "Set clock",
  "Das Gerät schaltet sein Wochenprogramm nach seiner eigenen Uhr. Gestellt wird sie auf die Zeit von Home Assistant; das Gerät quittiert.":
    "The device switches its week program by its own clock. It is set to the time of Home Assistant; the device acknowledges.",
  "Uhr von {name} gestellt.": "Clock of {name} set.",
  "wird gestellt …": "setting …",
  "Uhr jetzt stellen": "Set clock now",
  "Auf andere Thermostate kopieren": "Copy to other thermostats",
  "ganzer Bereich": "whole area",
  "Mit einem Thermostat verknüpfte Thermostate des Raums bekommen das Programm automatisch mit; je Raum reicht dann ein Gerät.":
    "Thermostats of the room linked to a thermostat get the program along with it; one device per room is then enough.",
  "Erst ein Programm schreiben, dann lässt es sich kopieren.": "Write a program first, then it can be copied.",
  // Funkmodul
  "Alle Funkmodule nutzen dieselbe Zentralen-Adresse. Das zugeordnete Modul sendet die Befehle an das Gerät, empfangen wird über alle. Umstellen sendet nichts an das Gerät und braucht kein Neuanlernen.":
    "All radio modules use the same central address. The assigned module sends the commands to the device, receiving works through all of them. Switching sends nothing to the device and needs no re-pairing.",
  "nicht gehört": "not heard",
  "bester Empfang": "best reception",
  "zugeordnet": "assigned",
  "Funkmodul ist gerade nicht verbunden": "Radio module is not connected right now",
  "{name} sendet jetzt über {radio}.": "{name} now sends through {radio}.",
  "Zuordnen": "Assign",
  "Empfangswerte stammen aus den letzten Telegrammen des Geräts. Ein Modul, das das Gerät nie gehört hat, erreicht es vermutlich auch beim Senden nicht.":
    "Reception values come from the device's last telegrams. A module that never heard the device probably won't reach it when sending either.",
  // Verknüpfungen
  "Verknüpfung mit {name} beauftragt.": "Link with {name} requested.",
  "Lösen von {name} beauftragt.": "Unlink from {name} requested.",
  "verknüpft": "linked",
  "Lösen": "Unlink",
  "Erneut senden": "Send again",
  "Verknüpfen": "Link",
  "{what}: {text}": "{what}: {text}",
  "Partner auswählen": "Choose partner",
  "Partner auswählen …": "Choose partner …",
  "kein weiteres Gerät möglich": "no further device possible",
  "Keine Verknüpfungen.": "No links.",
  "Bereich": "Area", "Bereich des Geräts in Home Assistant": "The device's area in Home Assistant",
  "Bereich gesetzt: {name}": "Area set: {name}",
  "Mit allen Geräten im Bereich verknüpfen ({n})": "Link with all devices in the area ({n})",
  "Verknüpft dieses Gerät mit allen passenden Geräten, die in Home Assistant im selben Bereich stehen.":
    "Links this device with all suitable devices in the same Home Assistant area.",
  "Diese Verknüpfungen werden beauftragt:": "These links will be requested:",
  "{n} Verknüpfungen beauftragt.": "{n} links requested.",
  "Temperatur für die Komfort-Taste am Gerät und das Preset „Komfort“. Gilt für den ganzen Raum.":
    "Temperature of the comfort button on the device and of the preset \"Comfort\". Applies to the whole room.",
  "Absenktemperatur für die Eco-Taste, den Eco-Taster und das Preset „Eco“. Gilt für den ganzen Raum.":
    "Setback temperature of the eco button, the eco push button and the preset \"Eco\". Applies to the whole room.",
  "Höchster Sollwert, der sich am Gerät einstellen lässt.":
    "Highest target that can be set on the device.",
  "Niedrigster Sollwert, der sich am Gerät einstellen lässt.":
    "Lowest target that can be set on the device.",
  "Korrigiert die gemessene Temperatur, z. B. −1 K, wenn das Thermostat direkt am Heizkörper zu warm misst.":
    "Corrects the measured temperature, e.g. −1 K if the thermostat measures too warm right at the radiator.",
  "Sollwert, solange ein Fenster offen ist – über einen Fensterkontakt oder die eigene Erkennung des Thermostats.":
    "Target while a window is open – from a window contact or the thermostat's own detection.",
  "So lange gilt die Fenster-auf-Temperatur, wenn das Thermostat selbst einen Temperatursturz erkennt. 0 = eigene Erkennung aus (ein Fensterkontakt wirkt weiter).":
    "How long the window-open temperature applies when the thermostat itself detects a temperature drop. 0 = own detection off (a window contact still works).",
  "Wie lange Boost das Ventil weit öffnet. Der Wandthermostat zählt seine Anzeige danach herunter.":
    "How long boost opens the valve wide. The wall thermostat counts its display down by it.",
  "Ventilöffnung während Boost.":
    "Valve opening during boost.",
  "Wochentag der Ventilfahrt gegen Festsitzen (Entkalkung).":
    "Weekday of the valve run against sticking (decalcification).",
  "Uhrzeit der wöchentlichen Ventilfahrt.":
    "Hour of the weekly valve run.",
  "Größte Ventilöffnung – begrenzt die Heizleistung dieses Heizkörpers.":
    "Largest valve opening – limits the heat output of this radiator.",
  "Verschiebt die Ventilstellung, z. B. bei Ventilen, die erst spät öffnen.":
    "Shifts the valve position, e.g. for valves that open late.",
  "Was das Display des Wandthermostats zeigt. Am Gerät ist das Menü gesperrt, solange es an einer Zentrale hängt.":
    "What the wall thermostat's display shows. Its menu is locked while it is paired with a central.",
  "Der Heizkörper meldet seine Ist-Temperatur nur, wenn sich bei ihm etwas ändert. eq3_max stößt ihn in diesem Abstand an (Sollwert +0,5 °C bis zur Meldung, etwa 1 min, dann zurück). Kostet zwei Telegramme und etwas Batterie; ausgelassen, wenn er von selbst gemeldet hat.":
    "The radiator reports its current temperature only when something changes on it. eq3_max nudges it at this interval (target +0.5 °C until it reports, about 1 min, then back). Costs two telegrams and some battery; skipped when it reported by itself.",
  "Ist-Temperatur abfragen": "Poll current temperature",
  "aus": "off", "alle 15 min": "every 15 min", "alle 30 min": "every 30 min", "stündlich": "every hour",
  "alle 2 Stunden": "every 2 hours", "alle 4 Stunden": "every 4 hours",
  "Abfrage: {value}": "Polling: {value}",
  "Erklärung": "Explanation",
  "Gruppen-ID": "Group id",
  "keine": "none",
  "Setzen": "Set",
  "Entfernen": "Remove",
  "Für den Raum vergeben": "Assign for the room",
  "Für diesen Raum ist noch kein vollständiges Wochenprogramm bekannt. Er läuft deshalb manuell; Automatik ist möglich, sobald hier ein Wochenprogramm geschrieben wurde.":
    "No complete week program is known for this room yet. It therefore runs manually; Auto becomes possible as soon as a week program has been written here.",
  "Wochenprogramm festlegen": "Set week program",
  "Die Thermostate dieses Raums haben keine gemeinsame Gruppe; die Temperatur geht an jedes einzeln (je Thermostat etwa 13 s Sendezeit je Stunde), und zeitweise regeln sie auf den eigenen Fühler. Eine gemeinsame Gruppe behebt das.":
    "The thermostats of this room have no common group; the temperature goes to each of them separately (about 13 s of airtime per hour per thermostat), and at times they regulate on their own sensor. A common group fixes this.",
  "Das Thermostat dieses Raums hat keine Gruppen-ID; die Temperatur wird einzeln an es gesendet. Mit einer Gruppen-ID geht sie an die Gruppe, und später verknüpfte Thermostate kommen dazu.":
    "The thermostat of this room has no group id; the temperature is sent to it directly. With a group id it goes to the group, and thermostats linked later join it.",
  "Die Thermostate dieses Raums sind an verschiedenen Funkmodulen; die Temperatur geht an jedes einzeln (je Thermostat etwa 13 s Sendezeit je Stunde), und zeitweise regeln sie auf den eigenen Fühler. Eine Gruppe hilft hier nicht – dafür müssten alle am selben Funkmodul sein.":
    "The thermostats of this room are on different radio modules; the temperature goes to each of them separately (about 13 s of airtime per hour per thermostat), and at times they regulate on their own sensor. A group does not help here – for that they would all have to be on the same radio module.",
  "Gruppen-ID {group} gesendet – wartet auf Quittung.": "Group id {group} sent – waiting for acknowledgement.",
  "Gruppen-ID entfernt – wartet auf Quittung.": "Group id removed – waiting for acknowledgement.",
  "Raum bekommt Gruppen-ID {group} ({n} Geräte) – wartet auf Quittung.": "Room gets group id {group} ({n} devices) – waiting for acknowledgement.",
  "Geräte einer Gruppe übernehmen Stellbefehle gemeinsam. „Für den Raum vergeben“ gibt diesem Thermostat und den mit ihm verknüpften Thermostaten eine gemeinsame freie ID (1–255) und entfernt sie bei allen anderen.":
    "Devices of one group take set commands together. \"Assign for the room\" gives this thermostat and the thermostats linked with it one common free id (1–255) and removes it from all others.",
  "Partner hinzufügen": "Add partner",
  "Zur Auswahl stehen nur Geräte, die sich mit diesem verknüpfen lassen und noch nicht verknüpft oder beauftragt sind.":
    "Only devices that can be linked with this one and are not linked or requested yet are offered.",
  // Konfiguration
  "Das Gerät übernimmt nur ganze Sätze: Werte ändern und den Satz mit einem Klick senden. Gezeigt wird der zuletzt quittierte Wert; „ausstehend“ heißt gesendet, aber noch nicht quittiert.":
    "The device only accepts whole sets: change values and send the set with one click. Shown is the last acknowledged value; \"pending\" means sent but not yet acknowledged.",
  "ausstehend: {value}": "pending: {value}",
  "quittiert: {value}": "acknowledged: {value}",
  "{min} … {max}, Schritt {step}": "{min} … {max}, step {step}",
  "Satz ausstehend": "Set pending",
  "nicht quittiert – wird beim nächsten Melden erneut gesendet": "not acknowledged – sent again on the next report",
  "Verwerfen": "Discard",
  "Satz senden": "Send set",
  "Wert muss zwischen {min} und {max} in Schritten von {step} liegen": "Value must be between {min} and {max} in steps of {step}",
  "{n} geändert": "{n} changed",
  "Satz „{title}“ an {name} senden:": "Send set \"{title}\" to {name}:",
  "Mit dem Satz gehen diese angenommenen Werksvorgaben mit (am Gerät nie gelesen):":
    "These assumed factory defaults go along with the set (never read from the device):",
  "Alle übrigen Werte des Satzes sind bekannt.": "All other values of the set are known.",
  "Senden": "Send",
  "Satz „{title}“ gesendet – wartet auf Quittung.": "Set \"{title}\" sent – waiting for acknowledgement.",
  " Werksvorgaben mitgesendet: {labels}.": " Factory defaults sent along: {labels}.",
  // Virtuelle Geräte
  "Virtuelles Gerät anlegen": "Create virtual device",
  "Ein virtuelles Gerät tritt gegenüber den Thermostaten wie ein MAX!-Gerät auf und bekommt seine Werte von einer Entität aus Home Assistant.":
    "A virtual device appears to the thermostats like a MAX! device and takes its values from a Home Assistant entity.",
  "Art": "Kind",
  "Name": "Name",
  "Quelle": "Source",
  "Entität suchen …": "Search entity …",
  "Keine passende Entität gefunden.": "No suitable entity found.",
  "Bitte eine Entität aus der Liste wählen.": "Please pick an entity from the list.",
  "Quelle: ein binärer Sensor; an heißt offen.": "Source: a binary sensor; on means open.",
  "Quelle: ein Temperatursensor; sein Wert geht als Ist-Temperatur an die verknüpften Thermostate.":
    "Source: a temperature sensor; its value goes to the linked thermostats as the measured temperature.",
  "Kostet etwa 13 s der 36 s Sendezeit je Stunde; ein Funkmodul reicht für zwei virtuelle Wandthermostate. Läuft Home Assistant nicht, antwortet niemand für das virtuelle Wandthermostat.":
    "Costs about 13 s of the 36 s airtime per hour; one radio module is enough for two virtual wall thermostats. While Home Assistant is not running, nobody answers for the virtual wall thermostat.",
  "Anlegen": "Create",
  "„{name}“ angelegt – die Integration lädt neu.": "\"{name}\" created – the integration reloads.",
  "virtuell": "virtual",
  "Quelle nicht verfügbar": "Source unavailable",
  "wird entfernt": "being removed",
  "Virtuelles Gerät": "Virtual device",
  "Ändern": "Change",
  "Quelle von {name}: {source}": "Source of {name}: {source}",
  "Quelle von {name}": "Source of {name}",
  "Die Quelle meldet gerade keinen verwertbaren Wert; das Gerät sendet so lange nichts.":
    "The source currently reports no usable value; until it does, the device sends nothing.",
  "Entfernen löst zuerst alle Verknüpfungen; das Gerät verschwindet, sobald die verknüpften Geräte das quittiert haben.":
    "Removing first unlinks all partners; the device disappears once the linked devices have acknowledged that.",
  "„{name}“ entfernen? Die verknüpften Geräte bekommen zuerst den Auftrag, die Verknüpfung zu lösen.":
    "Remove \"{name}\"? The linked devices are first told to drop the link.",
  "„{name}“ entfernt.": "\"{name}\" removed.",
  "Wird entfernt, sobald alle verknüpften Geräte das Lösen quittiert haben.":
    "Will be removed once all linked devices have acknowledged the unlinking.",
  "Trotzdem entfernen": "Remove anyway",
  "Ein Thermostat, das die Verknüpfung noch kennt, sendet danach ins Leere und kann bis zu einer Stunde verstummen.":
    "A thermostat that still knows the link then sends into the void and can go silent for up to an hour.",
  "{contact} ist mit {thermostat} verknüpft, aber nicht mit diesem Wandthermostat. Damit es bei offenem Fenster die Fenster-auf-Temperatur sendet, den Kontakt auch hier verknüpfen.":
    "{contact} is linked with {thermostat} but not with this wall thermostat. So that it sends the window open temperature while the window is open, link the contact here too.",
  "Das Wochenprogramm von {name} weicht von dem des Wandthermostats ab.":
    "The week program of {name} differs from the wall thermostat's.",
  "Programm des Wandthermostats übernehmen": "Take over the wall thermostat's program",
  "Wochenprogramm des Wandthermostats auf {name} kopiert.": "Wall thermostat's week program copied to {name}.",
  "Empfang": "Reception",
  "Empfang anzeigen": "Show reception",
  "Empfang ausblenden": "Hide reception",
  "{n} schwach": "{n} weak",
  "schwach": "weak",
  "gut": "good",
  "besser über {radio}": "better via {radio}",
  "Noch keine Empfangswerte.": "No reception values yet.",
  "Schwach heißt: unter −85 dBm am besten Modul. Abhilfe: das Funkmodul höher und mittiger aufstellen, weg von Metall, oder ein zweites Funkmodul in die Nähe der schwachen Geräte.": "Weak means: below −85 dBm at the best module. Remedy: place the radio module higher and more central, away from metal, or put a second radio module near the weak devices.",
  "„besser über …“: Ein anderes Modul hört das Gerät mindestens 6 dB besser als das zugeordnete. Im Gerät unter „Funkmodul“ umstellen; das sendet nichts und braucht kein Neuanlernen.": "“better via …”: another module hears the device at least 6 dB better than the assigned one. Switch it in the device under “Radio module”; this sends nothing and needs no new pairing.",
  "Ersetzt es ein altes Gerät? Dann beim alten Gerät „Gerät ersetzen“ wählen.": "Does it replace an old device? Then choose “Replace device” at the old one.",
  "Neues Gerät auswählen": "Choose the new device",
  "Neues Gerät auswählen …": "Choose the new device …",
  "kein passendes neues Gerät": "no suitable new device",
  "{old} durch {new} ersetzt – die Integration lädt neu.": "{old} replaced by {new} – the integration reloads.",
  "{old} hat den Werksreset nicht bestätigt; ist es noch angelernt, von Hand zurücksetzen.": "{old} did not acknowledge the factory reset; if it is still paired, reset it by hand.",
  "Gerät ersetzen": "Replace device",
  "Ersetzen …": "Replace …",
  "Ersetzen": "Replace",
  "Für ein defektes oder ausgetauschtes Gerät: Das neue übernimmt alles, Entitäten und Verlauf bleiben.": "For a broken or swapped device: the new one takes over everything, entities and history stay.",
  "Zuerst das neue Gerät desselben Typs anlernen, dann hier ersetzen.": "First pair the new device of the same type, then replace it here.",
  "{old} wird durch {new} ersetzt. {new} übernimmt Name, Bereich, Verknüpfungen, Einstellungen und Wochenprogramm; {old} wird gelöscht.": "{old} is replaced by {new}. {new} takes over name, area, links, settings and week program; {old} is deleted.",
  "{label} · neu": "{label} · new",
  "Achtung: {new} wurde nicht in den letzten sieben Tagen angelernt. Seine eigenen Entitäten und sein Verlauf werden gelöscht.": "Note: {new} was not paired within the last seven days. Its own entities and history will be deleted.",
  "Vom ersetzten Gerät übernommen, noch nicht geschrieben: {days}.": "Taken over from the replaced device, not written yet: {days}.",
  " Die Integration versucht es bei der nächsten Meldung des Geräts erneut.": " The integration tries again with the device's next report.",
  "Erreicht die Solltemperatur oft nicht – mehr Durchfluss.": "Often does not reach its target – more flow.",
  "Heizt deutlich langsamer auf als die anderen Räume – mehr Durchfluss.": "Heats up clearly slower than the other rooms – more flow.",
  "Ventil steht dauerhaft weiter offen als in den anderen Räumen – mehr Durchfluss.": "The valve stays open wider than in the other rooms – more flow.",
  "Heizt deutlich schneller auf als die anderen Räume – weniger Durchfluss.": "Heats up clearly faster than the other rooms – less flow.",
  "Entlastet einen Raum, der schon ganz offen steht – weniger Durchfluss.": "Relieves a room that is already fully open – less flow.",
  "Ventil steht dauerhaft weit weniger offen als in den anderen Räumen – weniger Durchfluss.": "The valve stays open far less than in the other rooms – less flow.",
  "Steht schon bei 100 % und bekommt trotzdem zu wenig: Vorlauftemperatur oder Pumpe prüfen.": "Already at 100 % and still short of heat: check the flow temperature or the pump.",
  "Ventil kaum offen: der Heizkörper ist für den Raum reichlich.": "Valve hardly open: the radiator is generous for the room.",
  "Lernt noch – {events} Ereignisse, {days} Tage.": "Still learning – {events} heat-ups, {days} days.",
  "Ventil-Einstellungen noch nicht gelesen – sie werden gerade abgefragt.": "Valve settings not read yet – they are being requested.",
  "Vom Abgleich ausgenommen.": "Excluded from balancing.",
  "Eingefroren: die letzten Schritte gingen hin und her.": "Frozen: the last steps went back and forth.",
  "Von Hand geändert – die Automatik wartet 28 Tage.": "Changed by hand – the automatic mode waits 28 days.",
  "Letzter Schritt vor weniger als einer Woche.": "Last step less than a week ago.",
  "Passt – kein Schritt nötig.": "Fine – no step needed.",
  "Hydraulischer Abgleich": "Hydraulic balancing",
  "Geräte": "Devices",
  "Abgleich": "Balancing",
  "Hausmittel": "House median",
  "Aufheizrate je Heizvorgang": "Heat-up rate per heating cycle",
  "Noch keine Räume mit Thermostat.": "No rooms with a thermostat yet.",
  "Automatisch – ein Raum pro Nacht": "Automatic – one room per night",
  "Nur Vorschläge": "Suggestions only",
  "nur Ventil": "valve only",
  "Aufheizen": "Heat-up",
  "Dauerventil": "Steady valve",
  "Ventil max.": "Valve max.",
  "Übernehmen": "Apply",
  "Ausnehmen": "Exclude",
  "Einbeziehen": "Include",
  "Einfrieren aufheben": "Unfreeze",
  "Verlauf": "History",
  "„Ventil maximal“ in {room} von {old} auf {new} % setzen?": "Set “valve maximum” in {room} from {old} to {new} %?",
  "„Ventil maximal“ in {room} auf {new} % gesetzt.": "“Valve maximum” in {room} set to {new} %.",
  "von Hand": "by hand",
  "automatisch": "automatic",
  "{k} K/h · {min} min": "{k} K/h · {min} min",
  "Mit einem Wandthermostat zählt, wie schnell der Raum warm wird; ohne nur, wie weit das Ventil im Mittel offen steht. Ein Schritt ist 10 %, höchstens einer pro Raum und Woche.": "With a wall thermostat it counts how fast the room warms up; without, only how far the valve is open on average. One step is 10 %, at most one per room and week.",
};

// Niederländisch (nl): gleiche deutsche Schlüssel; was fehlt, kommt aus EN.
const NL = {
  "{label} · neu": "{label} · nieuw",
  "Achtung: {new} wurde nicht in den letzten sieben Tagen angelernt. Seine eigenen Entitäten und sein Verlauf werden gelöscht.": "Let op: {new} is niet in de afgelopen zeven dagen ingeleerd. Zijn eigen entiteiten en geschiedenis worden verwijderd.",
  "Vom ersetzten Gerät übernommen, noch nicht geschrieben: {days}.": "Overgenomen van het vervangen apparaat, nog niet geschreven: {days}.",
  " Die Integration versucht es bei der nächsten Meldung des Geräts erneut.": " De integratie probeert het opnieuw bij de volgende melding van het apparaat.",
  "Ersetzt es ein altes Gerät? Dann beim alten Gerät „Gerät ersetzen“ wählen.": "Vervangt het een oud apparaat? Kies dan bij het oude apparaat „Apparaat vervangen”.",
  "Neues Gerät auswählen": "Nieuw apparaat kiezen",
  "Neues Gerät auswählen …": "Nieuw apparaat kiezen …",
  "kein passendes neues Gerät": "geen passend nieuw apparaat",
  "{old} durch {new} ersetzt – die Integration lädt neu.": "{old} vervangen door {new} – de integratie laadt opnieuw.",
  "{old} hat den Werksreset nicht bestätigt; ist es noch angelernt, von Hand zurücksetzen.": "{old} heeft de fabrieksreset niet bevestigd; is het nog ingeleerd, zet het dan met de hand terug.",
  "Gerät ersetzen": "Apparaat vervangen",
  "Ersetzen …": "Vervangen …",
  "Ersetzen": "Vervangen",
  "Für ein defektes oder ausgetauschtes Gerät: Das neue übernimmt alles, Entitäten und Verlauf bleiben.": "Voor een defect of uitgewisseld apparaat: het nieuwe neemt alles over, entiteiten en geschiedenis blijven.",
  "Zuerst das neue Gerät desselben Typs anlernen, dann hier ersetzen.": "Leer eerst het nieuwe apparaat van hetzelfde type in en vervang het dan hier.",
  "{old} wird durch {new} ersetzt. {new} übernimmt Name, Bereich, Verknüpfungen, Einstellungen und Wochenprogramm; {old} wird gelöscht.": "{old} wordt vervangen door {new}. {new} neemt naam, ruimte, koppelingen, instellingen en weekprogramma over; {old} wordt verwijderd.",
  "Automatik": "Auto",
  "Manuell": "Handmatig",
  "Temporär": "Tijdelijk",
  "Boost": "Boost",
  "Abwesend": "Afwezig",
  "Aus": "Uit",
  "Homegear": "Homegear",
  "Werksvorgabe": "Fabrieksinstelling",
  "gemeldet": "gemeld",
  "unbekannt": "onbekend",
  "gesetzt": "ingesteld",
  "ausstehend": "in behandeling",
  "wartet auf Gerät": "wacht op apparaat",
  "fehlgeschlagen": "mislukt",
  "fehlgeschlagen (abgelehnt)": "mislukt (geweigerd)",
  "abgelehnt": "geweigerd",
  "einseitig": "eenzijdig",
  "wartet auf Fensterkontakt – bitte Anlerntaste kurz drücken (oder Fenster öffnen und schließen)": "wacht op raamcontact – druk kort op de inleerknop (of open en sluit het raam)",
  "wartet auf Eco-Taster – bitte Taster einmal drücken (oder Anlerntaste)": "wacht op eco-schakelaar – druk één keer op de schakelaar (of op de inleerknop)",
  "Fensterkontakte hören nur kurz zu. Am sichersten kommt eine Änderung an, wenn die Anlerntaste des Kontakts kurz gedrückt wird (LED blinkt, er bleibt angelernt). Fenster öffnen und schließen reicht nur, wenn der Kontakt schon mit einem Thermostat verknüpft ist.": "Raamcontacten luisteren maar kort. Een wijziging komt het betrouwbaarst aan als de inleerknop van het contact kort wordt ingedrukt (led knippert, het blijft ingeleerd). Het raam openen en sluiten werkt alleen als het contact al met een thermostaat gekoppeld is.",
  "Eco-Taster hören nur kurz nach dem eigenen Senden zu: Änderungen gehen erst raus, wenn der Taster einmal gedrückt wird (oder die Anlerntaste).": "Eco-schakelaars luisteren alleen kort nadat ze zelf iets hebben verzonden: wijzigingen gaan pas de deur uit als de schakelaar één keer wordt ingedrukt (of de inleerknop).",
  "Cube": "Cube",
  "Heizkörperthermostat": "Radiatorthermostaat",
  "Heizkörperthermostat+": "Radiatorthermostaat+",
  "Wandthermostat": "Wandthermostaat",
  "Fensterkontakt": "Raamcontact",
  "Eco-Taster": "Eco-schakelaar",
  "Zwischenstecker (noch nicht unterstützt)": "Tussenstekker (nog niet ondersteund)",
  "Unbekannt": "Onbekend",
  "Temperaturen": "Temperaturen",
  "Ventil": "Klep",
  "Komforttemperatur": "Comforttemperatuur",
  "Eco-Temperatur": "Eco-temperatuur",
  "Maximaltemperatur": "Maximumtemperatuur",
  "Minimaltemperatur": "Minimumtemperatuur",
  "Temperatur-Offset": "Temperatuurcorrectie",
  "Fenster-auf-Temperatur": "Raam-open-temperatuur",
  "Fenster-auf-Dauer": "Raam-open-duur",
  "Boost-Dauer": "Boostduur",
  "Boost-Ventilstellung": "Boost-klepstand",
  "Entkalkung Tag": "Ontkalking dag",
  "Anzeige": "Display",
  "Soll-Temperatur": "Doeltemperatuur",
  "Ist-Temperatur": "Huidige temperatuur",
  "Entkalkung Stunde": "Ontkalking uur",
  "Ventil maximal": "Klep maximaal",
  "Ventil-Offset": "Klepcorrectie",
  "Montag": "Maandag",
  "Dienstag": "Dinsdag",
  "Mittwoch": "Woensdag",
  "Donnerstag": "Donderdag",
  "Freitag": "Vrijdag",
  "Samstag": "Zaterdag",
  "Sonntag": "Zondag",
  "nie gemeldet": "nooit gemeld",
  "gerade eben": "zojuist",
  "vor {n} s": "{n} s geleden",
  "vor {n} min": "{n} min geleden",
  "vor {n} h": "{n} u geleden",
  "vor 1 Tag": "1 dag geleden",
  "vor {n} Tagen": "{n} dagen geleden",
  "kein Empfang bekannt": "geen ontvangst bekend",
  "Hauptmodul": "Hoofdmodule",
  "Funkmodul": "Radiomodule",
  "Ohne Bereich": "Zonder ruimte",
  "Anordnen": "Ordenen",
  "Fertig": "Klaar",
  "Reihenfolge der Bereiche und Geräte ändern": "Volgorde van ruimtes en apparaten wijzigen",
  "Bereich einklappen": "Ruimte inklappen",
  "Bereich aufklappen": "Ruimte uitklappen",
  "nach oben": "omhoog",
  "nach unten": "omlaag",
  "nach vorn": "naar voren",
  "nach hinten": "naar achteren",
  "Reihenfolge zurücksetzen": "Volgorde herstellen",
  "Reihenfolge konnte nicht gespeichert werden: {error}": "De volgorde kon niet worden opgeslagen: {error}",
  "Anlernen läuft … {n} s": "Inleren loopt … {n} s",
  "Menü": "Menu",
  "Fehler: {error}": "Fout: {error}",
  "Lade …": "Laden …",
  "Keine eQ-3-MAX!-Integration eingerichtet.": "Geen eQ-3 MAX!-integratie ingesteld.",
  "{title}: Integration nicht geladen (Zustand „{state}“).": "{title}: integratie niet geladen (status ‘{state}’).",
  "Noch keine Geräte angelernt.": "Nog geen apparaten ingeleerd.",
  "Sendezeit der letzten Stunde (Grenze {limit} s)": "Zendtijd van het afgelopen uur (grens {limit} s)",
  "Sendezeit": "Zendtijd",
  "1 Gerät": "1 apparaat",
  "{n} Geräte": "{n} apparaten",
  "verbunden": "verbonden",
  "nicht alle verbunden": "niet alle verbonden",
  "getrennt": "verbroken",
  "Neue Geräte 60 s lang annehmen": "Nieuwe apparaten 60 s lang accepteren",
  "Funkmodul nicht verbunden": "Radiomodule niet verbonden",
  "{serial} ({address}) möchte sich anlernen, ist aber noch an einer anderen Zentrale ({central}) angelernt. Gerät auf Werkseinstellungen zurücksetzen (Batterien raus, alle Tasten gedrückt halten, Batterien rein bis „rES“) und erneut anlernen.": "{serial} ({address}) wil worden ingeleerd, maar is nog aan een andere centrale ({central}) ingeleerd. Zet het apparaat terug naar de fabrieksinstellingen (batterijen eruit, alle knoppen ingedrukt houden, batterijen erin tot ‘rES’) en leer het opnieuw in.",
  "Anlernen 60 s geöffnet – jetzt am Gerät die Anlerntaste drücken.": "Inleren 60 s geopend – druk nu op de inleerknop van het apparaat.",
  "Anlernen (60 s)": "Inleren (60 s)",
  "Funkmodul fürs Anlernen": "Radiomodule voor het inleren",
  "alle Funkmodule": "alle radiomodules",
  "Warteschlange {queue}": "Wachtrij {queue}",
  "Warteschlange anzeigen": "Wachtrij tonen",
  "Warteschlange ausblenden": "Wachtrij verbergen",
  "Die Warteschlange ist leer.": "De wachtrij is leeg.",
  "wird gesendet": "wordt verzonden",
  "wartet": "wacht",
  "{n}. Versuch": "poging {n}",
  "Sollwert / Betriebsart": "Doeltemperatuur / modus",
  "Wochenprogramm": "Weekprogramma",
  "Wochenprogramm {day}": "Weekprogramma {day}",
  "Aufwecken": "Wekken",
  "Gruppen-ID": "Groeps-ID",
  "Verknüpfung": "Koppeling",
  "Verknüpfung mit {name}": "Koppeling met {name}",
  "Temperatur-Einstellungen": "Temperatuurinstellingen",
  "Ventil-Einstellungen": "Klepinstellingen",
  "Uhrzeit": "Tijd",
  "Antwort an das Gerät": "Antwoord aan het apparaat",
  "Werksreset": "Fabrieksreset",
  "Befehl": "Opdracht",
  "Die Sendezeit ist aufgebraucht (1-%-Regel); Befehle gehen hinaus, sobald wieder Zeit frei ist.": "De zendtijd is op (1%-regel); opdrachten gaan de deur uit zodra er weer tijd vrij is.",
  "wartet auf Sendezeit": "wacht op zendtijd",
  "Funkmodul wartet auf Sendezeit": "radiomodule wacht op zendtijd",
  "Das Funkmodul selbst nimmt gerade nichts an: Seine Firmware hält die 1-%-Regel (36 s je Stunde) ein. Die Einstellung „Sendezeit begrenzen“ ändert daran nichts; Befehle gehen hinaus, sobald das Modul wieder sendet.": "De radiomodule zelf neemt op dit moment niets aan: zijn firmware houdt zich aan de 1%-regel (36 s per uur). De instelling ‘Zendtijd begrenzen’ verandert daar niets aan; opdrachten gaan de deur uit zodra de module weer zendt.",
  " Das Funkmodul selbst nimmt gerade nichts an (1-%-Regel in seiner Firmware); je Telegramm kann das zwei Minuten dauern, eine ganze Woche eine Viertelstunde und mehr.": " De radiomodule zelf neemt op dit moment niets aan (1%-regel in zijn firmware); per telegram kan dat twee minuten duren, voor een hele week een kwartier en meer.",
  "Netzwerk": "Netwerk",
  "USB": "USB",
  "Thermostate": "Thermostaten",
  "heizt gerade": "verwarmt nu",
  "heizen gerade": "verwarmen nu",
  "Fenster offen": "Ramen open",
  "Batterie schwach": "Batterij zwak",
  "auffällig": "vragen aandacht",
  "nicht quittiert": "niet bevestigd",
  "Funkfehler": "Radiofout",
  "Sollwert": "Doeltemperatuur",
  "Ventilöffnung": "Klepopening",
  "offen": "open",
  "geschlossen": "dicht",
  "Taster für Automatik und Eco": "Schakelaar voor auto en eco",
  "Batterie": "Batterij",
  "schwach": "zwak",
  "Empfangsstärke": "Signaalsterkte",
  "zuletzt gemeldet": "laatst gemeld",
  "Verknüpfungen": "Koppelingen",
  "Konfiguration": "Configuratie",
  "Zurück": "Terug",
  "Zurück zur Übersicht": "Terug naar het overzicht",
  "Funkmodul {name}": "Radiomodule {name}",
  "Seriennummer {serial} · Adresse {address}": "Serienummer {serial} · adres {address}",
  " · Firmware {firmware}": " · firmware {firmware}",
  "Schließen": "Sluiten",
  "Punkt {n}: Temperatur muss zwischen 4,5 und 30,5 °C in 0,5-Schritten liegen": "Punt {n}: temperatuur moet tussen 4,5 en 30,5 °C liggen, in stappen van 0,5",
  "Punkt {n}: Bis-Uhrzeit fehlt (hh:mm)": "Punt {n}: eindtijd ontbreekt (hh:mm)",
  "Punkt {n}: Bis-Uhrzeit in 5-Minuten-Schritten": "Punt {n}: eindtijd in stappen van 5 minuten",
  "Punkt {n}: Bis-Uhrzeiten müssen aufsteigend sein": "Punt {n}: eindtijden moeten oplopen",
  "Punkt {n}: nur der letzte Punkt gilt bis 24:00": "Punt {n}: alleen het laatste punt geldt tot 24:00",
  "Wird geschrieben – noch offen: {days}.": "Wordt geschreven – nog open: {days}.",
  " Das Funkmodul wartet gerade auf Sendezeit (1-%-Regel); je Telegramm kann das zwei Minuten dauern, eine ganze Woche eine Viertelstunde und mehr.": " De radiomodule wacht op dit moment op zendtijd (1%-regel); per telegram kan dat twee minuten duren, voor een hele week een kwartier en meer.",
  " Die Seite muss dafür nicht offen bleiben.": " De pagina hoeft daarvoor niet open te blijven.",
  "Letztes Schreiben abgebrochen: ": "Laatste schrijfactie afgebroken: ",
  " Nicht geschrieben: {days}.": " Niet geschreven: {days}.",
  "{temperature} °C bis {until}": "{temperature} °C tot {until}",
  "wird geschrieben …": "wordt geschreven …",
  "nicht geschrieben": "niet geschreven",
  "In den Editor": "Naar de editor",
  "keinen": "geen",
  "alle": "alle",
  "Temperatur Punkt {n}": "Temperatuur punt {n}",
  "bis 24:00": "tot 24:00",
  "Bis-Uhrzeit Punkt {n}": "Eindtijd punt {n}",
  "bis": "tot",
  "Punkt entfernen": "Punt verwijderen",
  "Punkt {n} entfernen": "Punt {n} verwijderen",
  "Punkt hinzufügen": "Punt toevoegen",
  "Schreiben": "Schrijven",
  "Wochenprogramm von {name} geschrieben: {days}.": "Weekprogramma van {name} geschreven: {days}.",
  "Wochenprogramm von {name} kopiert auf {targets}.": "Weekprogramma van {name} gekopieerd naar {targets}.",
  "wird kopiert …": "wordt gekopieerd …",
  "Kopieren": "Kopiëren",
  "Feste Temperatur": "Vaste temperatuur",
  "Abbrechen": "Annuleren",
  "Auftrag abbrechen": "Opdracht annuleren",
  "Verwirft den offenen Auftrag, ohne etwas an die Geräte zu senden.": "Verwerpt de openstaande opdracht zonder iets naar de apparaten te sturen.",
  "Auftrag für {name} abgebrochen.": "Opdracht voor {name} geannuleerd.",
  "Funkmodul umbenennen": "Radiomodule hernoemen",
  "Name des Funkmoduls": "Naam van de radiomodule",
  "Speichern": "Opslaan",
  "Funkmodul heißt jetzt „{name}“ – die Integration lädt neu.": "De radiomodule heet nu ‘{name}’ – de integratie wordt opnieuw geladen.",
  "Löschen": "Wissen",
  "Ein Thermostat hat immer ein Programm. Löschen heißt deshalb: ein neues schreiben, auf alle sieben Tage.": "Een thermostaat heeft altijd een programma. Wissen betekent daarom: een nieuw programma schrijven, voor alle zeven dagen.",
  "Werksprogramm": "Fabrieksprogramma",
  "Mo–Fr 17 °C bis 06:00, 21 °C bis 09:00, 17 °C bis 17:00, 21 °C bis 23:00, 17 °C bis 24:00 · Sa/So 17 °C bis 06:00, 21 °C bis 22:00, 17 °C bis 24:00": "Ma–Vr 17 °C tot 06:00, 21 °C tot 09:00, 17 °C tot 17:00, 21 °C tot 23:00, 17 °C tot 24:00 · Za/Zo 17 °C tot 06:00, 21 °C tot 22:00, 17 °C tot 24:00",
  "Werksprogramm schreiben": "Fabrieksprogramma schrijven",
  "Werksprogramm auf {name} schreiben? Alle sieben Tage werden überschrieben (sieben Telegramme).": "Fabrieksprogramma naar {name} schrijven? Alle zeven dagen worden overschreven (zeven telegrammen).",
  "Werksprogramm auf {name} geschrieben.": "Fabrieksprogramma naar {name} geschreven.",
  "ein Punkt bis 24:00, jeden Tag dieselbe Temperatur": "één punt tot 24:00, elke dag dezelfde temperatuur",
  "Temperatur 4,5 bis 30,5 °C in 0,5-Schritten": "Temperatuur 4,5 tot 30,5 °C in stappen van 0,5",
  "Feste Temperatur schreiben": "Vaste temperatuur schrijven",
  "{temperature} °C den ganzen Tag auf {name} schreiben? Alle sieben Tage werden überschrieben (sieben Telegramme).": "De hele dag {temperature} °C naar {name} schrijven? Alle zeven dagen worden overschreven (zeven telegrammen).",
  "{temperature} °C auf {name} geschrieben.": "{temperature} °C naar {name} geschreven.",
  "Das Gerät folgt dem Wochenprogramm im Modus Automatik. Es meldet sein Programm nicht; gezeigt werden die Tage, die es zuletzt quittiert hat.": "Het apparaat volgt het weekprogramma in de modus Auto. Het meldt zijn programma niet; getoond worden de dagen die het het laatst heeft bevestigd.",
  "Gespeichert": "Opgeslagen",
  "Jeder Punkt gilt bis zu seiner Uhrzeit (5-Minuten-Schritte), der letzte bis 24:00. Bis zu 13 Punkte je Tag.": "Elk punt geldt tot zijn tijd (stappen van 5 minuten), het laatste tot 24:00. Tot 13 punten per dag.",
  "Je Tag ein bis zwei Telegramme. Geschrieben wird im Hintergrund, auch wenn die Seite geschlossen wird.": "Eén à twee telegrammen per dag. Er wordt op de achtergrond geschreven, ook als de pagina wordt gesloten.",
  "Uhr des Geräts": "Klok van het apparaat",
  "Uhr stellen": "Klok instellen",
  "Das Gerät schaltet sein Wochenprogramm nach seiner eigenen Uhr. Gestellt wird sie auf die Zeit von Home Assistant; das Gerät quittiert.": "Het apparaat schakelt zijn weekprogramma volgens zijn eigen klok. Die wordt ingesteld op de tijd van Home Assistant; het apparaat bevestigt.",
  "Uhr von {name} gestellt.": "Klok van {name} ingesteld.",
  "wird gestellt …": "wordt ingesteld …",
  "Uhr jetzt stellen": "Klok nu instellen",
  "Auf andere Thermostate kopieren": "Naar andere thermostaten kopiëren",
  "ganzer Bereich": "hele ruimte",
  "Mit einem Thermostat verknüpfte Thermostate des Raums bekommen das Programm automatisch mit; je Raum reicht dann ein Gerät.": "Thermostaten van de kamer die met een thermostaat gekoppeld zijn, krijgen het programma automatisch mee; per kamer is dan één apparaat genoeg.",
  "Erst ein Programm schreiben, dann lässt es sich kopieren.": "Schrijf eerst een programma, dan kan het worden gekopieerd.",
  "Alle Funkmodule nutzen dieselbe Zentralen-Adresse. Das zugeordnete Modul sendet die Befehle an das Gerät, empfangen wird über alle. Umstellen sendet nichts an das Gerät und braucht kein Neuanlernen.": "Alle radiomodules gebruiken hetzelfde centrale-adres. De toegewezen module stuurt de opdrachten naar het apparaat, ontvangen gebeurt via alle modules. Omschakelen stuurt niets naar het apparaat en vereist geen nieuwe inleerprocedure.",
  "nicht gehört": "niet gehoord",
  "bester Empfang": "beste ontvangst",
  "zugeordnet": "toegewezen",
  "Funkmodul ist gerade nicht verbunden": "Radiomodule is op dit moment niet verbonden",
  "{name} sendet jetzt über {radio}.": "{name} zendt nu via {radio}.",
  "Zuordnen": "Toewijzen",
  "Empfangswerte stammen aus den letzten Telegrammen des Geräts. Ein Modul, das das Gerät nie gehört hat, erreicht es vermutlich auch beim Senden nicht.": "De ontvangstwaarden komen uit de laatste telegrammen van het apparaat. Een module die het apparaat nooit heeft gehoord, bereikt het waarschijnlijk ook niet bij het zenden.",
  "Verknüpfung mit {name} beauftragt.": "Koppeling met {name} aangevraagd.",
  "Lösen von {name} beauftragt.": "Ontkoppelen van {name} aangevraagd.",
  "verknüpft": "gekoppeld",
  "Lösen": "Ontkoppelen",
  "Erneut senden": "Opnieuw verzenden",
  "Verknüpfen": "Koppelen",
  "{what}: {text}": "{what}: {text}",
  "Partner auswählen": "Partner kiezen",
  "Partner auswählen …": "Partner kiezen …",
  "kein weiteres Gerät möglich": "geen apparaat meer mogelijk",
  "Keine Verknüpfungen.": "Geen koppelingen.",
  "Bereich": "Ruimte",
  "Bereich des Geräts in Home Assistant": "Ruimte van het apparaat in Home Assistant",
  "Bereich gesetzt: {name}": "Ruimte ingesteld: {name}",
  "Mit allen Geräten im Bereich verknüpfen ({n})": "Met alle apparaten in de ruimte koppelen ({n})",
  "Verknüpft dieses Gerät mit allen passenden Geräten, die in Home Assistant im selben Bereich stehen.": "Koppelt dit apparaat met alle geschikte apparaten die in Home Assistant in dezelfde ruimte staan.",
  "Diese Verknüpfungen werden beauftragt:": "Deze koppelingen worden aangevraagd:",
  "{n} Verknüpfungen beauftragt.": "{n} koppelingen aangevraagd.",
  "Temperatur für die Komfort-Taste am Gerät und das Preset „Komfort“. Gilt für den ganzen Raum.": "Temperatuur voor de comforttoets op het apparaat en de preset ‘Comfort’. Geldt voor de hele kamer.",
  "Absenktemperatur für die Eco-Taste, den Eco-Taster und das Preset „Eco“. Gilt für den ganzen Raum.": "Verlaagde temperatuur voor de eco-toets, de eco-schakelaar en de preset ‘Eco’. Geldt voor de hele kamer.",
  "Höchster Sollwert, der sich am Gerät einstellen lässt.": "Hoogste doeltemperatuur die op het apparaat in te stellen is.",
  "Niedrigster Sollwert, der sich am Gerät einstellen lässt.": "Laagste doeltemperatuur die op het apparaat in te stellen is.",
  "Korrigiert die gemessene Temperatur, z. B. −1 K, wenn das Thermostat direkt am Heizkörper zu warm misst.": "Corrigeert de gemeten temperatuur, bijv. −1 K als de thermostaat direct bij de radiator te warm meet.",
  "Sollwert, solange ein Fenster offen ist – über einen Fensterkontakt oder die eigene Erkennung des Thermostats.": "Doeltemperatuur zolang een raam open is – via een raamcontact of de eigen detectie van de thermostaat.",
  "So lange gilt die Fenster-auf-Temperatur, wenn das Thermostat selbst einen Temperatursturz erkennt. 0 = eigene Erkennung aus (ein Fensterkontakt wirkt weiter).": "Zo lang geldt de raam-open-temperatuur als de thermostaat zelf een temperatuurval detecteert. 0 = eigen detectie uit (een raamcontact werkt nog wel).",
  "Wie lange Boost das Ventil weit öffnet. Der Wandthermostat zählt seine Anzeige danach herunter.": "Hoe lang boost de klep wijd opent. De wandthermostaat telt zijn display daarmee af.",
  "Ventilöffnung während Boost.": "Klepopening tijdens boost.",
  "Wochentag der Ventilfahrt gegen Festsitzen (Entkalkung).": "Weekdag van de klepbeweging tegen vastzitten (ontkalking).",
  "Uhrzeit der wöchentlichen Ventilfahrt.": "Tijdstip van de wekelijkse klepbeweging.",
  "Größte Ventilöffnung – begrenzt die Heizleistung dieses Heizkörpers.": "Grootste klepopening – begrenst het verwarmingsvermogen van deze radiator.",
  "Verschiebt die Ventilstellung, z. B. bei Ventilen, die erst spät öffnen.": "Verschuift de klepstand, bijv. bij kleppen die pas laat openen.",
  "Was das Display des Wandthermostats zeigt. Am Gerät ist das Menü gesperrt, solange es an einer Zentrale hängt.": "Wat het display van de wandthermostaat toont. Op het apparaat is het menu vergrendeld zolang het aan een centrale is ingeleerd.",
  "Der Heizkörper meldet seine Ist-Temperatur nur, wenn sich bei ihm etwas ändert. eq3_max stößt ihn in diesem Abstand an (Sollwert +0,5 °C bis zur Meldung, etwa 1 min, dann zurück). Kostet zwei Telegramme und etwas Batterie; ausgelassen, wenn er von selbst gemeldet hat.": "De radiator meldt zijn huidige temperatuur alleen als er bij hem iets verandert. eq3_max geeft hem met deze tussenpoos een duwtje (doeltemperatuur +0,5 °C tot de melding, ongeveer 1 min, daarna terug). Kost twee telegrammen en wat batterij; wordt overgeslagen als hij uit zichzelf heeft gemeld.",
  "Ist-Temperatur abfragen": "Huidige temperatuur opvragen",
  "aus": "uit",
  "alle 15 min": "elke 15 min",
  "alle 30 min": "elke 30 min",
  "stündlich": "elk uur",
  "alle 2 Stunden": "elke 2 uur",
  "alle 4 Stunden": "elke 4 uur",
  "Abfrage: {value}": "Opvragen: {value}",
  "Erklärung": "Uitleg",
  "keine": "geen",
  "Setzen": "Instellen",
  "Entfernen": "Verwijderen",
  "Für den Raum vergeben": "Voor de kamer toewijzen",
  "Für diesen Raum ist noch kein vollständiges Wochenprogramm bekannt. Er läuft deshalb manuell; Automatik ist möglich, sobald hier ein Wochenprogramm geschrieben wurde.": "Voor deze kamer is nog geen volledig weekprogramma bekend. Hij loopt daarom handmatig; Auto is mogelijk zodra hier een weekprogramma is geschreven.",
  "Wochenprogramm festlegen": "Weekprogramma vastleggen",
  "Die Thermostate dieses Raums haben keine gemeinsame Gruppe; die Temperatur geht an jedes einzeln (je Thermostat etwa 13 s Sendezeit je Stunde), und zeitweise regeln sie auf den eigenen Fühler. Eine gemeinsame Gruppe behebt das.": "De thermostaten van deze kamer hebben geen gemeenschappelijke groep; de temperatuur gaat naar elk afzonderlijk (per thermostaat ongeveer 13 s zendtijd per uur), en af en toe regelen ze op hun eigen sensor. Een gemeenschappelijke groep lost dat op.",
  "Das Thermostat dieses Raums hat keine Gruppen-ID; die Temperatur wird einzeln an es gesendet. Mit einer Gruppen-ID geht sie an die Gruppe, und später verknüpfte Thermostate kommen dazu.": "De thermostaat van deze kamer heeft geen groeps-ID; de temperatuur wordt er rechtstreeks naartoe gestuurd. Met een groeps-ID gaat ze naar de groep, en later gekoppelde thermostaten komen erbij.",
  "Die Thermostate dieses Raums sind an verschiedenen Funkmodulen; die Temperatur geht an jedes einzeln (je Thermostat etwa 13 s Sendezeit je Stunde), und zeitweise regeln sie auf den eigenen Fühler. Eine Gruppe hilft hier nicht – dafür müssten alle am selben Funkmodul sein.": "De thermostaten van deze kamer hangen aan verschillende radiomodules; de temperatuur gaat naar elk afzonderlijk (per thermostaat ongeveer 13 s zendtijd per uur), en af en toe regelen ze op hun eigen sensor. Een groep helpt hier niet – daarvoor zouden ze allemaal aan dezelfde radiomodule moeten hangen.",
  "Gruppen-ID {group} gesendet – wartet auf Quittung.": "Groeps-ID {group} verzonden – wacht op bevestiging.",
  "Gruppen-ID entfernt – wartet auf Quittung.": "Groeps-ID verwijderd – wacht op bevestiging.",
  "Raum bekommt Gruppen-ID {group} ({n} Geräte) – wartet auf Quittung.": "Kamer krijgt groeps-ID {group} ({n} apparaten) – wacht op bevestiging.",
  "Geräte einer Gruppe übernehmen Stellbefehle gemeinsam. „Für den Raum vergeben“ gibt diesem Thermostat und den mit ihm verknüpften Thermostaten eine gemeinsame freie ID (1–255) und entfernt sie bei allen anderen.": "Apparaten in één groep voeren stelopdrachten samen uit. ‘Voor de kamer toewijzen’ geeft deze thermostaat en de thermostaten die ermee gekoppeld zijn één gemeenschappelijke vrije ID (1–255) en verwijdert die bij alle andere.",
  "Partner hinzufügen": "Partner toevoegen",
  "Zur Auswahl stehen nur Geräte, die sich mit diesem verknüpfen lassen und noch nicht verknüpft oder beauftragt sind.": "Er worden alleen apparaten aangeboden die met dit apparaat te koppelen zijn en nog niet gekoppeld of aangevraagd zijn.",
  "Das Gerät übernimmt nur ganze Sätze: Werte ändern und den Satz mit einem Klick senden. Gezeigt wird der zuletzt quittierte Wert; „ausstehend“ heißt gesendet, aber noch nicht quittiert.": "Het apparaat accepteert alleen volledige sets: wijzig waarden en verstuur de set met één klik. Getoond wordt de laatst bevestigde waarde; ‘in behandeling’ betekent verzonden, maar nog niet bevestigd.",
  "ausstehend: {value}": "in behandeling: {value}",
  "quittiert: {value}": "bevestigd: {value}",
  "{min} … {max}, Schritt {step}": "{min} … {max}, stap {step}",
  "Satz ausstehend": "Set in behandeling",
  "nicht quittiert – wird beim nächsten Melden erneut gesendet": "niet bevestigd – wordt bij de volgende melding opnieuw verzonden",
  "Verwerfen": "Verwerpen",
  "Satz senden": "Set verzenden",
  "Wert muss zwischen {min} und {max} in Schritten von {step} liegen": "Waarde moet tussen {min} en {max} liggen, in stappen van {step}",
  "{n} geändert": "{n} gewijzigd",
  "Satz „{title}“ an {name} senden:": "Set ‘{title}’ naar {name} verzenden:",
  "Mit dem Satz gehen diese angenommenen Werksvorgaben mit (am Gerät nie gelesen):": "Met de set gaan deze aangenomen fabrieksinstellingen mee (nooit van het apparaat gelezen):",
  "Alle übrigen Werte des Satzes sind bekannt.": "Alle overige waarden van de set zijn bekend.",
  "Senden": "Verzenden",
  "Satz „{title}“ gesendet – wartet auf Quittung.": "Set ‘{title}’ verzonden – wacht op bevestiging.",
  " Werksvorgaben mitgesendet: {labels}.": " Fabrieksinstellingen meegestuurd: {labels}.",
  "Virtuelles Gerät anlegen": "Virtueel apparaat aanmaken",
  "Ein virtuelles Gerät tritt gegenüber den Thermostaten wie ein MAX!-Gerät auf und bekommt seine Werte von einer Entität aus Home Assistant.": "Een virtueel apparaat gedraagt zich tegenover de thermostaten als een MAX!-apparaat en krijgt zijn waarden van een entiteit in Home Assistant.",
  "Art": "Soort",
  "Name": "Naam",
  "Quelle": "Bron",
  "Entität suchen …": "Entiteit zoeken …",
  "Keine passende Entität gefunden.": "Geen passende entiteit gevonden.",
  "Bitte eine Entität aus der Liste wählen.": "Kies een entiteit uit de lijst.",
  "Quelle: ein binärer Sensor; an heißt offen.": "Bron: een binaire sensor; aan betekent open.",
  "Quelle: ein Temperatursensor; sein Wert geht als Ist-Temperatur an die verknüpften Thermostate.": "Bron: een temperatuursensor; zijn waarde gaat als huidige temperatuur naar de gekoppelde thermostaten.",
  "Kostet etwa 13 s der 36 s Sendezeit je Stunde; ein Funkmodul reicht für zwei virtuelle Wandthermostate. Läuft Home Assistant nicht, antwortet niemand für das virtuelle Wandthermostat.": "Kost ongeveer 13 s van de 36 s zendtijd per uur; één radiomodule is genoeg voor twee virtuele wandthermostaten. Als Home Assistant niet draait, antwoordt niemand voor de virtuele wandthermostaat.",
  "Anlegen": "Aanmaken",
  "„{name}“ angelegt – die Integration lädt neu.": "‘{name}’ aangemaakt – de integratie wordt opnieuw geladen.",
  "virtuell": "virtueel",
  "Quelle nicht verfügbar": "Bron niet beschikbaar",
  "wird entfernt": "wordt verwijderd",
  "Virtuelles Gerät": "Virtueel apparaat",
  "Ändern": "Wijzigen",
  "Quelle von {name}: {source}": "Bron van {name}: {source}",
  "Quelle von {name}": "Bron van {name}",
  "Die Quelle meldet gerade keinen verwertbaren Wert; das Gerät sendet so lange nichts.": "De bron meldt op dit moment geen bruikbare waarde; zolang verzendt het apparaat niets.",
  "Entfernen löst zuerst alle Verknüpfungen; das Gerät verschwindet, sobald die verknüpften Geräte das quittiert haben.": "Verwijderen ontkoppelt eerst alle partners; het apparaat verdwijnt zodra de gekoppelde apparaten dat hebben bevestigd.",
  "„{name}“ entfernen? Die verknüpften Geräte bekommen zuerst den Auftrag, die Verknüpfung zu lösen.": "‘{name}’ verwijderen? De gekoppelde apparaten krijgen eerst de opdracht de koppeling op te heffen.",
  "„{name}“ entfernt.": "‘{name}’ verwijderd.",
  "Wird entfernt, sobald alle verknüpften Geräte das Lösen quittiert haben.": "Wordt verwijderd zodra alle gekoppelde apparaten het ontkoppelen hebben bevestigd.",
  "Trotzdem entfernen": "Toch verwijderen",
  "Ein Thermostat, das die Verknüpfung noch kennt, sendet danach ins Leere und kann bis zu einer Stunde verstummen.": "Een thermostaat die de koppeling nog kent, zendt daarna in het niets en kan tot een uur lang zwijgen.",
  "{contact} ist mit {thermostat} verknüpft, aber nicht mit diesem Wandthermostat. Damit es bei offenem Fenster die Fenster-auf-Temperatur sendet, den Kontakt auch hier verknüpfen.": "{contact} is gekoppeld met {thermostat}, maar niet met deze wandthermostaat. Koppel het contact ook hier, zodat de wandthermostaat bij een open raam de raam-open-temperatuur verzendt.",
  "Das Wochenprogramm von {name} weicht von dem des Wandthermostats ab.": "Het weekprogramma van {name} wijkt af van dat van de wandthermostaat.",
  "Programm des Wandthermostats übernehmen": "Programma van de wandthermostaat overnemen",
  "Wochenprogramm des Wandthermostats auf {name} kopiert.": "Weekprogramma van de wandthermostaat naar {name} gekopieerd.",
  "Empfang": "Ontvangst",
  "Empfang anzeigen": "Ontvangst tonen",
  "Empfang ausblenden": "Ontvangst verbergen",
  "{n} schwach": "{n} zwak",
  "schwach": "zwak",
  "gut": "goed",
  "besser über {radio}": "beter via {radio}",
  "Noch keine Empfangswerte.": "Nog geen ontvangstwaarden.",
  "Schwach heißt: unter −85 dBm am besten Modul. Abhilfe: das Funkmodul höher und mittiger aufstellen, weg von Metall, oder ein zweites Funkmodul in die Nähe der schwachen Geräte.": "Zwak betekent: onder −85 dBm bij de beste module. Oplossing: de radiomodule hoger en centraler plaatsen, weg van metaal, of een tweede radiomodule bij de zwakke apparaten zetten.",
  "„besser über …“: Ein anderes Modul hört das Gerät mindestens 6 dB besser als das zugeordnete. Im Gerät unter „Funkmodul“ umstellen; das sendet nichts und braucht kein Neuanlernen.": "‘beter via …’: een andere module hoort het apparaat minstens 6 dB beter dan de toegewezen module. Wijzig dit bij het apparaat onder ‘Radiomodule’; er wordt niets verzonden en opnieuw inleren is niet nodig.",
  "Erreicht die Solltemperatur oft nicht – mehr Durchfluss.": "Haalt de doeltemperatuur vaak niet – meer doorstroming.",
  "Heizt deutlich langsamer auf als die anderen Räume – mehr Durchfluss.": "Warmt duidelijk langzamer op dan de andere ruimtes – meer doorstroming.",
  "Ventil steht dauerhaft weiter offen als in den anderen Räumen – mehr Durchfluss.": "De klep staat blijvend verder open dan in de andere ruimtes – meer doorstroming.",
  "Heizt deutlich schneller auf als die anderen Räume – weniger Durchfluss.": "Warmt duidelijk sneller op dan de andere ruimtes – minder doorstroming.",
  "Entlastet einen Raum, der schon ganz offen steht – weniger Durchfluss.": "Ontlast een ruimte die al volledig open staat – minder doorstroming.",
  "Ventil steht dauerhaft weit weniger offen als in den anderen Räumen – weniger Durchfluss.": "De klep staat blijvend veel minder open dan in de andere ruimtes – minder doorstroming.",
  "Steht schon bei 100 % und bekommt trotzdem zu wenig: Vorlauftemperatur oder Pumpe prüfen.": "Staat al op 100 % en krijgt toch te weinig: aanvoertemperatuur of pomp controleren.",
  "Ventil kaum offen: der Heizkörper ist für den Raum reichlich.": "Klep nauwelijks open: de radiator is ruim voor de ruimte.",
  "Lernt noch – {events} Ereignisse, {days} Tage.": "Leert nog – {events} opwarmingen, {days} dagen.",
  "Ventil-Einstellungen noch nicht gelesen – sie werden gerade abgefragt.": "Klepinstellingen nog niet gelezen – ze worden opgevraagd.",
  "Vom Abgleich ausgenommen.": "Uitgesloten van inregelen.",
  "Eingefroren: die letzten Schritte gingen hin und her.": "Bevroren: de laatste stappen gingen heen en weer.",
  "Von Hand geändert – die Automatik wartet 28 Tage.": "Met de hand gewijzigd – de automatische stand wacht 28 dagen.",
  "Letzter Schritt vor weniger als einer Woche.": "Laatste stap minder dan een week geleden.",
  "Passt – kein Schritt nötig.": "Prima – geen stap nodig.",
  "Hydraulischer Abgleich": "Hydraulisch inregelen",
  "Geräte": "Apparaten",
  "Abgleich": "Inregelen",
  "Hausmittel": "Huisgemiddelde",
  "Aufheizrate je Heizvorgang": "Opwarmsnelheid per verwarmingsbeurt",
  "Noch keine Räume mit Thermostat.": "Nog geen ruimtes met thermostaat.",
  "Automatisch – ein Raum pro Nacht": "Automatisch – één ruimte per nacht",
  "Nur Vorschläge": "Alleen voorstellen",
  "nur Ventil": "alleen klep",
  "Aufheizen": "Opwarmen",
  "Dauerventil": "Gemiddelde klep",
  "Ventil max.": "Klep max.",
  "Übernehmen": "Overnemen",
  "Ausnehmen": "Uitsluiten",
  "Einbeziehen": "Meenemen",
  "Einfrieren aufheben": "Bevriezing opheffen",
  "Verlauf": "Verloop",
  "„Ventil maximal“ in {room} von {old} auf {new} % setzen?": "„Klep maximaal” in {room} van {old} naar {new} % zetten?",
  "„Ventil maximal“ in {room} auf {new} % gesetzt.": "„Klep maximaal” in {room} op {new} % gezet.",
  "von Hand": "met de hand",
  "automatisch": "automatisch",
  "{k} K/h · {min} min": "{k} K/u · {min} min",
  "Mit einem Wandthermostat zählt, wie schnell der Raum warm wird; ohne nur, wie weit das Ventil im Mittel offen steht. Ein Schritt ist 10 %, höchstens einer pro Raum und Woche.": "Met een wandthermostaat telt hoe snel de ruimte opwarmt; zonder alleen hoe ver de klep gemiddeld open staat. Eén stap is 10 %, hoogstens één per ruimte en week.",
};

/** Text in der Sprache des Benutzers; {name}-Platzhalter aus params. */
function t(text, params) {
  let out = LANG === "de" ? text
    : LANG === "nl" && NL[text] !== undefined ? NL[text]
      : (EN[text] !== undefined ? EN[text] : text);
  if (params) out = out.replace(/\{(\w+)\}/g, (match, name) => (name in params ? String(params[name]) : match));
  return out;
}

function numberLocale() {
  return LANG === "de" ? "de-DE" : LANG === "nl" ? "nl-NL" : "en-US";
}

const AIRTIME_WARN = 0.5;
const AIRTIME_ALARM = 0.8;

const TYPE_ICONS = {
  heating_thermostat: "mdi:radiator",
  wall_thermostat: "mdi:thermostat",
  shutter_contact: "mdi:window-open-variant",
  push_button: "mdi:gesture-tap-button",
  plug_adapter: "mdi:power-socket-de",
  cube: "mdi:cube-outline",
};
// Contacts by the device class set in Home Assistant: [device, open, closed].
const CONTACT_ICONS = {
  door: ["mdi:door", "mdi:door-open", "mdi:door-closed"],
  garage_door: ["mdi:garage", "mdi:garage-open", "mdi:garage"],
};

/** Attributes of the device's main entity as Home Assistant has them now. */
function entityAttrs(hass, dev) {
  const state = hass && hass.states && dev.entity_id ? hass.states[dev.entity_id] : null;
  return (state && state.attributes) || {};
}

/** Symbol of a device: the one chosen for its entity in Home Assistant, a contact else
 * by its device class (door, garage door), everything else by device type. */
function deviceIcon(hass, dev) {
  const attrs = entityAttrs(hass, dev);
  if (attrs.icon) return attrs.icon;
  const contact = dev.type === "shutter_contact" && CONTACT_ICONS[attrs.device_class];
  return contact ? contact[0] : TYPE_ICONS[dev.type] || "mdi:help";
}

/** Symbol of a contact's state (open/closed), same rule as deviceIcon. */
function contactIcon(hass, dev, isOpen) {
  const attrs = entityAttrs(hass, dev);
  if (attrs.icon) return attrs.icon;
  const contact = CONTACT_ICONS[attrs.device_class];
  if (contact) return contact[isOpen ? 1 : 2];
  return isOpen ? "mdi:window-open-variant" : "mdi:window-closed-variant";
}

/** What decides the symbols of all devices: a change re-renders the page. */
function iconSignature(hass, data) {
  if (!data) return "";
  return data.entries.map((entry) => entry.devices.map((dev) => {
    const attrs = entityAttrs(hass, dev);
    return `${attrs.icon || ""}/${attrs.device_class || ""}`;
  }).join(",")).join(";");
}

/** Items in the user's order: those named in `order` first, in that order; the rest
 * behind them as they came (the default order). Unknown keys in `order` are ignored. */
/** Devices that can take `dev`'s place (#29), as the server names them: by name, with
 * the serial (a freshly paired device is often still called by it). */
// --- Abgleich (#30) ---------------------------------------------------------
const BALANCING_REASONS = {
  not_reached: "Erreicht die Solltemperatur oft nicht – mehr Durchfluss.",
  slow: "Heizt deutlich langsamer auf als die anderen Räume – mehr Durchfluss.",
  steady_high: "Ventil steht dauerhaft weiter offen als in den anderen Räumen – mehr Durchfluss.",
  fast: "Heizt deutlich schneller auf als die anderen Räume – weniger Durchfluss.",
  relieve: "Entlastet einen Raum, der schon ganz offen steht – weniger Durchfluss.",
  steady_low: "Ventil steht dauerhaft weit weniger offen als in den anderen Räumen – weniger Durchfluss.",
};
const BALANCING_HINTS = {
  check_supply: "Steht schon bei 100 % und bekommt trotzdem zu wenig: Vorlauftemperatur oder Pumpe prüfen.",
  oversupplied: "Ventil kaum offen: der Heizkörper ist für den Raum reichlich.",
  learning: "Lernt noch – {events} Ereignisse, {days} Tage.",
  unread: "Ventil-Einstellungen noch nicht gelesen – sie werden gerade abgefragt.",
};
const BALANCING_BLOCKS = {
  excluded: "Vom Abgleich ausgenommen.",
  frozen: "Eingefroren: die letzten Schritte gingen hin und her.",
  manual: "Von Hand geändert – die Automatik wartet 28 Tage.",
  week: "Letzter Schritt vor weniger als einer Woche.",
};

/** Ein Satz je Grund, Hinweis und Sperre einer Zeile von eq3_max/balancing, in `lang`. */
/** Reiter der Seite: „Geräte | Abgleich“ nur, wenn ein Eintrag den Abgleich eingeschaltet hat. */
export function panelTabs(balancing) {
  const on = Object.values(balancing || {}).some((data) => data && data.mode && data.mode !== "off");
  return on ? ["devices", "balancing"] : [];
}

/** Reiter und Raum aus der Adresse (?tab=abgleich&room=…), so verlinkt die Kachel hierher. */
export function panelView(search) {
  const qs = new URLSearchParams(search || "");
  return qs.get("tab") === "abgleich" ? { view: "balancing", room: qs.get("room") || null } : { view: "devices", room: null };
}

/** URL des Grafikmoduls neben dieser Datei, mit demselben Cache-Buster. */
function balancingModuleUrl(importerUrl) {
  const url = new URL(importerUrl);
  url.pathname = url.pathname.replace(/[^/]*$/, "eq3-max-balancing.js");
  return url.toString();
}

export function balancingReason(row, lang) {
  const before = LANG;
  if (lang) LANG = lang;
  try {
    const parts = [];
    if (row.reason && BALANCING_REASONS[row.reason]) parts.push(t(BALANCING_REASONS[row.reason]));
    if (row.hint && BALANCING_HINTS[row.hint]) parts.push(t(BALANCING_HINTS[row.hint], { events: row.events || 0, days: row.days || 0 }));
    if (row.blocked && BALANCING_BLOCKS[row.blocked]) parts.push(t(BALANCING_BLOCKS[row.blocked]));
    return parts.length ? parts.join(" ") : t("Passt – kein Schritt nötig.");
  } finally {
    LANG = before;
  }
}

export function replaceOptions(entry, dev) {
  const wanted = new Set(dev.replace_candidates || []);
  // replace_hint: paired within the last week and still free, i.e. really new.
  return entry.devices
    .filter((d) => wanted.has(d.serial))
    .map((d) => ({ serial: d.serial, name: d.name, label: `${d.name} · ${d.serial}`, fresh: !!d.replace_hint }))
    .sort((a, b) => (b.fresh - a.fresh) || a.name.localeCompare(b.name));
}

export function applyOrder(items, keyOf, order) {
  if (!order || !order.length) return items;
  const rank = new Map(order.map((key, index) => [key, index]));
  const known = items.filter((item) => rank.has(keyOf(item))).sort((a, b) => rank.get(keyOf(a)) - rank.get(keyOf(b)));
  return [...known, ...items.filter((item) => !rank.has(keyOf(item)))];
}

/** The keys with `key` moved one place (dir -1 forward, +1 back); unchanged at the ends. */
export function moveKey(keys, key, dir) {
  const from = keys.indexOf(key);
  const to = from + dir;
  if (from < 0 || to < 0 || to >= keys.length) return keys;
  const result = [...keys];
  [result[from], result[to]] = [result[to], result[from]];
  return result;
}

const LAYOUT_KEY = "eq3_max_panel";
const COLLAPSED_KEY = "eq3_max_panel_collapsed";

function waitingLabel(radio) {
  return radio.waiting_reason === "module" ? "Funkmodul wartet auf Sendezeit" : "wartet auf Sendezeit";
}

const MODE_LABELS = { auto: "Automatik", manual: "Manuell", temporary: "Temporär", boost: "Boost" };
const PRESET_LABELS = { away: "Abwesend", boost: "Boost" };
const HVAC_LABELS = { off: "Aus" };
const TONE_COLORS = {
  heat: "var(--e3-heat)", open: "var(--e3-open)", alert: "var(--e3-error)", off: "var(--e3-muted)", idle: "var(--e3-accent)",
};
// Wochentage, wie MAX! sie zählt (0 = Samstag); so stehen sie in den Befehlsschlüsseln.
const QUEUE_DAYS = ["Samstag", "Sonntag", "Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag"];
const WP_DAYS = ["Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"];
const SOURCE_LABELS = { homegear: "Homegear", werksvorgabe: "Werksvorgabe", gesetzt: "gesetzt", gemeldet: "gemeldet" };
const LINK_LABELS = {
  pending: "ausstehend",
  waiting: "wartet auf Gerät",
  failed: "fehlgeschlagen",
  rejected: "abgelehnt",
  one_sided: "einseitig",
};
const LINK_CHIP = { pending: "warn", waiting: "warn", failed: "error", rejected: "error", one_sided: "warn" };
const SLEEPER_HINTS = {
  shutter_contact:
    "Fensterkontakte hören nur kurz zu. Am sichersten kommt eine Änderung an, wenn die Anlerntaste des Kontakts kurz gedrückt wird (LED blinkt, er bleibt angelernt). Fenster öffnen und schließen reicht nur, wenn der Kontakt schon mit einem Thermostat verknüpft ist.",
  push_button:
    "Eco-Taster hören nur kurz nach dem eigenen Senden zu: Änderungen gehen erst raus, wenn der Taster einmal gedrückt wird (oder die Anlerntaste).",
};
// Anzeigenamen nach Schlüssel (der Server schickt sie auch, aber nur auf Deutsch).
const TYPE_NAMES = {
  cube: "Cube",
  heating_thermostat: "Heizkörperthermostat",
  heating_thermostat_plus: "Heizkörperthermostat+",
  wall_thermostat: "Wandthermostat",
  shutter_contact: "Fensterkontakt",
  push_button: "Eco-Taster",
  plug_adapter: "Zwischenstecker (noch nicht unterstützt)",
};
const SET_TITLES = { temp: "Temperaturen", valve: "Ventil", display: "Anzeige" };
const CONFIG_LABELS = {
  komfort: "Komforttemperatur",
  eco: "Eco-Temperatur",
  maximal: "Maximaltemperatur",
  minimal: "Minimaltemperatur",
  offset: "Temperatur-Offset",
  fenster_temperatur: "Fenster-auf-Temperatur",
  fenster_dauer: "Fenster-auf-Dauer",
  boost_dauer: "Boost-Dauer",
  boost_ventil: "Boost-Ventilstellung",
  entkalkung_tag: "Entkalkung Tag",
  entkalkung_stunde: "Entkalkung Stunde",
  ventil_max: "Ventil maximal",
  ventil_offset: "Ventil-Offset",
  anzeige: "Anzeige",
};
// Optionsschlüssel der Anzeige (Wandthermostat) -> deutscher Text (Anzeige über t()).
const DISPLAY_KEYS = { setpoint: "Soll-Temperatur", actual: "Ist-Temperatur" };
// Erklärtexte je Einstellwert (Mouseover und ⓘ).
const CONFIG_HELP = {
  komfort: "Temperatur für die Komfort-Taste am Gerät und das Preset „Komfort“. Gilt für den ganzen Raum.",
  eco: "Absenktemperatur für die Eco-Taste, den Eco-Taster und das Preset „Eco“. Gilt für den ganzen Raum.",
  maximal: "Höchster Sollwert, der sich am Gerät einstellen lässt.",
  minimal: "Niedrigster Sollwert, der sich am Gerät einstellen lässt.",
  offset: "Korrigiert die gemessene Temperatur, z. B. −1 K, wenn das Thermostat direkt am Heizkörper zu warm misst.",
  fenster_temperatur: "Sollwert, solange ein Fenster offen ist – über einen Fensterkontakt oder die eigene Erkennung des Thermostats.",
  fenster_dauer: "So lange gilt die Fenster-auf-Temperatur, wenn das Thermostat selbst einen Temperatursturz erkennt. 0 = eigene Erkennung aus (ein Fensterkontakt wirkt weiter).",
  boost_dauer: "Wie lange Boost das Ventil weit öffnet. Der Wandthermostat zählt seine Anzeige danach herunter.",
  boost_ventil: "Ventilöffnung während Boost.",
  entkalkung_tag: "Wochentag der Ventilfahrt gegen Festsitzen (Entkalkung).",
  entkalkung_stunde: "Uhrzeit der wöchentlichen Ventilfahrt.",
  ventil_max: "Größte Ventilöffnung – begrenzt die Heizleistung dieses Heizkörpers.",
  ventil_offset: "Verschiebt die Ventilstellung, z. B. bei Ventilen, die erst spät öffnen.",
  anzeige: "Was das Display des Wandthermostats zeigt. Am Gerät ist das Menü gesperrt, solange es an einer Zentrale hängt.",
  ist_abfragen: "Der Heizkörper meldet seine Ist-Temperatur nur, wenn sich bei ihm etwas ändert. eq3_max stößt ihn in diesem Abstand an (Sollwert +0,5 °C bis zur Meldung, etwa 1 min, dann zurück). Kostet zwei Telegramme und etwas Batterie; ausgelassen, wenn er von selbst gemeldet hat.",
};
const POLL_LABELS = { 0: "aus", 15: "alle 15 min", 30: "alle 30 min", 60: "stündlich", 120: "alle 2 Stunden", 240: "alle 4 Stunden" };
// Optionsschlüssel von entkalkung_tag -> deutscher Wochentag (Anzeige über t()).
const DAY_KEYS = {
  monday: "Montag", tuesday: "Dienstag", wednesday: "Mittwoch", thursday: "Donnerstag",
  friday: "Freitag", saturday: "Samstag", sunday: "Sonntag",
};
const MAIN_RADIO_NAME = "Hauptmodul";

const STYLE = `
  :host {
    display: block;
    min-height: 100vh;
    background: var(--primary-background-color, #f5f6f8);
    color: var(--primary-text-color, #1c2430);
    font-family: var(--paper-font-body1_-_font-family, Roboto, sans-serif);
    --e3-gap: 16px;
    --e3-radius: var(--ha-card-border-radius, 14px);
    --e3-card: var(--card-background-color, #fff);
    --e3-divider: var(--divider-color, rgba(0, 0, 0, 0.12));
    --e3-muted: var(--secondary-text-color, #6b7380);
    --e3-ok: var(--success-color, #43a047);
    --e3-warn: var(--warning-color, #ffa600);
    --e3-error: var(--error-color, #db4437);
    --e3-accent: var(--primary-color, #03a9f4);
    --e3-heat: var(--state-climate-heat-color, #ff8100);
    --e3-open: var(--warning-color, #ff9800);
    --e3-shadow: var(--ha-card-box-shadow, 0 1px 2px rgba(0, 0, 0, .08), 0 2px 8px rgba(0, 0, 0, .05));
  }
  :host([embedded]) { min-height: 0; }
  * { box-sizing: border-box; }
  ha-icon { --mdc-icon-size: 20px; display: inline-flex; }
  .toolbar {
    display: flex; align-items: center; gap: 8px; height: 56px; padding: 0 16px;
    background: var(--app-header-background-color, var(--primary-color));
    color: var(--app-header-text-color, #fff);
    font-size: 20px; position: sticky; top: 0; z-index: 2;
  }
  .menu-btn { background: none; border: 0; color: inherit; cursor: pointer; padding: 8px; font-size: 22px; }
  main { padding: 20px var(--e3-gap) 32px; max-width: 1400px; margin: 0 auto; }
  section.entry { margin-bottom: 40px; }

  /* --- Kopf: Funkmodule und Kennzahlen --- */
  .hub {
    background: var(--e3-card); border-radius: var(--e3-radius); padding: 16px 18px;
    box-shadow: var(--e3-shadow); display: flex; flex-direction: column; gap: 14px;
  }
  .hub-head { display: flex; align-items: center; gap: 12px; flex-wrap: wrap; }
  .hub-head .title { font-weight: 600; font-size: 17px; }
  .hub-head .sub { color: var(--e3-muted); font-size: 13px; }
  .pill {
    display: inline-flex; align-items: center; justify-content: center; gap: 6px; border-radius: 999px; padding: 3px 10px;
    font-size: 13px; font-weight: 500; text-align: center; white-space: nowrap; flex: none;
    background: color-mix(in srgb, var(--e3-ok) 14%, transparent); color: var(--e3-ok);
  }
  .pill.bad { background: color-mix(in srgb, var(--e3-error) 14%, transparent); color: var(--e3-error); }
  .pill .dot { width: 8px; height: 8px; }
  .dot { width: 10px; height: 10px; border-radius: 50%; background: var(--e3-error); flex: none; }
  .dot.ok { background: var(--e3-ok); }
  .spacer { flex: 1; }
  .radios { display: grid; gap: 10px; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); }
  .radio {
    border: 1px solid var(--e3-divider); border-radius: 12px; padding: 10px 12px;
    display: flex; flex-direction: column; gap: 8px; min-width: 0;
  }
  .radio .top { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
  .radio .name { font-weight: 600; flex: 1; }
  .qlink {
    font: inherit; color: inherit; background: none; border: 0; padding: 0; cursor: pointer;
    text-decoration: underline dotted; text-underline-offset: 3px;
  }
  .qlink:hover, .qlink:focus-visible { color: var(--primary-text-color); text-decoration-style: solid; }
  .queue { border: 1px solid var(--e3-divider); border-radius: 12px; padding: 8px 12px; font-size: 13.5px; }
  .queue .qhead { font-weight: 600; margin: 6px 0 2px; }
  .queue .qrow { display: flex; flex-wrap: wrap; align-items: baseline; gap: 2px 10px; padding: 5px 0; border-top: 1px solid var(--e3-divider); }
  .queue .qrow:first-child, .queue .qhead + .qrow { border-top: 0; }
  .queue .qrow .who { font-weight: 500; min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
  .queue .qrow .what { flex: 1 1 auto; color: var(--e3-muted); white-space: nowrap; }
  .queue .qrow .st { color: var(--e3-muted); white-space: nowrap; margin-left: auto; }
  .queue .qrow.air .st { color: var(--e3-accent); font-weight: 500; }
  .queue .qrow.held .st { color: var(--e3-error); font-weight: 500; }
  .rf { display: grid; align-items: center; overflow-x: auto; }
  .rf > *, .rf > .qlink { padding: 5px 12px 5px 0; border-top: 1px solid var(--e3-divider); align-self: stretch; display: flex; align-items: center; }
  .rf > .head { font-weight: 600; font-size: 12.5px; color: var(--e3-muted); border-top: 0; }
  .rf > span:first-child { border-top: 0; }
  .rf .st .chip { white-space: nowrap; }
  .rf > .who { min-width: 0; text-align: left; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; display: block; border-radius: 0; }
  .rf .val { display: inline-flex; align-items: center; gap: 6px; white-space: nowrap; color: var(--e3-muted); }
  .rf .val b { color: var(--e3-ok); font-weight: 400; }
  .rf .st { justify-content: flex-end; padding-right: 0; }
  .radio .conn { display: flex; align-items: center; gap: 6px; color: var(--e3-muted); font-size: 12.5px; min-width: 0; }
  .radio .conn span { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
  .radio .conn ha-icon { --mdc-icon-size: 16px; }
  .air { display: flex; align-items: center; gap: 8px; font-size: 12.5px; color: var(--e3-muted); }
  .air .meter { flex: 1; }
  .meter { width: 120px; height: 6px; border-radius: 3px; background: var(--e3-divider); overflow: hidden; }
  .meter > span { display: block; height: 100%; border-radius: 3px; background: var(--e3-accent); transition: width .3s; }
  .wp-note { margin: 8px 0; padding: 8px 10px; border-radius: 8px; font-size: 13px; background: color-mix(in srgb, var(--e3-accent) 12%, transparent); }
  .wp-note.bad { background: color-mix(in srgb, var(--e3-error) 12%, transparent); color: var(--e3-error); }
  .meter.warn > span { background: var(--e3-warn); }
  .meter.alarm > span { background: var(--e3-error); }
  .stats { display: grid; gap: 10px; grid-template-columns: repeat(auto-fill, minmax(165px, 1fr)); }
  .stat {
    border-radius: 12px; padding: 10px 12px; display: flex; align-items: center; gap: 10px;
    background: color-mix(in srgb, var(--e3-divider) 45%, transparent);
  }
  .stat .ic { width: 34px; height: 34px; }
  .stat .v { font-size: 20px; font-weight: 600; line-height: 1.1; }
  .stat .l { font-size: 12px; color: var(--e3-muted); white-space: nowrap; }
  .stat.heat { background: color-mix(in srgb, var(--e3-heat) 12%, transparent); }
  .stat.open { background: color-mix(in srgb, var(--e3-open) 14%, transparent); }
  .stat.alert { background: color-mix(in srgb, var(--e3-error) 12%, transparent); }

  button.action {
    border: 1px solid var(--e3-accent); color: var(--e3-accent); background: transparent;
    border-radius: 999px; padding: 7px 16px; cursor: pointer; font: inherit; font-size: 14px; font-weight: 500;
    transition: background .15s, box-shadow .15s;
  }
  button.action:hover:not(:disabled) { background: color-mix(in srgb, var(--e3-accent) 10%, transparent); }
  button.action.primary { background: var(--e3-accent); color: var(--text-primary-color, #fff); border-color: var(--e3-accent); }
  button.action.primary:hover:not(:disabled) { box-shadow: 0 2px 8px color-mix(in srgb, var(--e3-accent) 40%, transparent); background: var(--e3-accent); }
  button.action.danger { border-color: var(--e3-error); color: var(--e3-error); }
  button.action:disabled { opacity: 0.45; cursor: default; }

  /* --- Abgleich (#30) --- */
  .views {
    display: flex; gap: 4px; padding: 4px; border-radius: 12px; max-width: 360px;
    background: color-mix(in srgb, var(--e3-divider) 45%, transparent);
  }
  .views button {
    flex: 1; background: none; border: 0; padding: 8px 10px; min-height: 40px; cursor: pointer; border-radius: 9px;
    color: var(--e3-muted); font: inherit; font-size: 14px; font-weight: 500;
  }
  .views button.active { background: var(--e3-card); color: var(--primary-text-color); box-shadow: 0 1px 3px rgba(0, 0, 0, .12); }
  .balhelp { margin: 0 2px 10px; font-size: 13px; color: var(--e3-muted); }
  .balgrid { display: grid; grid-template-columns: minmax(0, 1.5fr) minmax(260px, 1fr); gap: 16px; align-items: start; }
  .balgrid.narrow { grid-template-columns: minmax(0, 1fr); }
  .balpic, .baldetail { background: var(--e3-card); border-radius: 12px; padding: 12px; box-shadow: var(--ha-card-box-shadow, 0 1px 3px rgba(0, 0, 0, .1)); }
  .baldetail.off { opacity: 0.7; }
  .balhead { display: flex; align-items: center; flex-wrap: wrap; gap: 8px; }
  .balname { font-size: 18px; font-weight: 600; margin: 0; }
  .balmembers { font-size: 12px; color: var(--e3-muted); margin-top: 2px; }
  .balmetrics { display: flex; flex-wrap: wrap; gap: 4px 16px; margin-top: 8px; font-size: 13px; }
  .balreason { margin-top: 6px; font-size: 13px; color: var(--e3-muted); }
  .balchartwrap { margin-top: 10px; }
  svg.balchart { width: 100%; height: auto; display: block; }
  svg.balchart .axis { stroke: var(--e3-divider); }
  svg.balchart .rise { fill: none; stroke: #e8743b; stroke-width: 2.5; stroke-linejoin: round; }
  svg.balchart .dot { fill: #e8743b; }
  svg.balchart .lim { fill: none; stroke: var(--primary-color, #1d5fd1); stroke-width: 2; }
  svg.balchart .med { stroke: var(--e3-muted); stroke-width: 1.2; stroke-dasharray: 4 3; }
  .ballegend { display: flex; flex-wrap: wrap; gap: 4px 14px; font-size: 12px; color: var(--e3-muted); margin-top: 4px; }
  .ballegend .k::before { content: ""; display: inline-block; width: 14px; height: 0; border-top: 2.5px solid; vertical-align: middle; margin-right: 5px; }
  .ballegend .k.rise::before { border-color: #e8743b; }
  .ballegend .k.lim::before { border-color: var(--primary-color, #1d5fd1); }
  .ballegend .k.med::before { border-top-style: dashed; border-width: 1.5px; }
  .balbtns { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 10px; align-items: center; }
  .balbtns:empty { display: none; }
  .balsub { margin-top: 12px; font-size: 12px; text-transform: uppercase; letter-spacing: .06em; color: var(--e3-muted); }
  ul.balhist { margin: 4px 0 0; padding-left: 18px; font-size: 12px; color: var(--e3-muted); }

  /* --- Bereiche und Karten --- */
  h2.area {
    display: flex; align-items: center; gap: 8px; font-size: 14px; font-weight: 600; letter-spacing: .02em;
    color: var(--e3-muted); margin: 28px 2px 10px; text-transform: uppercase;
  }
  h2.area .count {
    font-size: 11px; font-weight: 600; border-radius: 999px; padding: 1px 7px;
    background: color-mix(in srgb, var(--e3-divider) 70%, transparent); color: var(--e3-muted);
  }
  h2.area::after { content: ""; flex: 1; height: 1px; background: var(--e3-divider); margin-left: 4px; order: 1; }
  h2.area .mvs { order: 2; }
  h2.area .fold {
    display: inline-flex; align-items: center; gap: 8px; border: 0; background: none; padding: 4px 6px 4px 0; margin: -4px 0;
    font: inherit; color: inherit; letter-spacing: inherit; text-transform: inherit; cursor: pointer; border-radius: 8px;
  }
  h2.area .fold ha-icon { --mdc-icon-size: 20px; }
  h2.area .fold:focus-visible, .mv:focus-visible, button.link:focus-visible { outline: 2px solid var(--e3-accent); outline-offset: 2px; }
  h2.area.closed { margin-bottom: 0; }
  .arrange { display: flex; justify-content: flex-end; gap: 14px; margin: 14px 2px -18px; }
  button.link {
    display: inline-flex; align-items: center; gap: 4px; border: 0; background: none; padding: 4px 2px; cursor: pointer;
    font: inherit; font-size: 13px; color: var(--e3-accent);
  }
  button.link ha-icon { --mdc-icon-size: 17px; }
  .mvs { display: inline-flex; gap: 6px; }
  .mv {
    width: 34px; height: 34px; border-radius: 50%; border: 1px solid var(--e3-divider); background: var(--e3-card);
    color: var(--e3-accent); cursor: pointer; display: inline-flex; align-items: center; justify-content: center; padding: 0;
  }
  .mv ha-icon { --mdc-icon-size: 18px; }
  .mv:disabled { opacity: .35; cursor: default; }
  .arr { position: relative; display: flex; }
  .arr > .card { flex: 1; pointer-events: none; opacity: .8; }
  .arr > .mvs { position: absolute; top: 8px; right: 8px; }
  .grid { display: grid; gap: 12px; grid-template-columns: repeat(auto-fill, minmax(270px, 1fr)); }
  .card {
    --tone: var(--e3-muted);
    position: relative; overflow: hidden;
    background: var(--e3-card); border-radius: var(--e3-radius); padding: 14px 16px 12px; cursor: pointer;
    box-shadow: var(--e3-shadow); border: 1px solid transparent;
    display: flex; flex-direction: column; gap: 10px; text-align: left; color: inherit; font: inherit;
    transition: transform .15s, box-shadow .15s, border-color .15s;
  }
  .card::before { content: ""; position: absolute; left: 0; top: 0; bottom: 0; width: 4px; background: transparent; }
  .card:hover { transform: translateY(-2px); box-shadow: 0 6px 18px rgba(0, 0, 0, .12); }
  .card:focus-visible { border-color: var(--e3-accent); outline: none; }
  .card.tone-idle { --tone: var(--e3-accent); }
  .card.tone-heat { --tone: var(--e3-heat); }
  .card.tone-open { --tone: var(--e3-open); }
  .card.tone-alert { --tone: var(--e3-error); }
  .card.tone-heat::before, .card.tone-open::before, .card.tone-alert::before { background: var(--tone); }
  .ic {
    width: 38px; height: 38px; border-radius: 50%; flex: none; display: inline-flex; align-items: center; justify-content: center;
    background: color-mix(in srgb, var(--tone, var(--e3-muted)) 14%, transparent); color: var(--tone, var(--e3-muted));
  }
  .card .head { display: flex; flex-wrap: wrap; align-items: center; gap: 10px; }
  .card .who { flex: 1; min-width: 0; }
  .card .name { font-weight: 600; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
  .card .kind { color: var(--e3-muted); font-size: 12.5px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
  /* Below the title, so a chip never cuts it off. */
  .card .badges { display: flex; flex-wrap: wrap; gap: 3px; flex: 1 0 100%; padding-left: 48px; margin-top: -4px; }
  .temps { display: flex; align-items: baseline; justify-content: space-between; gap: 8px; }
  .temps .cur { font-size: 30px; font-weight: 400; letter-spacing: -.02em; line-height: 1; }
  .temps .cur small { font-size: 15px; color: var(--e3-muted); margin-left: 2px; }
  .target {
    display: inline-flex; align-items: center; gap: 4px; border-radius: 999px; padding: 3px 10px; font-size: 13px; font-weight: 500;
    background: color-mix(in srgb, var(--tone) 14%, transparent); color: var(--primary-text-color);
  }
  .target ha-icon { --mdc-icon-size: 15px; color: var(--tone); }
  .valve { display: flex; align-items: center; gap: 8px; font-size: 12.5px; color: var(--e3-muted); }
  .valve .meter { flex: 1; width: auto; height: 6px; }
  .valve .meter > span { background: var(--tone); }
  .card.tone-idle .valve .meter > span, .card:not([class*="tone-"]) .valve .meter > span { background: var(--e3-muted); }
  .wstate { display: flex; align-items: center; gap: 8px; font-size: 22px; font-weight: 500; }
  .wstate.open { color: var(--e3-open); }
  .card .foot {
    display: flex; flex-wrap: wrap; gap: 4px 14px; color: var(--e3-muted); font-size: 12px; align-items: center;
    border-top: 1px solid var(--e3-divider); padding-top: 9px; margin-top: auto;
  }
  .card .foot > span { display: inline-flex; align-items: center; gap: 4px; }
  .card .foot ha-icon { --mdc-icon-size: 14px; }
  .card .foot .low { color: var(--e3-error); }
  .area-select { border: 1px solid var(--e3-divider); border-radius: 999px; padding: 1px 8px; font: inherit; font-size: 11.5px;
    font-weight: 500; background: transparent; color: inherit; cursor: pointer; }
  .info-btn { border: 0; background: none; color: var(--e3-muted); cursor: pointer; padding: 0 0 0 4px; vertical-align: middle; display: inline-flex; }
  .info-btn ha-icon { --mdc-icon-size: 15px; }
  .help { grid-column: 1 / -1; font-size: 12.5px; color: var(--e3-muted); background: color-mix(in srgb, var(--e3-accent) 8%, transparent);
    border-radius: 8px; padding: 6px 10px; margin: 2px 0 4px; }
  .chip {
    display: inline-block; border-radius: 999px; padding: 1px 8px; font-size: 11.5px; font-weight: 500; white-space: nowrap;
    background: var(--e3-divider); color: var(--primary-text-color);
  }
  .chip.ok { background: color-mix(in srgb, var(--e3-ok) 16%, transparent); color: var(--e3-ok); }
  .chip.warn { background: color-mix(in srgb, var(--e3-warn) 22%, transparent); color: color-mix(in srgb, var(--e3-warn) 55%, var(--primary-text-color)); }
  .chip.error { background: color-mix(in srgb, var(--e3-error) 15%, transparent); color: var(--e3-error); }
  .chip.info { background: color-mix(in srgb, var(--e3-accent) 15%, transparent); color: var(--e3-accent); }
  .bars { display: inline-flex; align-items: flex-end; gap: 1px; height: 12px; }
  .bars span { width: 3px; border-radius: 1px; background: var(--e3-divider); }
  .bars span.on { background: var(--e3-muted); }
  .empty { color: var(--e3-muted); padding: 16px 4px; }
  .notice {
    background: color-mix(in srgb, var(--e3-warn) 10%, var(--e3-card)); border-left: 4px solid var(--e3-warn);
    padding: 10px 14px; border-radius: 8px; font-size: 14px; line-height: 1.45;
  }

  /* --- Seitenfenster --- */
  .overlay { position: fixed; inset: 0; background: rgba(0, 0, 0, 0.35); z-index: 5; animation: fade .15s; }
  .drawer {
    position: fixed; top: 0; right: 0; bottom: 0; width: min(540px, 100%); z-index: 6;
    background: var(--e3-card); display: flex; flex-direction: column;
    box-shadow: -4px 0 24px rgba(0, 0, 0, 0.25); animation: slide .2s ease-out;
  }
  @keyframes slide { from { transform: translateX(24px); opacity: .6; } to { transform: none; opacity: 1; } }
  @keyframes fade { from { opacity: 0; } to { opacity: 1; } }
  .drawer header { padding: 18px 18px 14px; display: flex; gap: 14px; align-items: flex-start; }
  .drawer header .ic { width: 46px; height: 46px; }
  .drawer header .ic ha-icon { --mdc-icon-size: 24px; }
  .drawer header .t { flex: 1; min-width: 0; }
  .drawer header .t .n { font-size: 19px; font-weight: 600; }
  .drawer header .t .tags { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 6px; }
  .drawer header .t .meta { color: var(--e3-muted); font-size: 12px; margin-top: 8px; }
  .close {
    background: none; border: 0; font-size: 18px; cursor: pointer; color: var(--e3-muted);
    width: 34px; height: 34px; border-radius: 50%;
  }
  .close:hover { background: color-mix(in srgb, var(--e3-divider) 60%, transparent); color: var(--primary-text-color); }
  /* Zurück-Knopf des Seitenfensters: nur auf schmalen Bildschirmen (siehe @media unten). */
  .back { display: none; }
  .radio .rename {
    background: none; border: 0; cursor: pointer; color: var(--e3-muted); flex: none;
    width: 30px; height: 30px; border-radius: 50%; display: inline-flex; align-items: center; justify-content: center;
  }
  .radio .rename ha-icon { --mdc-icon-size: 18px; }
  .radio .rename:hover:not(:disabled) { background: color-mix(in srgb, var(--e3-divider) 60%, transparent); color: var(--primary-text-color); }
  .radio .rename:disabled { opacity: 0.45; cursor: default; }
  .radio .rename-input {
    flex: 1; min-width: 0; font: inherit; font-weight: 600; padding: 4px 8px; border-radius: 8px;
    border: 1px solid var(--e3-accent); background: var(--e3-card); color: var(--primary-text-color);
  }
  .pair-radio {
    font: inherit; font-size: 14px; padding: 6px 8px; border-radius: 8px; max-width: 12em;
    border: 1px solid var(--e3-divider); background: var(--e3-card); color: var(--primary-text-color);
  }
  .tabs {
    display: flex; gap: 4px; margin: 0 18px 4px; padding: 4px; border-radius: 12px;
    background: color-mix(in srgb, var(--e3-divider) 45%, transparent);
  }
  .tabs button {
    flex: 1; background: none; border: 0; padding: 8px 10px; cursor: pointer; border-radius: 9px;
    color: var(--e3-muted); font: inherit; font-size: 14px; font-weight: 500; transition: background .15s, color .15s;
  }
  .tabs button.active { background: var(--e3-card); color: var(--primary-text-color); box-shadow: 0 1px 3px rgba(0, 0, 0, .12); }
  .body { overflow-y: auto; padding: 14px 18px 18px; flex: 1; display: flex; flex-direction: column; gap: 16px; }
  .row { display: flex; align-items: center; gap: 8px; padding: 10px 4px; border-bottom: 1px solid var(--e3-divider); flex-wrap: wrap; }
  .row:last-child { border-bottom: 0; }
  .row .grow { flex: 1; min-width: 120px; font-weight: 500; }
  .row .hint { flex-basis: 100%; color: var(--e3-muted); font-size: 12px; }
  .add { display: flex; gap: 8px; align-items: center; flex-wrap: wrap; }
  select, input {
    font: inherit; padding: 7px 10px; border-radius: 8px; border: 1px solid var(--e3-divider);
    background: var(--e3-card); color: var(--primary-text-color);
  }
  select:focus, input:focus { outline: 2px solid color-mix(in srgb, var(--e3-accent) 45%, transparent); outline-offset: 0; }
  input:invalid { border-color: var(--e3-error); }
  input.changed, select.changed { border-color: var(--e3-accent); border-width: 2px; }
  fieldset { border: 1px solid var(--e3-divider); border-radius: 12px; padding: 8px 14px 14px; margin: 0; }
  legend { padding: 0 6px; font-weight: 600; }
  .cfg { display: grid; grid-template-columns: 1fr auto; gap: 4px 8px; align-items: center; padding: 8px 0; border-bottom: 1px solid var(--e3-divider); }
  .cfg .label { font-size: 14px; }
  .cfg .meta { grid-column: 1 / -1; display: flex; gap: 6px; flex-wrap: wrap; font-size: 12px; color: var(--e3-muted); align-items: center; }
  .cfg .ctl { display: flex; align-items: center; gap: 6px; }
  .cfg input { width: 96px; text-align: right; }
  .sub { color: var(--e3-muted); font-size: 13px; }
  .setfoot { display: flex; justify-content: flex-end; gap: 8px; margin-top: 12px; align-items: center; flex-wrap: wrap; }
  .confirm { border: 1px solid var(--e3-warn); border-radius: 10px; padding: 10px 12px; margin-top: 12px; font-size: 14px; }
  .confirm ul { margin: 6px 0; padding-left: 20px; }
  .wp-day { display: flex; gap: 10px; align-items: center; padding: 7px 0; border-bottom: 1px solid var(--e3-divider); font-size: 14px; }
  .wp-day .wp-name { width: 92px; font-weight: 500; }
  .wp-days { display: flex; flex-wrap: wrap; gap: 4px 12px; align-items: center; padding: 4px 0; }
  .wp-check { display: inline-flex; align-items: center; gap: 4px; font-size: 14px; cursor: pointer; }
  .wp-area { padding: 6px 0; border-bottom: 1px solid var(--e3-divider); }
  .wp-area:last-of-type { border-bottom: 0; }
  .wp-area-all { gap: 6px; }
  .wp-area .wp-days { padding-left: 24px; }
  .wp-point { display: flex; gap: 10px; align-items: center; padding: 5px 0; border-bottom: 1px solid var(--e3-divider); flex-wrap: wrap; }
  .wp-point .ctl { display: flex; align-items: center; gap: 6px; }
  .wp-point input[type=number] { width: 80px; text-align: right; }
  .wp-point input[type=text] { width: 68px; text-align: center; }
  /* --- Virtuelle Geräte --- */
  .vform {
    border: 1px solid var(--e3-accent); border-radius: 12px; padding: 12px 14px;
    display: flex; flex-direction: column; gap: 10px;
  }
  .vform .vtitle { font-weight: 600; }
  .vform .setfoot { margin-top: 0; }
  .vfields { display: grid; gap: 10px 16px; grid-template-columns: repeat(auto-fill, minmax(240px, 1fr)); align-items: start; }
  .vfield { display: flex; flex-direction: column; gap: 4px; min-width: 0; }
  .vfield > label, .vfield > .vlabel { font-size: 13px; font-weight: 500; color: var(--e3-muted); }
  .vfield .wp-days { padding: 6px 0; }
  .source-input { width: 100%; min-width: 0; }
  .source-hint { min-height: 16px; font-size: 12px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
  .notice.bad { border-left-color: var(--e3-error); background: color-mix(in srgb, var(--e3-error) 8%, var(--e3-card)); }
  .vsrc { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
  .vsrc .grow { flex: 1; min-width: 160px; }
  .vsrc .source-edit { flex: 1; min-width: 200px; display: flex; flex-direction: column; gap: 4px; }
  .toast {
    position: fixed; left: 50%; bottom: 24px; transform: translateX(-50%); z-index: 10; max-width: 90%;
    background: var(--e3-card); color: var(--primary-text-color); border-radius: 10px; padding: 10px 16px;
    box-shadow: 0 4px 18px rgba(0, 0, 0, 0.3); border-left: 4px solid var(--e3-ok); animation: fade .15s;
  }
  .toast.error { border-left-color: var(--e3-error); }
  @media (max-width: 600px) {
    /* The drawer fills the screen: no overlay to tap, no Escape key. Keep the way back
       reachable: below the status bar, with a large back button on the left. */
    .drawer {
      padding-top: var(--safe-area-inset-top, env(safe-area-inset-top, 0px));
      padding-bottom: var(--safe-area-inset-bottom, env(safe-area-inset-bottom, 0px));
    }
    .drawer header { padding: 12px 12px 10px; gap: 10px; align-items: center; }
    .drawer header .ic { display: none; }
    .back {
      display: inline-flex; align-items: center; justify-content: center; flex: none;
      width: 44px; height: 44px; border-radius: 50%; border: 0; cursor: pointer;
      background: color-mix(in srgb, var(--e3-divider) 55%, transparent); color: var(--primary-text-color);
    }
    .back ha-icon { --mdc-icon-size: 24px; }
    .close { width: 44px; height: 44px; font-size: 20px; flex: none; }
    /* Reiter: nicht stauchen, sondern seitlich schieben. */
    .tabs {
      margin: 0 12px 4px; flex: none; overflow-x: auto; overscroll-behavior-x: contain;
      scrollbar-width: none; -webkit-overflow-scrolling: touch;
    }
    .tabs::-webkit-scrollbar { display: none; }
    .tabs button { flex: 1 0 auto; white-space: nowrap; padding: 10px 14px; }
    .body { padding: 12px 12px 18px; overscroll-behavior: contain; }
    main { padding: 12px 8px 24px; }
    .grid { grid-template-columns: 1fr; }
    .hub { padding: 14px; }
    .stats { grid-template-columns: 1fr 1fr; }
  }
  @media (prefers-reduced-motion: reduce) {
    .card, .drawer, .overlay, .toast, .meter > span { transition: none; animation: none; }
    .card:hover { transform: none; }
  }
`;

// --- Hilfsfunktionen -------------------------------------------------------

/** DOM-Knoten bauen; Texte immer als Textknoten (kein innerHTML). */
function h(tag, attrs, ...children) {
  const el = document.createElement(tag);
  for (const [key, value] of Object.entries(attrs || {})) {
    if (value === null || value === undefined || value === false) continue;
    if (key.startsWith("on") && typeof value === "function") el.addEventListener(key.slice(2), value);
    else if (key === "class") el.className = value;
    else if (key === "style") el.style.cssText = value;
    else if (key in el && typeof value !== "string") el[key] = value;
    else el.setAttribute(key, value === true ? "" : String(value));
  }
  for (const child of children.flat(Infinity)) {
    if (child === null || child === undefined || child === false) continue;
    el.append(child instanceof Node ? child : document.createTextNode(String(child)));
  }
  return el;
}

function num(value, digits = 1) {
  if (value === null || value === undefined) return "–";
  return Number(value).toLocaleString(numberLocale(), { minimumFractionDigits: digits, maximumFractionDigits: digits });
}

// The devices' display reads "On" for the highest target (valve fully open) and, on most
// of them, "Off" for the lowest. An option of the integration turns that on for the page.
const ON_TEMPERATURE = 30.5;
const OFF_TEMPERATURE = 4.5;

function targetText(value, onOff) {
  if (onOff && value === ON_TEMPERATURE) return "On";
  if (onOff && value === OFF_TEMPERATURE) return "Off";
  return `${num(value)} °C`;
}

// Devices of different rooms often carry the same name (#7, discussion #12).
function nameWithArea(ref) {
  return ref.area ? `${ref.name} · ${ref.area}` : ref.name;
}

function plainNum(value) {
  return Number(value).toLocaleString(numberLocale(), { maximumFractionDigits: 2 });
}

function ago(ts) {
  if (!ts) return t("nie gemeldet");
  const s = Math.max(0, Math.round(Date.now() / 1000 - ts));
  if (s < 10) return t("gerade eben");
  if (s < 60) return t("vor {n} s", { n: s });
  if (s < 3600) return t("vor {n} min", { n: Math.floor(s / 60) });
  if (s < 86400) return t("vor {n} h", { n: Math.floor(s / 3600) });
  const d = Math.floor(s / 86400);
  return d === 1 ? t("vor 1 Tag") : t("vor {n} Tagen", { n: d });
}

function rssiBars(rssi) {
  const level = rssi === null || rssi === undefined ? 0 : rssi >= -60 ? 4 : rssi >= -70 ? 3 : rssi >= -80 ? 2 : rssi >= -90 ? 1 : 0;
  return h("span", { class: "bars", title: rssi === null || rssi === undefined ? t("kein Empfang bekannt") : `${num(rssi)} dBm` },
    [1, 2, 3, 4].map((i) => h("span", { class: i <= level ? "on" : "", style: `height:${i * 3}px` })));
}

/** Weakest usable reception at the best module (dBm). */
export const WEAK_RSSI = -85;
/** Another module this much better than the assigned one: worth switching. */
export const BETTER_DB = 6;

/** Reception of a device over all modules: best module and value, the assigned one, the
 * verdict ("none" not heard, "weak", "better" another module clearly better, "good"). */
export function reception(radios, dev) {
  const rssi = (dev.state && dev.state.rssi_by_radio) || {};
  const heard = radios.filter((r) => rssi[r.id] !== undefined && rssi[r.id] !== null);
  if (!heard.length) {
    const single = dev.state && dev.state.rssi;
    if (radios.length <= 1 && single !== null && single !== undefined) {
      return { best: radios.length ? radios[0].id : "", value: single, verdict: single < WEAK_RSSI ? "weak" : "good" };
    }
    return { best: null, value: null, verdict: "none" };
  }
  const best = heard.reduce((a, b) => (rssi[b.id] > rssi[a.id] ? b : a));
  const value = rssi[best.id];
  const assigned = rssi[dev.radio];
  if (value < WEAK_RSSI) return { best: best.id, value, verdict: "weak" };
  if (radios.length > 1 && best.id !== dev.radio && (assigned === undefined || assigned === null || value - assigned >= BETTER_DB)) {
    return { best: best.id, value, verdict: "better" };
  }
  return { best: best.id, value, verdict: "good" };
}

function isMulti(entry) {
  return !!(entry && entry.hub && entry.hub.radios && entry.hub.radios.length > 1);
}

/** Name eines Funkmoduls zur Anzeige: nur der unveränderte Name des Hauptmoduls wird übersetzt. */
function radioLabel(radio) {
  return radio.name === MAIN_RADIO_NAME ? t(MAIN_RADIO_NAME) : radio.name;
}

function radioName(entry, id) {
  const radio = entry.hub.radios.find((r) => r.id === id);
  return radioLabel(radio || entry.hub.radios[0]);
}

/** Wochentag zur Anzeige; der Wert selbst (deutscher Name) geht unverändert an den Server. */
function dayLabel(day) {
  return t(day);
}

function daysLabel(days) {
  return days.map(dayLabel).join(", ");
}

/** Gerätetyp nach Schlüssel; der deutsche type_name des Servers wird nicht angezeigt. */
function typeName(dev) {
  const base = TYPE_NAMES[dev.type];
  if (!base) return t("Unbekannt");
  // Der Server fasst Thermostat und Thermostat+ unter einem Schlüssel zusammen; das „+“
  // steht nur im Namen.
  if (dev.type === "heating_thermostat" && typeof dev.type_name === "string" && dev.type_name.endsWith("+")) {
    return t(TYPE_NAMES.heating_thermostat_plus);
  }
  return t(base);
}

function setTitle(set) {
  return SET_TITLES[set.kind] ? t(SET_TITLES[set.kind]) : set.title;
}

function configLabel(item) {
  return CONFIG_LABELS[item.key] ? t(CONFIG_LABELS[item.key]) : item.label;
}

function optionLabel(item, opt) {
  if (item.key === "entkalkung_tag" && DAY_KEYS[opt.label]) return t(DAY_KEYS[opt.label]);
  if (item.key === "anzeige" && DISPLAY_KEYS[opt.label]) return t(DISPLAY_KEYS[opt.label]);
  return opt.label;
}

/** Zustand für Farbe und Akzent der Karte: heat · open · alert · off · idle. */
function cardTone(dev) {
  const st = dev.state;
  // A virtual device has no battery and no radio error of its own.
  if (st.command_failed || st.config_failed.length || (!dev.virtual && (st.rf_error || st.battery_low))) return "alert";
  if (dev.type === "shutter_contact") return st.window_open ? "open" : "idle";
  if (st.hvac === "off") return "off";
  if (dev.type === "heating_thermostat" && st.valve > 0) return "heat";
  return "idle";
}

/** Entities a virtual device can be fed from: binary sensors for a window contact,
 * temperature sensors for a wall thermostat. Sorted by name; `exclude` = entity ids
 * of this integration's own virtual devices (a circular source). */
function sourceOptions(hass, kind, exclude) {
  const states = (hass && hass.states) || {};
  const result = [];
  for (const [id, state] of Object.entries(states)) {
    if (exclude.has(id)) continue;
    const attrs = (state && state.attributes) || {};
    if (kind === "window") {
      if (!id.startsWith("binary_sensor.")) continue;
    } else {
      if (!id.startsWith("sensor.")) continue;
      const unit = attrs.unit_of_measurement;
      if (attrs.device_class !== "temperature" && unit !== "°C" && unit !== "°F" && unit !== "K") continue;
    }
    result.push({ id, name: attrs.friendly_name || id });
  }
  return result.sort((a, b) => a.name.localeCompare(b.name, LANG) || a.id.localeCompare(b.id));
}

function entityName(hass, id) {
  const state = hass && hass.states && hass.states[id];
  return (state && state.attributes && state.attributes.friendly_name) || "";
}

function chip(text, kind = "") {
  return h("span", { class: `chip ${kind}` }, text);
}

function icon(name) {
  return h("ha-icon", { icon: name });
}

function sameValue(a, b) {
  if (typeof a === "number" || typeof b === "number") return Number(a) === Number(b);
  return String(a) === String(b);
}

function effective(item) {
  return item.pending === null || item.pending === undefined ? item.value : item.pending;
}

function formatConfig(item, value) {
  if (value === null || value === undefined) return "–";
  if (item.type === "select") {
    const opt = item.options.find((o) => sameValue(o.value, value));
    return opt ? optionLabel(item, opt) : String(value);
  }
  return `${plainNum(value)}${item.unit ? " " + item.unit : ""}`;
}

// --- Element ---------------------------------------------------------------

class Eq3MaxPanel extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._data = null;
    this._error = null;
    this._selected = null; // {entryId, serial}
    this._tab = "links";
    this._drafts = {}; // "serial:kind" -> {key: value}
    this._confirm = null; // "serial:kind"
    this._busy = new Set();
    this._pairRadio = {}; // entry_id -> Funkmodul fürs Anlernen ("*" = alle)
    this._queueOpen = new Set(); // entry_ids, deren Warteschlange aufgeklappt ist
    this._rfOpen = new Set(); // entry_ids, deren Empfangsübersicht aufgeklappt ist
    this._balancing = {}; // entry_id -> Antwort von eq3_max/balancing (#30)
    this._balConfirm = null; // "entry_id|room" mit offener Rückfrage „Übernehmen“
    const view = panelView(typeof location !== "undefined" ? location.search : "");
    this._view = view.view; // "devices" | "balancing"
    this._balRoom = view.room; // gewählter Raum im Reiter „Abgleich“
    this._balMod = null; // Grafikmodul eq3-max-balancing.js, sobald geladen
    this._balGraphics = new Map(); // entry_id -> <eq3-max-balancing-graphic>, bleibt zwischen Renders erhalten
    this._renaming = null; // {entry_id, radio, value}: Funkmodul, dessen Name gerade bearbeitet wird
    this._pairingUntil = {}; // entry_id -> ms
    this._toast = null;
    this._narrow = false;
    this._wpDrafts = {}; // serial -> {days, points, targets}
    this._creating = null; // {entry_id, kind, name, source}: Formular „Virtuelles Gerät anlegen“
    this._sourceEdit = null; // {serial, value}: Quelle eines virtuellen Geräts, die gerade geändert wird
    // Reihenfolge je Benutzer (Home Assistant speichert sie, gilt auf allen Geräten):
    // {areas: {entry_id: [Bereich]}, devices: {entry_id: {Bereich: [Seriennummer]}}}
    this._layout = { areas: {}, devices: {} };
    this._arrange = false;
    // Eingeklappte Bereiche je Browser ("entry_id|Bereich"): am Handy zu, am Rechner offen.
    this._collapsed = new Set();
    try {
      this._collapsed = new Set(JSON.parse(window.localStorage.getItem(COLLAPSED_KEY) || "[]"));
    } catch (err) { /* kein Speicher: alles offen */ }
  }

  set hass(hass) {
    const first = !this._hass;
    this._hass = hass;
    const language = (hass && ((hass.locale && hass.locale.language) || hass.language)) || "";
    const code = String(language).toLowerCase();
    const lang = code.startsWith("de") ? "de" : code.startsWith("nl") ? "nl" : "en";
    const langChanged = lang !== LANG;
    LANG = lang;
    if (langChanged || this._exceptionsLang !== language) {
      // Fehlertexte des Servers für die neue Sprache neu laden.
      this._exceptionsLang = language;
      this._exceptionsPromise = null;
      this._exceptionsReady = false;
      this._localize = null;
    }
    const menu = this.shadowRoot.querySelector("ha-menu-button");
    if (menu) menu.hass = hass;
    if (first && this.isConnected) this._start();
    // A symbol or device class changed in Home Assistant shows right away.
    const iconSig = iconSignature(hass, this._data);
    const iconsChanged = iconSig !== this._iconSig;
    this._iconSig = iconSig;
    if ((langChanged || (iconsChanged && !first)) && this.isConnected) this._requestRender();
  }

  // --- Fehlertexte des Servers (translation_key -> Text in der Benutzersprache) ---

  _loadExceptions() {
    const hass = this._hass;
    if (!this._exceptionsPromise) {
      const load = hass && typeof hass.loadBackendTranslation === "function"
        ? Promise.resolve().then(() => hass.loadBackendTranslation("exceptions", "eq3_max"))
        : Promise.resolve(null);
      const promise = load
        .then((localize) => {
          if (promise !== this._exceptionsPromise) return;
          if (typeof localize === "function") this._localize = localize;
        })
        .catch(() => {})
        .then(() => {
          if (promise === this._exceptionsPromise) this._exceptionsReady = true;
        });
      this._exceptionsPromise = promise;
    }
    return this._exceptionsPromise;
  }

  /** Übersetzter Fehlertext oder "" (noch nicht geladen, unbekannt, kein localize). */
  _localizeException(key, placeholders) {
    if (!key || !this._exceptionsReady) return "";
    const params = { ...(placeholders || {}) };
    // Wochentag: eigener Platzhalter je Sprache, die Seite nimmt den der Benutzersprache.
    if (params.day_de || params.day_en) {
      // Der Server schickt nur Deutsch und Englisch; der deutsche Name ist der Schlüssel von t().
      params.day = LANG === "en" ? (params.day_en || params.day_de)
        : LANG === "nl" && params.day_de ? t(params.day_de).toLowerCase()
          : (params.day_de || params.day_en);
    }
    const id = `component.eq3_max.exceptions.${key}.message`;
    for (const fn of [this._hass && this._hass.localize, this._localize]) {
      if (typeof fn !== "function") continue;
      try {
        const text = fn(id, params);
        if (text) return text;
      } catch (_err) { /* nächste Quelle */ }
    }
    return "";
  }

  /** Fehler einer WebSocket-Antwort als Text in der Benutzersprache. */
  async _errorText(err) {
    const fallback = (err && err.message) || String(err);
    const key = err && err.translation_key;
    if (!key || (err.translation_domain && err.translation_domain !== "eq3_max")) return fallback;
    await this._loadExceptions();
    return this._localizeException(key, err.translation_placeholders) || fallback;
  }

  /** Dasselbe beim Rendern (synchron): solange die Texte laden, erst der Ersatztext. */
  _exceptionText(key, placeholders, fallback) {
    if (!key) return fallback;
    if (!this._exceptionsReady) {
      const promise = this._loadExceptions();
      if (!this._exceptionsWaiting) {
        this._exceptionsWaiting = true;
        promise.then(() => {
          this._exceptionsWaiting = false;
          this._requestRender();
        });
      }
      return fallback;
    }
    return this._localizeException(key, placeholders) || fallback;
  }

  get hass() {
    return this._hass;
  }

  set narrow(value) {
    const changed = this._narrow !== !!value;
    this._narrow = !!value;
    if (changed) this._render();
  }

  set panel(value) {
    this._panel = value;
  }

  /** Inside the dashboard card (eq3-max-panel-card): without the page's own toolbar (menu
   *  button and title would be there twice), otherwise the same. */
  set embedded(value) {
    const changed = this._embedded !== !!value;
    this._embedded = !!value;
    this.toggleAttribute("embedded", this._embedded);
    if (changed) this._render();
  }

  get embedded() {
    return !!this._embedded;
  }

  connectedCallback() {
    // HA keeps the page element between visits: a link from the balancing card must still pick the tab.
    this._onLocation = () => this._syncFromUrl();
    window.addEventListener("location-changed", this._onLocation);
    this._syncFromUrl();
    if (this._hass) this._start();
    this._timer = window.setInterval(() => this._tick(), 1000);
    this._render();
  }

  disconnectedCallback() {
    if (this._onLocation) window.removeEventListener("location-changed", this._onLocation);
    this._onLocation = null;
    window.clearInterval(this._timer);
    this._removeEscape();
    if (this._onPopState) window.removeEventListener("popstate", this._onPopState);
    this._onPopState = null;
    this._backEntry = false;
    this._stop();
  }

  async _start() {
    if (this._started) return;
    this._started = true;
    // Generation: a _stop() while awaiting the subscription makes this start stale.
    const gen = (this._gen = (this._gen || 0) + 1);
    const connection = this._hass.connection;
    let unsub = null;
    try {
      unsub = await connection.subscribeMessage(() => this._load(), { type: "eq3_max/subscribe" });
    } catch (err) {
      this._error = await this._errorText(err);
    }
    if (gen !== this._gen || !this._started) {
      if (unsub) unsub().catch(() => {});
      return;
    }
    this._unsub = unsub;
    this._loadLayout(connection);
    this._onReady = () => this._load();
    this._readyConnection = connection;
    connection.addEventListener("ready", this._onReady);
    await this._load();
  }

  _stop() {
    this._gen = (this._gen || 0) + 1;
    if (this._unsub) {
      this._unsub().catch(() => {});
      this._unsub = null;
    }
    if (this._onReady && this._readyConnection) {
      this._readyConnection.removeEventListener("ready", this._onReady);
    }
    this._onReady = null;
    this._readyConnection = null;
    this._started = false;
  }

  async _load() {
    // Only the newest request counts: an older, slower answer must not win.
    const seq = (this._loadSeq = (this._loadSeq || 0) + 1);
    let data;
    let error = null;
    try {
      data = await this._hass.connection.sendMessagePromise({ type: "eq3_max/overview" });
    } catch (err) {
      error = await this._errorText(err);
    }
    if (seq !== this._loadSeq) return;
    if (error) {
      this._error = error;
    } else {
      this._data = data;
      this._iconSig = iconSignature(this._hass, data);
      this._error = null;
      for (const entry of data.entries) {
        if (!entry.hub) continue;
        const remaining = entry.hub.pairing_remaining;
        this._pairingUntil[entry.entry_id] = remaining > 0 ? Date.now() + remaining * 1000 : 0;
      }
    }
    this._requestRender();
    if (data) this._loadBalancing(data, seq);
  }

  /** Abgleich je geladenem Eintrag (#30); ohne Antwort bleibt der Abschnitt weg. */
  async _loadBalancing(data, seq) {
    const next = {};
    for (const entry of data.entries) {
      if (!entry.loaded) continue;
      try {
        const result = await this._hass.connection.sendMessagePromise({ type: "eq3_max/balancing", entry_id: entry.entry_id });
        if (result && result.mode) next[entry.entry_id] = result;
      } catch (err) { /* ältere Integration oder nicht geladen: kein Abschnitt */ }
    }
    if (seq !== this._loadSeq) return;
    this._balancing = next;
    if (panelTabs(next).length && !this._balMod && !this._balModLoading) {
      this._balModLoading = true;
      import(balancingModuleUrl(import.meta.url))
        .then((mod) => { this._balMod = mod; this._requestRender(); })
        .catch((err) => { this._balModLoading = false; console.error("eq3_max: balancing module not loaded", err); });
    }
    this._requestRender();
  }

  async _call(busyKey, message, success) {
    this._busy.add(busyKey);
    this._render();
    try {
      const result = await this._hass.connection.sendMessagePromise(message);
      if (success) this._showToast(typeof success === "function" ? success(result) : success);
      return result;
    } catch (err) {
      this._showToast(await this._errorText(err), true);
      return undefined;
    } finally {
      this._busy.delete(busyKey);
      await this._load();
    }
  }

  _showToast(text, error = false) {
    this._toast = { text, error };
    window.clearTimeout(this._toastTimer);
    this._toastTimer = window.setTimeout(() => {
      this._toast = null;
      this._requestRender();
    }, error ? 8000 : 4000);
    this._requestRender();
  }

  /** Is the user typing in a form field of the drawer? Then pushes wait. */
  _editing() {
    const el = this.shadowRoot.activeElement;
    return !!(el && (el.tagName === "INPUT" || el.tagName === "SELECT") && el.closest(".drawer, .radio, .vform"));
  }

  /** Render for background changes (push, toast): not while typing, then shortly after. */
  _requestRender() {
    if (!this._editing()) {
      this._render();
      return;
    }
    if (this._deferred) return;
    this._deferred = true;
    const retry = () => {
      // Short delay: a click on a button that blurred the field must land first.
      window.setTimeout(() => {
        if (this._editing()) {
          this.shadowRoot.addEventListener("focusout", retry, { once: true });
          return;
        }
        this._deferred = false;
        this._render();
      }, 300);
    };
    this.shadowRoot.addEventListener("focusout", retry, { once: true });
  }

  _tick() {
    for (const el of this.shadowRoot.querySelectorAll("[data-ago]")) el.textContent = ago(Number(el.dataset.ago));
    let ended = false;
    for (const [entryId, until] of Object.entries(this._pairingUntil)) {
      if (!until) continue;
      const left = Math.max(0, Math.round((until - Date.now()) / 1000));
      if (left === 0) {
        // Countdown over: render once, then the entry is 0 and stays quiet.
        this._pairingUntil[entryId] = 0;
        ended = true;
        continue;
      }
      const el = this.shadowRoot.querySelector(`[data-pairing="${CSS.escape(entryId)}"]`);
      if (el) el.textContent = t("Anlernen läuft … {n} s", { n: left });
    }
    if (ended) this._requestRender();
  }

  /** Auswahl des Moduls fürs Anlernen; während des Anlernens das gewählte anzeigen. */
  _pairRadioSelect(entry, locked) {
    const hub = entry.hub;
    if (hub.pairing_remaining > 0) {
      this._pairRadio[entry.entry_id] = hub.pairing_radio === null || hub.pairing_radio === undefined ? "*" : hub.pairing_radio;
    }
    const current = this._pairRadio[entry.entry_id] || "*";
    const select = h("select", {
      class: "pair-radio", "aria-label": t("Funkmodul fürs Anlernen"), title: t("Funkmodul fürs Anlernen"),
      disabled: locked, "data-focus": `pairradio:${entry.entry_id}`,
    },
    h("option", { value: "*" }, t("alle Funkmodule")),
    hub.radios.map((radio) => h("option", { value: radio.id }, radioLabel(radio))));
    select.value = current;
    select.addEventListener("change", () => { this._pairRadio[entry.entry_id] = select.value; this._render(); });
    return select;
  }

  /** Name der Modul-Kachel mit Stift; im Bearbeiten Eingabefeld, Speichern, Abbrechen. */
  _radioName(entry, radio) {
    const editing = this._renaming && this._renaming.entry_id === entry.entry_id && this._renaming.radio === radio.id;
    const busyKey = `rename:${entry.entry_id}:${radio.id}`;
    if (!editing) {
      return [
        h("span", { class: "name" }, radioLabel(radio)),
        h("button", {
          class: "rename", title: t("Funkmodul umbenennen"), "aria-label": t("Funkmodul umbenennen"),
          disabled: this._busy.has(busyKey),
          onclick: () => {
            this._renaming = { entry_id: entry.entry_id, radio: radio.id, value: radioLabel(radio) };
            this._render();
            const input = this.shadowRoot.querySelector(".rename-input");
            if (input) { input.focus(); input.select(); }
          },
        }, icon("mdi:pencil")),
      ];
    }
    const cancel = () => { this._renaming = null; this._render(); };
    const save = async () => {
      const name = (this._renaming.value || "").trim();
      if (name === radioLabel(radio)) { cancel(); return; }
      this._renaming = null;
      await this._call(busyKey, { type: "eq3_max/rename_radio", entry_id: entry.entry_id, radio: radio.id, name },
        t("Funkmodul heißt jetzt „{name}“ – die Integration lädt neu.", { name }));
    };
    const input = h("input", {
      class: "rename-input", type: "text", maxlength: "40", value: this._renaming.value,
      "aria-label": t("Name des Funkmoduls"), "data-focus": `rename:${entry.entry_id}:${radio.id}`,
    });
    input.value = this._renaming.value;
    input.addEventListener("input", () => { if (this._renaming) this._renaming.value = input.value; });
    input.addEventListener("keydown", (ev) => {
      if (ev.key === "Enter") { ev.preventDefault(); save(); }
      if (ev.key === "Escape") { ev.preventDefault(); cancel(); }
    });
    return [
      input,
      h("button", { class: "rename", title: t("Speichern"), "aria-label": t("Speichern"), onclick: save }, icon("mdi:check")),
      h("button", { class: "rename", title: t("Abbrechen"), "aria-label": t("Abbrechen"), onclick: cancel }, icon("mdi:close")),
    ];
  }

  _pairRadioConnected(entry) {
    const choice = this._pairRadio[entry.entry_id] || "*";
    if (choice === "*") return entry.hub.any_connected;
    const radio = entry.hub.radios.find((r) => r.id === choice);
    return !!(radio && radio.connected);
  }

  // --- Lookup ---

  _device(entryId, serial) {
    const entry = this._data && this._data.entries.find((e) => e.entry_id === entryId);
    return entry ? entry.devices.find((d) => d.serial === serial) : undefined;
  }

  // --- Rendering ---

  _render() {
    const root = this.shadowRoot;
    const active = root.activeElement;
    const focusKey = active && active.dataset ? active.dataset.focus : undefined;
    const caret = active && active.tagName === "INPUT" && typeof active.selectionStart === "number"
      ? [active.selectionStart, active.selectionEnd] : null;
    const scroll = root.querySelector(".body");
    const tabChanged = this._renderedTab !== this._tab;
    const scrollTop = scroll && !tabChanged ? scroll.scrollTop : 0;
    const tabBar = root.querySelector(".tabs");
    const tabScroll = tabBar ? tabBar.scrollLeft : 0;

    const nodes = [
      h("style", {}, STYLE),
      this._embedded ? null : this._renderToolbar(),
      h("main", {}, this._renderMain()),
      this._renderDrawer(),
      this._toast ? h("div", { class: `toast ${this._toast.error ? "error" : ""}`, role: "status" }, this._toast.text) : null,
    ];
    root.replaceChildren(...nodes.flat(Infinity).filter((node) => node));

    const body = root.querySelector(".body");
    if (body) body.scrollTop = scrollTop;
    // The tab bar scrolls sideways on narrow screens: keep its position, and bring a
    // newly chosen tab into view.
    const newTabBar = root.querySelector(".tabs");
    if (newTabBar) {
      newTabBar.scrollLeft = tabScroll;
      const activeTab = newTabBar.querySelector("button.active");
      if (tabChanged && activeTab && typeof activeTab.scrollIntoView === "function") {
        activeTab.scrollIntoView({ block: "nearest", inline: "center" });
      }
    }
    this._renderedTab = this._selected ? this._tab : null;
    if (focusKey) {
      const el = root.querySelector(`[data-focus="${CSS.escape(focusKey)}"]`);
      if (el) {
        el.focus();
        if (caret && typeof el.setSelectionRange === "function") {
          try { el.setSelectionRange(caret[0], caret[1]); } catch (_err) { /* not a text field */ }
        }
      }
    }
  }

  _renderToolbar() {
    let menu = null;
    if (customElements.get("ha-menu-button")) {
      // Hides itself when the sidebar is docked.
      menu = h("ha-menu-button", {});
      menu.hass = this._hass;
      menu.narrow = this._narrow;
    } else if (this._narrow) {
      menu = h("button", {
        class: "menu-btn",
        title: t("Menü"),
        "aria-label": t("Menü"),
        onclick: () => this.dispatchEvent(new Event("hass-toggle-menu", { bubbles: true, composed: true })),
      }, "☰");
    }
    return h("div", { class: "toolbar" }, menu, h("span", {}, "eQ-3 MAX!"));
  }

  _renderMain() {
    if (this._error && !this._data) return h("div", { class: "notice" }, t("Fehler: {error}", { error: this._error }));
    if (!this._data) return h("div", { class: "empty" }, t("Lade …"));
    if (!this._data.entries.length) return h("div", { class: "empty" }, t("Keine eQ-3-MAX!-Integration eingerichtet."));
    const tabs = panelTabs(this._balancing);
    const view = tabs.length ? this._view : "devices";
    const bar = tabs.length ? h("div", { class: "views", role: "tablist" }, tabs.map((key) => h("button", {
      type: "button", role: "tab", class: view === key ? "active" : "", "aria-selected": view === key ? "true" : "false",
      onclick: () => this._setView(key),
    }, t(key === "devices" ? "Geräte" : "Abgleich")))) : null;
    const content = view === "balancing"
      ? this._data.entries.map((entry) => this._renderBalancing(entry))
      : this._data.entries.map((entry) => this._renderEntry(entry));
    return [bar, content];
  }

  /** Called by HA with every navigation inside the page. */
  set route(route) {
    this._route = route;
    this._syncFromUrl();
  }

  get route() {
    return this._route;
  }

  /** ?tab=abgleich&room=… from the address; only on the page itself, not in the admin card. */
  _syncFromUrl() {
    if (this._embedded || typeof location === "undefined") return;
    const view = panelView(location.search);
    if (view.view !== "balancing") return;
    if (this._view === view.view && (!view.room || this._balRoom === view.room)) return;
    this._view = view.view;
    if (view.room) this._balRoom = view.room;
    this._balConfirm = null;
    this._render();
  }

  _setView(view) {
    this._view = view;
    if (!this._embedded && typeof history !== "undefined") {
      const url = new URL(location.href);
      if (view === "balancing") url.searchParams.set("tab", "abgleich");
      else { url.searchParams.delete("tab"); url.searchParams.delete("room"); }
      history.replaceState(history.state, "", url);
    }
    this._render();
  }

  async _loadLayout(connection) {
    try {
      const result = await connection.sendMessagePromise({ type: "frontend/get_user_data", key: LAYOUT_KEY });
      const value = result && result.value;
      if (value && typeof value === "object") {
        this._layout = { areas: value.areas || {}, devices: value.devices || {} };
        this._requestRender();
      }
    } catch (err) { /* ohne gespeicherte Reihenfolge gilt die alphabetische */ }
  }

  async _saveLayout() {
    try {
      await this._hass.connection.sendMessagePromise({ type: "frontend/set_user_data", key: LAYOUT_KEY, value: this._layout });
    } catch (err) {
      this._showToast(t("Reihenfolge konnte nicht gespeichert werden: {error}", { error: await this._errorText(err) }), true);
    }
  }

  _toggleCollapsed(key) {
    if (this._collapsed.has(key)) this._collapsed.delete(key); else this._collapsed.add(key);
    try {
      window.localStorage.setItem(COLLAPSED_KEY, JSON.stringify([...this._collapsed]));
    } catch (err) { /* gilt dann bis zum Neuladen */ }
    this._render();
  }

  _moveArea(entry, keys, key, dir) {
    this._layout.areas[entry.entry_id] = moveKey(keys, key, dir);
    this._render();
    this._saveLayout();
  }

  _moveDevice(entry, areaKey, serials, serial, dir) {
    const devices = this._layout.devices[entry.entry_id] || (this._layout.devices[entry.entry_id] = {});
    devices[areaKey] = moveKey(serials, serial, dir);
    this._render();
    this._saveLayout();
  }

  _resetLayout(entry) {
    delete this._layout.areas[entry.entry_id];
    delete this._layout.devices[entry.entry_id];
    this._render();
    this._saveLayout();
  }

  _hasLayout(entry) {
    return !!(this._layout.areas[entry.entry_id] || this._layout.devices[entry.entry_id]);
  }

  _renderArea(entry, key, group, keys) {
    const collapseKey = `${entry.entry_id}|${key}`;
    const collapsed = this._collapsed.has(collapseKey);
    const arrange = this._arrange;
    const deviceOrder = (this._layout.devices[entry.entry_id] || {})[key];
    const devices = applyOrder(group.devices, (dev) => dev.serial, deviceOrder);
    const serials = devices.map((dev) => dev.serial);
    const index = keys.indexOf(key);
    const mover = (label, iconName, disabled, onclick) => h("button", {
      class: "mv", type: "button", title: t(label), "aria-label": t(label), disabled,
      onclick: (ev) => { ev.stopPropagation(); onclick(); },
    }, icon(iconName));
    return [
      h("h2", { class: `area ${collapsed ? "closed" : ""}` },
        h("button", {
          class: "fold", type: "button", "aria-expanded": collapsed ? "false" : "true",
          title: t(collapsed ? "Bereich aufklappen" : "Bereich einklappen"),
          onclick: () => this._toggleCollapsed(collapseKey),
        }, icon(collapsed ? "mdi:chevron-right" : "mdi:chevron-down"), group.name,
          h("span", { class: "count" }, String(devices.length))),
        arrange ? h("span", { class: "mvs" },
          mover("nach oben", "mdi:arrow-up", index <= 0, () => this._moveArea(entry, keys, key, -1)),
          mover("nach unten", "mdi:arrow-down", index >= keys.length - 1, () => this._moveArea(entry, keys, key, +1))) : null),
      collapsed ? null : h("div", { class: "grid" }, devices.map((dev, i) => {
        const card = this._renderCard(entry, dev);
        if (!arrange) return card;
        return h("div", { class: "arr" }, card,
          h("div", { class: "mvs" },
            mover("nach vorn", this._narrow ? "mdi:arrow-up" : "mdi:arrow-left", i === 0, () => this._moveDevice(entry, key, serials, dev.serial, -1)),
            mover("nach hinten", this._narrow ? "mdi:arrow-down" : "mdi:arrow-right", i === devices.length - 1, () => this._moveDevice(entry, key, serials, dev.serial, +1))));
      })),
    ];
  }

  _renderEntry(entry) {
    if (!entry.loaded) {
      return h("section", { class: "entry" },
        h("div", { class: "notice" }, t("{title}: Integration nicht geladen (Zustand „{state}“).", { title: entry.title, state: entry.state })));
    }
    const groups = new Map();
    for (const dev of entry.devices) {
      const key = dev.area_id || "";
      if (!groups.has(key)) groups.set(key, { name: dev.area_name || t("Ohne Bereich"), devices: [] });
      groups.get(key).devices.push(dev);
    }
    // Default: by name, "no area" last; the user's own order goes first.
    const sorted = [...groups.entries()].sort(([ka, a], [kb, b]) => {
      if (!ka) return 1;
      if (!kb) return -1;
      return a.name.localeCompare(b.name, LANG);
    });
    const ordered = applyOrder(sorted, ([key]) => key, this._layout.areas[entry.entry_id]);
    const keys = ordered.map(([key]) => key);
    return h("section", { class: "entry" },
      this._renderHub(entry),
      entry.devices.length ? null : h("div", { class: "empty" }, t("Noch keine Geräte angelernt.")),
      entry.devices.length > 1 ? h("div", { class: "arrange" },
        this._arrange && this._hasLayout(entry)
          ? h("button", { class: "link", type: "button", onclick: () => this._resetLayout(entry) }, t("Reihenfolge zurücksetzen"))
          : null,
        h("button", {
          class: "link", type: "button", "aria-pressed": this._arrange ? "true" : "false",
          title: t("Reihenfolge der Bereiche und Geräte ändern"),
          onclick: () => { this._arrange = !this._arrange; this._render(); },
        }, icon(this._arrange ? "mdi:check" : "mdi:sort"), " ", t(this._arrange ? "Fertig" : "Anordnen"))) : null,
      ordered.map(([key, group]) => this._renderArea(entry, key, group, keys)),
    );
  }

  /* --- Abgleich (#30) --- */
  _renderBalancing(entry) {
    const data = this._balancing[entry.entry_id];
    if (!data || !data.mode || data.mode === "off" || !Array.isArray(data.rooms)) return null;
    const id = entry.entry_id;
    const rooms = data.rooms;
    const pick = rooms.find((r) => r.room === this._balRoom)
      || rooms.find((r) => r.suggested != null && r.blocked !== "excluded") || rooms[0];
    // Created only once the module is loaded: an element made before its definition keeps the
    // properties set on it as plain fields, which hide the setters after the upgrade.
    let graphic = this._balGraphics.get(id);
    if (!graphic && this._balMod) {
      graphic = document.createElement("eq3-max-balancing-graphic");
      graphic.addEventListener("room-select", (ev) => { this._balRoom = ev.detail.room; this._balConfirm = null; this._render(); });
      this._balGraphics.set(id, graphic);
    }
    if (graphic) {
      graphic.layout = "auto";
      graphic.lang = LANG;
      graphic.hass = this._hass;
      graphic.selected = pick ? pick.room : null;
      graphic.data = data;
    }
    return h("section", { class: "balview" },
      h("h2", { class: "area" }, this._data.entries.length > 1 ? `${t("Hydraulischer Abgleich")} · ${entry.title}` : t("Hydraulischer Abgleich"),
        h("span", { class: "count" }, t(data.mode === "auto" ? "Automatisch – ein Raum pro Nacht" : "Nur Vorschläge"))),
      h("p", { class: "balhelp" }, t("Mit einem Wandthermostat zählt, wie schnell der Raum warm wird; ohne nur, wie weit das Ventil im Mittel offen steht. Ein Schritt ist 10 %, höchstens einer pro Raum und Woche.")),
      rooms.length
        ? h("div", { class: `balgrid${this._narrow ? " narrow" : ""}` },
          h("div", { class: "balpic" }, this._balMod ? graphic : h("div", { class: "empty" }, t("Lade …"))),
          pick ? this._renderBalancingRoom(entry, data, pick) : null)
        : h("div", { class: "empty" }, t("Noch keine Räume mit Thermostat.")));
  }

  _renderBalancingRoom(entry, data, row) {
    const id = entry.entry_id;
    const key = `${id}|${row.room}`;
    const busy = this._busy.has(`bal:${key}`);
    const num = (value, digits = 0) => Number(value).toLocaleString(numberLocale(), { maximumFractionDigits: digits });
    const metrics = [];
    if (row.kind === "wall" && row.rise != null && row.minutes != null) {
      metrics.push(h("span", {}, t("Aufheizen"), ": ", t("{k} K/h · {min} min", { k: num(row.rise, 1), min: num(row.minutes) })));
    }
    if (row.steady != null) metrics.push(h("span", {}, t("Dauerventil"), ": ", `${num(row.steady)} %`));
    metrics.push(h("span", {}, t("Ventil max."), ": ",
      row.suggested != null ? h("b", {}, `${row.limit} → ${row.suggested} %`) : `${row.limit} %`));
    // A change by hand only keeps the automatic away; applying by hand stays possible.
    const canApply = row.suggested != null && (!row.blocked || row.blocked === "manual") && row.hint !== "unread";
    const send = (message, success) => this._call(`bal:${key}`, { entry_id: id, room: row.room, ...message }, success);
    const buttons = [
      canApply ? h("button", { class: "action primary", disabled: busy, onclick: () => { this._balConfirm = key; this._render(); } }, t("Übernehmen")) : null,
      h("button", { class: "action", disabled: busy,
        onclick: () => send({ type: "eq3_max/balancing/exclude", excluded: row.blocked !== "excluded" }) },
        t(row.blocked === "excluded" ? "Einbeziehen" : "Ausnehmen")),
      row.blocked === "frozen" ? h("button", { class: "action", disabled: busy,
        onclick: () => send({ type: "eq3_max/balancing/unfreeze" }) }, t("Einfrieren aufheben")) : null,
    ];
    const confirm = this._balConfirm === key ? h("div", { class: "confirm" },
      h("div", {}, t("„Ventil maximal“ in {room} von {old} auf {new} % setzen?", { room: row.name, old: row.limit, new: row.suggested })),
      h("div", { class: "setfoot" },
        h("button", { class: "action", onclick: () => { this._balConfirm = null; this._render(); } }, t("Abbrechen")),
        h("button", { class: "action danger", disabled: busy, onclick: () => {
          this._balConfirm = null;
          send({ type: "eq3_max/balancing/apply" }, t("„Ventil maximal“ in {room} auf {new} % gesetzt.", { room: row.name, new: row.suggested }));
        } }, t("Übernehmen")))) : null;
    const history = row.history && row.history.length ? h("ul", { class: "balhist" },
      [...row.history].reverse().map((step) => h("li", {},
        new Date(step.t * 1000).toLocaleDateString(numberLocale()), ": ",
        `${step.old} → ${step.new} % · `,
        t(step.source === "auto" ? "automatisch" : "von Hand"),
        step.reason && BALANCING_REASONS[step.reason] ? ` · ${t(BALANCING_REASONS[step.reason])}` : ""))) : null;
    return h("div", { class: `baldetail${row.blocked === "excluded" ? " off" : ""}`, "data-room": row.room },
      h("div", { class: "balhead" },
        h("h3", { class: "balname" }, row.name),
        row.kind === "valve" ? h("span", { class: "chip info" }, t("nur Ventil")) : null),
      row.members && row.members.length > 1 ? h("div", { class: "balmembers" }, row.members.join(" · ")) : null,
      h("div", { class: "balmetrics" }, metrics),
      h("div", { class: "balreason" }, balancingReason(row)),
      this._balancingChart(data, row),
      h("div", { class: "balbtns" }, buttons),
      confirm,
      history ? h("div", { class: "balsub" }, t("Verlauf")) : null,
      history);
  }

  /** Aufheizrate je Heizvorgang (Linie), „Ventil maximal“ (Stufen) und Hausmittel (gestrichelt). */
  _balancingChart(data, row) {
    if (!this._balMod || !(row.rises && row.rises.length)) return null;
    const W = 300;
    const H = 110;
    const pts = this._balMod.historyPoints(row, W, H, data.median_rise);
    const box = h("div", { class: "balchartbox" });
    box.innerHTML = `<svg class="balchart" viewBox="-4 -4 ${W + 8} ${H + 8}" role="img" aria-label="${this._balMod.esc(t("Aufheizrate je Heizvorgang"))}">`
      + `<line class="axis" x1="0" y1="${H}" x2="${W}" y2="${H}" />`
      + (pts.median != null ? `<line class="med" x1="0" y1="${pts.median}" x2="${W}" y2="${pts.median}" />` : "")
      + `<polyline class="lim" points="${pts.limit}" />`
      + `<polyline class="rise" points="${pts.rise}" />`
      + pts.dots.map(([x, y]) => `<circle class="dot" cx="${x}" cy="${y}" r="3" />`).join("") + "</svg>";
    return h("div", { class: "balchartwrap" }, box,
      h("div", { class: "ballegend" },
        h("span", { class: "k rise" }, t("Aufheizrate je Heizvorgang")),
        h("span", { class: "k lim" }, t("Ventil maximal")),
        pts.median != null ? h("span", { class: "k med" }, t("Hausmittel")) : null));
  }

  _airtime(airtime, limit) {
    const ratio = Math.min(1, airtime / limit);
    const meterClass = ratio >= AIRTIME_ALARM ? "alarm" : ratio >= AIRTIME_WARN ? "warn" : "";
    return h("div", { class: "air", title: t("Sendezeit der letzten Stunde (Grenze {limit} s)", { limit }) },
      t("Sendezeit"), h("span", { class: `meter ${meterClass}` }, h("span", { style: `width:${ratio * 100}%` })),
      `${num(airtime)} / ${limit} s`);
  }

  /** "Warteschlange N" als Knopf: klappt die Liste der anstehenden Befehle auf und zu. */
  _queueToggle(entry, count) {
    const open = this._queueOpen.has(entry.entry_id);
    return h("button", {
      class: "qlink",
      "aria-expanded": open ? "true" : "false",
      title: open ? t("Warteschlange ausblenden") : t("Warteschlange anzeigen"),
      onclick: () => {
        if (open) this._queueOpen.delete(entry.entry_id);
        else this._queueOpen.add(entry.entry_id);
        this._render();
      },
    }, t("Warteschlange {queue}", { queue: count }));
  }

  _rfToggle(entry) {
    const open = this._rfOpen.has(entry.entry_id);
    const radios = entry.hub.radios && entry.hub.radios.length ? entry.hub.radios : [];
    const weak = entry.devices.filter((d) => !d.virtual && reception(radios, d).verdict === "weak").length;
    return h("button", {
      class: "qlink",
      "aria-expanded": open ? "true" : "false",
      title: open ? t("Empfang ausblenden") : t("Empfang anzeigen"),
      onclick: () => {
        if (open) this._rfOpen.delete(entry.entry_id);
        else this._rfOpen.add(entry.entry_id);
        this._render();
      },
    }, weak ? `${t("Empfang")} · ${t("{n} schwach", { n: weak })}` : t("Empfang"));
  }

  _renderReception(entry) {
    const radios = entry.hub.radios && entry.hub.radios.length ? entry.hub.radios : [];
    const multi = isMulti(entry);
    const order = { none: 0, weak: 1, better: 2, good: 3 };
    const rows = entry.devices.filter((d) => !d.virtual).map((dev) => ({ dev, r: reception(radios, dev) }))
      .sort((a, b) => order[a.r.verdict] - order[b.r.verdict] || (a.r.value ?? -999) - (b.r.value ?? -999));
    const verdict = (r) => r.verdict === "none" ? chip(t("nicht gehört"), "error")
      : r.verdict === "weak" ? chip(t("schwach"), "error")
        : r.verdict === "better" ? chip(t("besser über {radio}", { radio: radioName(entry, r.best) }), "warn")
          : chip(t("gut"), "ok");
    const value = (v, assigned) => h("span", { class: "val" },
      rssiBars(v), v === undefined || v === null ? "–" : `${num(v, 0)} dBm`, assigned ? h("b", { title: t("zugeordnet") }, " ●") : null);
    const columns = multi ? radios.length : 1;
    const head = multi
      ? [h("span", { class: "head" }), ...radios.map((radio) => h("span", { class: "head" }, radioLabel(radio))), h("span", { class: "head" })]
      : [];
    const cells = rows.flatMap(({ dev, r }) => {
      const rssi = dev.state.rssi_by_radio || {};
      return [
        h("button", {
          class: "qlink who",
          onclick: () => {
            this._open(entry.entry_id, dev.serial);
            if (multi) { this._tab = "radio"; this._render(); }
          },
        }, dev.name),
        ...(multi ? radios.map((radio) => value(rssi[radio.id], dev.radio === radio.id)) : [value(r.value, false)]),
        h("span", { class: "st" }, verdict(r)),
      ];
    });
    return h("div", { class: "queue" },
      rows.length
        ? h("div", { class: "rf", style: `grid-template-columns:minmax(120px,1.3fr) repeat(${columns}, minmax(88px,1fr)) auto` }, head, cells)
        : h("div", { class: "empty", style: "padding:6px 0" }, t("Noch keine Empfangswerte.")),
      h("div", { class: "sub", style: "margin-top:6px;color:var(--e3-muted);font-size:12px" },
        t("Schwach heißt: unter −85 dBm am besten Modul. Abhilfe: das Funkmodul höher und mittiger aufstellen, weg von Metall, oder ein zweites Funkmodul in die Nähe der schwachen Geräte."),
        multi ? [" ", t("„besser über …“: Ein anderes Modul hört das Gerät mindestens 6 dB besser als das zugeordnete. Im Gerät unter „Funkmodul“ umstellen; das sendet nichts und braucht kein Neuanlernen.")] : null));
  }

  _queueKind(entry, cmd) {
    const nameOf = (address) => {
      const dev = entry.devices.find((d) => d.address === address);
      return dev ? dev.name : address;
    };
    switch (cmd.kind) {
      case "set": return t("Sollwert / Betriebsart");
      case "wp": return cmd.day === undefined || !QUEUE_DAYS[cmd.day]
        ? t("Wochenprogramm") : t("Wochenprogramm {day}", { day: t(QUEUE_DAYS[cmd.day]) });
      case "wake": return t("Aufwecken");
      case "group": return t("Gruppen-ID");
      case "link": return cmd.partner ? t("Verknüpfung mit {name}", { name: nameOf(cmd.partner) }) : t("Verknüpfung");
      case "cfg_temp": return t("Temperatur-Einstellungen");
      case "cfg_display": return t("Anzeige");
      case "cfg_valve": return t("Ventil-Einstellungen");
      case "time": return t("Uhrzeit");
      case "pong": return t("Antwort an das Gerät");
      case "reset": return t("Werksreset");
      default: return t("Befehl");
    }
  }

  /** Was noch zu senden ist: je Funkmodul der Befehl auf Sendung, dann die wartenden. */
  _renderQueue(entry, radios) {
    const multi = isMulti(entry);
    const rows = [];
    for (const radio of radios) {
      const pending = radio.pending || [];
      if (!pending.length) continue;
      if (multi) rows.push(h("div", { class: "qhead" }, radioLabel(radio)));
      for (const cmd of pending) {
        const dev = entry.devices.find((d) => d.address === cmd.address);
        const held = cmd.on_air && radio.waiting_budget;
        const state = held ? t(waitingLabel(radio)) : cmd.on_air ? t("wird gesendet") : t("wartet");
        rows.push(h("div", { class: `qrow ${held ? "held" : cmd.on_air ? "air" : ""}` },
          h("span", { class: "who" }, dev ? dev.name : cmd.address),
          h("span", { class: "what" }, this._queueKind(entry, cmd)),
          h("span", { class: "st" }, cmd.attempts > 1 ? `${state} · ${t("{n}. Versuch", { n: cmd.attempts })}` : state)));
      }
    }
    return h("div", { class: "queue" }, rows.length ? rows : h("div", { class: "empty", style: "padding:6px 0" }, t("Die Warteschlange ist leer.")));
  }

  _renderHub(entry) {
    const hub = entry.hub;
    const multi = isMulti(entry);
    const left = Math.max(0, Math.round(((this._pairingUntil[entry.entry_id] || 0) - Date.now()) / 1000));
    const busy = this._busy.has(`pair:${entry.entry_id}`);
    const radios = hub.radios && hub.radios.length ? hub.radios : [{ ...hub, name: t("Funkmodul"), id: "" }];
    const n = entry.devices.length;
    const creating = !!(this._creating && this._creating.entry_id === entry.entry_id);
    return h("div", { class: "hub" },
      h("div", { class: "hub-head" },
        h("div", {},
          h("div", { class: "title" }, entry.title),
          h("div", { class: "sub" }, n === 1 ? t("1 Gerät") : t("{n} Geräte", { n }), " · ",
            this._queueToggle(entry, hub.queue), " · ", this._rfToggle(entry))),
        h("span", { class: `pill ${hub.connected ? "" : "bad"}` }, h("span", { class: `dot ${hub.connected ? "ok" : ""}` }),
          hub.connected ? t("verbunden") : multi ? t("nicht alle verbunden") : t("getrennt")),
        h("span", { class: "spacer" }),
        // Mehrere Module: wählen, welches das neue Gerät annimmt (und dem es zugeordnet wird).
        multi ? this._pairRadioSelect(entry, left > 0 || busy) : null,
        h("button", {
          class: "action primary",
          "data-pairing": entry.entry_id,
          disabled: left > 0 || busy || !this._pairRadioConnected(entry),
          title: this._pairRadioConnected(entry) ? t("Neue Geräte 60 s lang annehmen") : t("Funkmodul nicht verbunden"),
          onclick: () => {
            const choice = this._pairRadio[entry.entry_id] || "*";
            const message = { type: "eq3_max/pair", entry_id: entry.entry_id };
            if (multi && choice !== "*") message.radio = choice;
            this._call(`pair:${entry.entry_id}`, message, t("Anlernen 60 s geöffnet – jetzt am Gerät die Anlerntaste drücken."));
          },
        }, left > 0 ? t("Anlernen läuft … {n} s", { n: left }) : t("Anlernen (60 s)")),
        h("button", {
          class: "action",
          "aria-expanded": creating ? "true" : "false",
          onclick: () => {
            if (creating) {
              this._creating = null;
            } else {
              this._creating = { entry_id: entry.entry_id, kind: "window", name: "", source: "" };
            }
            this._render();
            const input = creating ? null : this.shadowRoot.querySelector(".vform input[type=text]");
            if (input) input.focus();
          },
        }, t("Virtuelles Gerät anlegen"))),
      creating ? this._renderCreate(entry) : null,
      // Still paired to another central: never answered, the device needs a factory reset.
      (hub.pairing_foreign || []).length ? h("div", { class: "notice", style: "margin-top:12px" },
        hub.pairing_foreign.map((f) => h("div", {},
          t("{serial} ({address}) möchte sich anlernen, ist aber noch an einer anderen Zentrale ({central}) angelernt. Gerät auf Werkseinstellungen zurücksetzen (Batterien raus, alle Tasten gedrückt halten, Batterien rein bis „rES“) und erneut anlernen.", { serial: f.serial, address: f.address, central: f.central })))) : null,
      h("div", { class: "radios" }, radios.map((radio) => h("div", { class: "radio" },
        h("div", { class: "top" },
          h("span", { class: `dot ${radio.connected ? "ok" : ""}`, title: radio.connected ? t("verbunden") : t("getrennt") }),
          this._radioName(entry, radio),
          multi ? h("span", { class: "sub" }, this._queueToggle(entry, radio.queue)) : null,
          radio.waiting_budget
            ? h("span", { class: "pill bad", title: t(radio.waiting_reason === "module"
              ? "Das Funkmodul selbst nimmt gerade nichts an: Seine Firmware hält die 1-%-Regel (36 s je Stunde) ein. Die Einstellung „Sendezeit begrenzen“ ändert daran nichts; Befehle gehen hinaus, sobald das Modul wieder sendet."
              : "Die Sendezeit ist aufgebraucht (1-%-Regel); Befehle gehen hinaus, sobald wieder Zeit frei ist.") }, t(waitingLabel(radio)))
            : null),
        h("div", { class: "conn", title: radio.version || "" },
          icon(radio.connection === "network" ? "mdi:lan" : "mdi:usb"),
          h("span", {}, `${radio.connection === "network" ? t("Netzwerk") : t("USB")} · ${radio.target}`)),
        this._airtime(radio.airtime, hub.airtime_limit)))),
      this._queueOpen.has(entry.entry_id) ? this._renderQueue(entry, radios) : null,
      this._rfOpen.has(entry.entry_id) ? this._renderReception(entry) : null,
      this._renderStats(entry),
    );
  }

  _renderStats(entry) {
    const devs = entry.devices;
    const climates = devs.filter((d) => d.type === "heating_thermostat" || d.type === "wall_thermostat").length;
    const heating = devs.filter((d) => cardTone(d) === "heat").length;
    const open = devs.filter((d) => d.type === "shutter_contact" && d.state.window_open).length;
    const battery = devs.filter((d) => !d.virtual && d.state.battery_low).length;
    const attention = devs.filter((d) => d.pending || d.state.command_failed || d.state.config_failed.length || (!d.virtual && d.state.rf_error)).length;
    const tile = (cls, tone, ic, value, label) => h("div", { class: `stat ${value ? cls : ""}` },
      h("span", { class: "ic", style: value && tone ? `--tone:${tone}` : "" }, icon(ic)),
      h("div", {}, h("div", { class: "v" }, String(value)), h("div", { class: "l" }, label)));
    return h("div", { class: "stats" },
      tile("", "", "mdi:thermostat", climates, t("Thermostate")),
      tile("heat", "var(--e3-heat)", "mdi:fire", heating, heating === 1 ? t("heizt gerade") : t("heizen gerade")),
      tile("open", "var(--e3-open)", "mdi:window-open-variant", open, t("Fenster offen")),
      tile("alert", "var(--e3-error)", "mdi:battery-alert-variant-outline", battery, t("Batterie schwach")),
      tile("alert", "var(--e3-error)", "mdi:clock-alert-outline", attention, t("auffällig")));
  }

  /** Entity ids of this entry's virtual devices: no source for another virtual device. */
  _virtualEntities(entry) {
    return new Set(entry.devices.filter((d) => d.virtual && d.entity_id).map((d) => d.entity_id));
  }

  /** Text field with a list of suitable entities (no ha-entity-picker: it is loaded lazily
   * by Home Assistant and may not exist on this page). `state.value` holds the input;
   * `changed()` runs on every keystroke without a re-render, so the list stays open. */
  _sourcePicker(options, state, focusKey, changed) {
    const listId = `list-${focusKey.replace(/[^A-Za-z0-9_-]/g, "_")}`;
    const known = new Map(options.map((o) => [o.id, o.name]));
    const input = h("input", {
      type: "text", class: "source-input", id: `${listId}-in`, list: listId, autocomplete: "off", spellcheck: "false",
      placeholder: t("Entität suchen …"), "aria-label": t("Quelle"), "data-focus": focusKey,
    });
    input.value = state.value || "";
    const hint = h("div", { class: "source-hint sub" });
    const refresh = () => {
      const value = input.value.trim();
      hint.textContent = !options.length ? t("Keine passende Entität gefunden.")
        : known.has(value) ? known.get(value)
          : value ? t("Bitte eine Entität aus der Liste wählen.") : "";
    };
    input.addEventListener("input", () => {
      state.value = input.value;
      refresh();
      changed(known.has(input.value.trim()));
    });
    refresh();
    return {
      nodes: [input, h("datalist", { id: listId }, options.map((o) => h("option", { value: o.id, label: o.name }, o.name))), hint],
      id: input.id,
      valid: () => known.has(input.value.trim()),
    };
  }

  _renderCreate(entry) {
    const form = this._creating;
    const busyKey = `virtual:${entry.entry_id}`;
    const busy = this._busy.has(busyKey);
    const options = sourceOptions(this._hass, form.kind, this._virtualEntities(entry));

    const kinds = [["window", t("Fensterkontakt")], ["wall", t("Wandthermostat")]].map(([value, label]) => {
      const box = h("input", { type: "radio", name: `vkind-${entry.entry_id}`, value, "data-focus": `vkind:${entry.entry_id}:${value}` });
      box.checked = form.kind === value;
      box.addEventListener("change", () => {
        if (!box.checked) return;
        form.kind = value;
        form.source = ""; // another domain: the old pick no longer fits
        this._render();
      });
      return h("label", { class: "wp-check" }, box, label);
    });

    const nameId = `vname-${entry.entry_id}`;
    const name = h("input", {
      type: "text", id: nameId, maxlength: "60", autocomplete: "off", "data-focus": `vname:${entry.entry_id}`,
    });
    name.value = form.name;

    const submit = h("button", { class: "action primary" }, t("Anlegen"));
    const update = () => {
      submit.disabled = busy || !form.name.trim() || !picker.valid();
    };
    name.addEventListener("input", () => { form.name = name.value; update(); });
    const sourceState = {
      get value() { return form.source; },
      set value(v) { form.source = v; },
    };
    const picker = this._sourcePicker(options, sourceState, `vsource:${entry.entry_id}`, update);
    const cancel = () => { this._creating = null; this._render(); };
    const send = async () => {
      if (submit.disabled) return;
      const message = {
        type: "eq3_max/create_virtual", entry_id: entry.entry_id, kind: form.kind,
        name: form.name.trim(), source: form.source.trim(),
      };
      const created = message.name;
      const result = await this._call(busyKey, message, t("„{name}“ angelegt – die Integration lädt neu.", { name: created }));
      if (result !== undefined) {
        this._creating = null;
        this._render();
      }
    };
    submit.addEventListener("click", send);
    name.addEventListener("keydown", (ev) => {
      if (ev.key === "Enter") { ev.preventDefault(); send(); }
      if (ev.key === "Escape") { ev.preventDefault(); cancel(); }
    });
    update();

    return h("div", { class: "vform", role: "group", "aria-label": t("Virtuelles Gerät anlegen") },
      h("div", { class: "vtitle" }, t("Virtuelles Gerät anlegen")),
      h("div", { class: "sub" },
        t("Ein virtuelles Gerät tritt gegenüber den Thermostaten wie ein MAX!-Gerät auf und bekommt seine Werte von einer Entität aus Home Assistant.")),
      h("div", { class: "vfields" },
        h("div", { class: "vfield", role: "radiogroup", "aria-label": t("Art") }, h("span", { class: "vlabel" }, t("Art")), h("div", { class: "wp-days" }, kinds)),
        h("div", { class: "vfield" }, h("label", { for: nameId }, t("Name")), name),
        h("div", { class: "vfield vsource" }, h("label", { for: picker.id }, t("Quelle")), picker.nodes)),
      h("div", { class: "sub" }, form.kind === "window"
        ? t("Quelle: ein binärer Sensor; an heißt offen.")
        : t("Quelle: ein Temperatursensor; sein Wert geht als Ist-Temperatur an die verknüpften Thermostate.")),
      form.kind === "wall"
        ? h("div", { class: "notice" },
          t("Kostet etwa 13 s der 36 s Sendezeit je Stunde; ein Funkmodul reicht für zwei virtuelle Wandthermostate. Läuft Home Assistant nicht, antwortet niemand für das virtuelle Wandthermostat."))
        : null,
      h("div", { class: "setfoot" },
        h("button", { class: "action", onclick: cancel }, t("Abbrechen")),
        submit));
  }

  _renderCard(entry, dev) {
    const st = dev.state;
    const tone = cardTone(dev);
    const badges = [];
    if (dev.pending) badges.push(chip(t("ausstehend"), "warn"));
    if (st.command_failed || st.config_failed.length) badges.push(chip(t("nicht quittiert"), "error"));
    if (st.rf_error && !dev.virtual) badges.push(chip(t("Funkfehler"), "error"));
    if (dev.virtual && dev.removing) badges.push(chip(t("wird entfernt"), "warn"));
    if (dev.virtual && dev.source_ok === false) badges.push(chip(t("Quelle nicht verfügbar"), "warn"));

    let kind = typeName(dev);
    let body;
    if (dev.type === "heating_thermostat" || dev.type === "wall_thermostat") {
      const label = st.hvac === "off" ? HVAC_LABELS.off : PRESET_LABELS[st.preset] || MODE_LABELS[st.mode];
      kind = label ? t(label) : typeName(dev);
      body = [
        h("div", { class: "temps" },
          h("span", { class: "cur" }, num(st.measured), h("small", {}, "°C")),
          h("span", { class: "target", title: t("Sollwert") }, icon("mdi:target"), targetText(st.target, entry.show_on_off))),
        dev.type === "heating_thermostat"
          ? h("div", { class: "valve", title: t("Ventilöffnung") }, t("Ventil"),
            h("span", { class: "meter" }, h("span", { style: `width:${st.valve || 0}%` })),
            st.valve === null ? "–" : `${st.valve} %`)
          : null,
      ];
    } else if (dev.type === "shutter_contact") {
      const isOpen = st.window_open;
      body = h("div", { class: `wstate ${isOpen ? "open" : ""}` },
        icon(contactIcon(this._hass, dev, isOpen)),
        isOpen === null ? t("unbekannt") : isOpen ? t("offen") : t("geschlossen"));
    } else {
      body = h("div", { class: "sub" }, t("Taster für Automatik und Eco"));
    }
    const linkCount = dev.links.partners.length;
    const open = () => this._open(entry.entry_id, dev.serial);
    return h("div", {
      class: `card tone-${tone}`,
      "data-serial": dev.serial,
      tabindex: "0",
      role: "button",
      onclick: open,
      onkeydown: (ev) => { if (ev.key === "Enter" || ev.key === " ") { ev.preventDefault(); open(); } },
    },
      h("div", { class: "head" },
        h("span", { class: "ic" }, icon(deviceIcon(this._hass, dev))),
        h("div", { class: "who" }, h("div", { class: "name", title: dev.name }, dev.name), h("div", { class: "kind" }, kind)),
        badges.length ? h("div", { class: "badges" }, badges) : null),
      body,
      h("div", { class: "foot" },
        // Virtual: no battery, no reception, nothing it reports by radio (no invented values).
        dev.virtual ? chip(t("virtuell"), "info") : [
          h("span", { class: st.battery_low ? "low" : "", title: t("Batterie") },
            icon(st.battery_low ? "mdi:battery-alert-variant-outline" : "mdi:battery-high"),
            st.battery_low ? t("schwach") : st.battery_low === false ? "ok" : "?"),
          h("span", { title: t("Empfangsstärke") }, rssiBars(st.rssi), st.rssi === null ? "– dBm" : `${num(st.rssi, 0)} dBm`),
          h("span", { title: t("zuletzt gemeldet") }, icon("mdi:clock-outline"), h("span", { "data-ago": st.last_seen || 0 }, ago(st.last_seen))),
        ],
        h("span", { title: t("Verknüpfungen") }, icon("mdi:link-variant"), String(linkCount)),
        isMulti(entry) && !dev.virtual ? h("span", { title: t("Funkmodul") }, icon("mdi:radio-tower"), radioName(entry, dev.radio)) : null,
      ),
    );
  }

  _open(entryId, serial) {
    this._selected = { entryId, serial };
    this._tab = "links";
    this._confirm = null;
    this._sourceEdit = null;
    this._render();
    // Escape closes from anywhere while the drawer is open.
    this._removeEscape();
    this._onEscape = (ev) => {
      if (ev.key === "Escape" && this._selected) this._close();
    };
    document.addEventListener("keydown", this._onEscape);
    this._pushBackEntry();
    const target = this.shadowRoot.querySelector(".drawer .close");
    if (target) target.focus();
  }

  // The phone's back gesture closes the drawer instead of leaving the page: opening adds
  // a history entry of our own (same address), going back removes it and closes.
  _pushBackEntry() {
    if (this._backEntry) return;
    try {
      window.history.pushState({ eq3MaxDrawer: true }, "");
      this._backEntry = true;
    } catch (err) {
      this._backEntry = false;
      return;
    }
    if (!this._onPopState) {
      this._onPopState = () => {
        // Our entry is gone (back was used): close without touching the history again.
        if (this._backEntry && !(window.history.state && window.history.state.eq3MaxDrawer)) {
          this._backEntry = false;
          if (this._selected) this._close();
        }
      };
      window.addEventListener("popstate", this._onPopState);
    }
  }

  _dropBackEntry() {
    if (!this._backEntry) return;
    this._backEntry = false;
    try {
      if (window.history.state && window.history.state.eq3MaxDrawer) window.history.back();
    } catch (err) { /* nothing to undo */ }
  }

  _removeEscape() {
    if (this._onEscape) document.removeEventListener("keydown", this._onEscape);
    this._onEscape = null;
  }

  _close() {
    const serial = this._selected ? this._selected.serial : null;
    this._selected = null;
    this._confirm = null;
    this._removeEscape();
    this._dropBackEntry();
    this._render();
    // Back to the card the drawer was opened from.
    const card = serial && this.shadowRoot.querySelector(`.card[data-serial="${CSS.escape(serial)}"]`);
    if (card) card.focus();
  }

  // Swipe left/right inside the drawer changes the tab (touch screens).
  _swipeStart(ev) {
    this._swipe = null;
    if (!ev.touches || ev.touches.length !== 1) return;
    const touch = ev.touches[0];
    const target = ev.target;
    // Not from the screen edge (the system's own back gesture), not while typing or
    // dragging something that scrolls sideways itself.
    if (touch.clientX < 24 || touch.clientX > window.innerWidth - 24) return;
    if (target && target.closest && target.closest("input, select, textarea, .wp-days")) return;
    this._swipe = { x: touch.clientX, y: touch.clientY, t: Date.now() };
  }

  _swipeEnd(ev) {
    const start = this._swipe;
    this._swipe = null;
    if (!start || !ev.changedTouches || !ev.changedTouches.length) return;
    const touch = ev.changedTouches[0];
    const dx = touch.clientX - start.x;
    const dy = touch.clientY - start.y;
    if (Date.now() - start.t > 700 || Math.abs(dx) < 70 || Math.abs(dx) < 2.5 * Math.abs(dy)) return;
    const keys = this._tabKeys || [];
    const index = keys.indexOf(this._tab);
    const next = index + (dx < 0 ? 1 : -1);
    if (index < 0 || next < 0 || next >= keys.length) return;
    this._tab = keys[next];
    this._confirm = null;
    this._render();
  }

  _renderDrawer() {
    if (!this._selected) return null;
    const dev = this._device(this._selected.entryId, this._selected.serial);
    if (!dev) {
      this._selected = null;
      this._removeEscape();
      this._dropBackEntry();
      return null;
    }
    const entry = this._data.entries.find((e) => e.entry_id === this._selected.entryId);
    const available = [["links", t("Verknüpfungen")]];
    if (dev.config.length > 0) available.push(["config", t("Konfiguration")]);
    if (dev.type === "heating_thermostat" || dev.type === "wall_thermostat") available.push(["week", t("Wochenprogramm")]);
    // A virtual device is heard by no module: no reception per module to show.
    if (isMulti(entry) && !dev.virtual) available.push(["radio", t("Funkmodul")]);
    if (!available.some(([key]) => key === this._tab)) this._tab = "links";
    this._tabKeys = available.map(([key]) => key);
    const tabs = available.length > 1
      ? h("div", { class: "tabs", role: "tablist" },
        available.map(([key, label]) =>
          h("button", {
            class: this._tab === key ? "active" : "",
            role: "tab",
            "aria-selected": this._tab === key ? "true" : "false",
            onclick: () => { this._tab = key; this._confirm = null; this._render(); },
          }, label)))
      : null;
    return [
      h("div", { class: "overlay", onclick: () => this._close() }),
      h("aside", { class: "drawer", role: "dialog", "aria-modal": "true", "aria-label": dev.name },
        h("header", { class: `tone-${cardTone(dev)}` },
          h("button", { class: "back", title: t("Zurück"), "aria-label": t("Zurück zur Übersicht"), onclick: () => this._close() },
            icon("mdi:arrow-left")),
          h("span", { class: "ic", style: `--tone:${TONE_COLORS[cardTone(dev)]}` }, icon(deviceIcon(this._hass, dev))),
          h("div", { class: "t" },
            h("div", { class: "n" }, dev.name),
            h("div", { class: "tags" }, chip(typeName(dev)), dev.virtual ? chip(t("virtuell"), "info") : null, this._areaSelect(dev),
              isMulti(entry) && !dev.virtual ? chip(t("Funkmodul {name}", { name: radioName(entry, dev.radio) }), "info") : null),
            h("div", { class: "meta" }, t("Seriennummer {serial} · Adresse {address}", { serial: dev.serial, address: dev.address })
              + (dev.firmware ? t(" · Firmware {firmware}", { firmware: dev.firmware }) : ""))),
          h("button", { class: "close", title: t("Schließen"), "aria-label": t("Schließen"), onclick: () => this._close() }, "✕")),
        tabs,
        h("div", { class: "body", ontouchstart: (ev) => this._swipeStart(ev), ontouchend: (ev) => this._swipeEnd(ev) },
          this._tab === "config" ? this._renderConfig(dev)
            : this._tab === "week" ? this._renderWeekProfile(entry, dev)
              : this._tab === "radio" ? this._renderRadio(entry, dev)
              : this._renderLinks(entry, dev)),
      ),
    ];
  }

  /** Bereich direkt hier setzen (Issue #7): schreibt in die Geräteverwaltung von HA. */
  _areaSelect(dev) {
    const areas = Object.values((this._hass && this._hass.areas) || {}).sort((a, b) => a.name.localeCompare(b.name));
    if (!areas.length || !dev.device_id) return chip(dev.area_name || t("Ohne Bereich"));
    const key = `area:${dev.serial}`;
    const select = h("select", {
      class: "area-select", "aria-label": t("Bereich"), title: t("Bereich des Geräts in Home Assistant"),
      disabled: this._busy.has(key),
      onchange: () => this._call(key,
        { type: "config/device_registry/update", device_id: dev.device_id, area_id: select.value || null },
        t("Bereich gesetzt: {name}", { name: select.value ? select.selectedOptions[0].textContent : t("Ohne Bereich") })),
    }, h("option", { value: "" }, t("Ohne Bereich")), areas.map((a) => h("option", { value: a.area_id }, a.name)));
    select.value = dev.area_id || "";
    return select;
  }

  // --- Wochenprogramm ---

  /** Grund des abgebrochenen Schreibens: {message, key, placeholders, missing} oder (alt) ein Text. */
  _weekProfileError(error) {
    if (typeof error === "string") return error;
    const text = this._exceptionText(error.key, error.placeholders, error.message || "");
    const missing = Array.isArray(error.missing) && error.missing.length
      ? t(" Nicht geschrieben: {days}.", { days: daysLabel(error.missing) })
      : "";
    return text + missing;
  }

  _wpDraft(dev) {
    if (!this._wpDrafts[dev.serial]) {
      this._wpDrafts[dev.serial] = {
        days: new Set(),
        points: [{ temperature: "17", until: "06:00" }, { temperature: "21", until: "22:00" }, { temperature: "17", until: "" }],
        targets: new Set(),
      };
    }
    return this._wpDrafts[dev.serial];
  }

  _wpValidate(points) {
    let last = -1;
    for (let i = 0; i < points.length; i++) {
      // Not "t": that is the translation the messages below go through (#13).
      const temp = Number(String(points[i].temperature).replace(",", "."));
      if (!Number.isFinite(temp) || temp < 4.5 || temp > 30.5 || Math.round(temp * 2) !== temp * 2) {
        return t("Punkt {n}: Temperatur muss zwischen 4,5 und 30,5 °C in 0,5-Schritten liegen", { n: i + 1 });
      }
      if (i === points.length - 1) break;
      const m = /^(\d{1,2}):?(\d{2})$/.exec(String(points[i].until || "").trim());
      if (!m) return t("Punkt {n}: Bis-Uhrzeit fehlt (hh:mm)", { n: i + 1 });
      const minutes = Number(m[1]) * 60 + Number(m[2]);
      if (minutes % 5) return t("Punkt {n}: Bis-Uhrzeit in 5-Minuten-Schritten", { n: i + 1 });
      if (minutes <= last) return t("Punkt {n}: Bis-Uhrzeiten müssen aufsteigend sein", { n: i + 1 });
      if (minutes >= 24 * 60) return t("Punkt {n}: nur der letzte Punkt gilt bis 24:00", { n: i + 1 });
      last = minutes;
    }
    return null;
  }

  _renderWeekProfile(entry, dev) {
    const draft = this._wpDraft(dev);
    const key = `wp:${dev.serial}`;
    // A write belongs to the integration and outlives this page: its state comes from the device.
    const writing = dev.week_profile_writing || [];
    const busy = this._busy.has(key) || this._busy.has(`${key}:copy`) || writing.length > 0;
    const radio = entry.hub.radios.find((r) => r.id === (dev.radio || "")) || entry.hub.radios[0];
    const waitingBudget = !!(radio && radio.waiting_budget);
    const progress = writing.length
      ? h("div", { class: "wp-note" },
        h("b", {}, t("Wird geschrieben – noch offen: {days}.", { days: daysLabel(writing) })),
        waitingBudget
          ? t(radio.waiting_reason === "module"
            ? " Das Funkmodul selbst nimmt gerade nichts an (1-%-Regel in seiner Firmware); je Telegramm kann das zwei Minuten dauern, eine ganze Woche eine Viertelstunde und mehr."
            : " Das Funkmodul wartet gerade auf Sendezeit (1-%-Regel); je Telegramm kann das zwei Minuten dauern, eine ganze Woche eine Viertelstunde und mehr.")
          : "",
        t(" Die Seite muss dafür nicht offen bleiben."))
      : null;
    const takenOver = dev.week_profile_pending || [];
    const pendingNote = takenOver.length && !writing.length
      ? h("div", { class: "wp-note" },
        h("b", {}, t("Vom ersetzten Gerät übernommen, noch nicht geschrieben: {days}.", { days: daysLabel(takenOver) })),
        t(" Die Integration versucht es bei der nächsten Meldung des Geräts erneut."))
      : null;
    const failure = !writing.length && dev.week_profile_error
      ? h("div", { class: "wp-note bad" }, h("b", {}, t("Letztes Schreiben abgebrochen: ")), this._weekProfileError(dev.week_profile_error))
      : null;
    if (draft.constant === undefined) draft.constant = "17";
    const stored = dev.week_profile || {};
    const fmt = (p) => t("{temperature} °C bis {until}", { temperature: plainNum(p.temperature), until: p.until });

    // Stored days (what the device acknowledged last).
    const storedRows = WP_DAYS.map((day) => h("div", { class: "wp-day" },
      h("span", { class: "wp-name" }, dayLabel(day)),
      writing.includes(day) ? h("span", { class: "sub" }, t("wird geschrieben …")) : null,
      stored[day]
        ? h("span", { class: "grow" }, stored[day].map(fmt).join(" · "))
        : h("span", { class: "grow sub" }, t("nicht geschrieben")),
      stored[day]
        ? h("button", {
          class: "action", disabled: busy,
          onclick: () => {
            draft.points = stored[day].map((p, i) => ({
              temperature: String(Number(p.temperature)), until: i === stored[day].length - 1 ? "" : p.until,
            }));
            draft.days = new Set([day]);
            this._render();
          },
        }, t("In den Editor"))
        : null));

    // Editor.
    const dayBoxes = WP_DAYS.map((day) => {
      const box = h("input", { type: "checkbox", "data-focus": `${key}:d:${day}` });
      box.checked = draft.days.has(day);
      box.addEventListener("change", () => { box.checked ? draft.days.add(day) : draft.days.delete(day); update(); });
      return h("label", { class: "wp-check" }, box, dayLabel(day).slice(0, 2));
    });
    const allButton = h("button", {
      class: "action", type: "button",
      onclick: () => { draft.days = draft.days.size === WP_DAYS.length ? new Set() : new Set(WP_DAYS); this._render(); },
    }, draft.days.size === WP_DAYS.length ? t("keinen") : t("alle"));

    const pointRows = draft.points.map((point, i) => {
      const lastPoint = i === draft.points.length - 1;
      const temp = h("input", {
        type: "number", min: "4.5", max: "30.5", step: "0.5", inputmode: "decimal",
        "data-focus": `${key}:t:${i}`, "aria-label": t("Temperatur Punkt {n}", { n: i + 1 }),
      });
      temp.value = String(point.temperature);
      temp.addEventListener("input", () => { point.temperature = temp.value; update(); });
      let until;
      if (lastPoint) {
        until = h("span", { class: "sub" }, t("bis 24:00"));
      } else {
        // Textfeld statt type=time: ein Zeitwähler verliert eine halb eingegebene Zeit, wenn
        // die Seite wegen eines Telegramms neu aufgebaut wird; der Entwurf hält jeden Tastendruck.
        until = h("input", {
          type: "text", placeholder: "hh:mm", maxlength: "5", autocomplete: "off",
          "data-focus": `${key}:u:${i}`, "aria-label": t("Bis-Uhrzeit Punkt {n}", { n: i + 1 }),
        });
        until.value = point.until || "";
        until.addEventListener("input", (ev) => {
          // Der Doppelpunkt kommt von selbst: "06" -> "06:", "0600" -> "06:00" (nicht beim Löschen).
          let value = until.value.replace(/[^\d:]/g, "");
          const deleting = typeof ev.inputType === "string" && ev.inputType.startsWith("delete");
          if (!deleting) {
            if (/^\d{2}$/.test(value)) value += ":";
            else if (/^\d{3,4}$/.test(value)) value = `${value.slice(0, 2)}:${value.slice(2)}`;
          }
          if (value !== until.value) until.value = value;
          point.until = value;
          update();
        });
      }
      return h("div", { class: "wp-point" },
        h("span", { class: "sub" }, `${i + 1}.`),
        h("span", { class: "ctl" }, temp, h("span", { class: "sub" }, "°C")),
        h("span", { class: "ctl" }, lastPoint ? null : h("span", { class: "sub" }, t("bis")), until),
        draft.points.length > 1
          ? h("button", {
            class: "close", title: t("Punkt entfernen"), "aria-label": t("Punkt {n} entfernen", { n: i + 1 }),
            onclick: () => { draft.points.splice(i, 1); draft.points[draft.points.length - 1].until = ""; this._render(); },
          }, "✕")
          : null);
    });
    const addPoint = h("button", {
      class: "action", type: "button", disabled: draft.points.length >= 13,
      onclick: () => {
        const last = draft.points[draft.points.length - 1];
        draft.points.splice(draft.points.length - 1, 0, { temperature: last.temperature, until: "" });
        this._render();
      },
    }, t("Punkt hinzufügen"));

    const error = h("div", { style: "color:var(--e3-error);font-size:13px;min-height:18px" });
    const write = h("button", { class: "action primary" }, busy ? t("wird geschrieben …") : t("Schreiben"));
    write.addEventListener("click", async () => {
      const weekday = WP_DAYS.filter((d) => draft.days.has(d));
      const profile = draft.points.map((p, i) => {
        const item = { temperature: Number(String(p.temperature).replace(",", ".")) };
        if (i < draft.points.length - 1) {
          const m = /^(\d{1,2}):?(\d{2})$/.exec(String(p.until).trim());
          item.until = `${m[1].padStart(2, "0")}:${m[2]}`;
        }
        return item;
      });
      const result = await this._call(key, { type: "eq3_max/set_week_profile", device_id: dev.device_id, weekday, profile },
        t("Wochenprogramm von {name} geschrieben: {days}.", { name: dev.name, days: daysLabel(weekday) }));
      if (result !== undefined) this._render();
    });
    const update = () => {
      const problem = this._wpValidate(draft.points);
      error.textContent = problem || "";
      write.disabled = busy || !dev.device_id || !!problem || draft.days.size === 0;
    };
    update();

    // Copy to other thermostats of the same radio module.
    const others = entry.devices.filter((d) => d.serial !== dev.serial && (d.type === "heating_thermostat" || d.type === "wall_thermostat"));
    const hasStored = Object.keys(stored).length > 0;
    // Grouped by area (#9): devices of the same name are told apart by their room, and a
    // whole area is one tick. Several devices of one linked room are no problem: the
    // integration writes each room once (a target that is a room mate of an earlier one
    // gets the program as such) and does not write the source again.
    const byArea = new Map();
    for (const d of others) {
      const areaKey = d.area_id || "";
      if (!byArea.has(areaKey)) byArea.set(areaKey, { name: d.area_name || t("Ohne Bereich"), devices: [] });
      byArea.get(areaKey).devices.push(d);
    }
    const areaGroups = [...byArea.entries()].sort(([ka, a], [kb, b]) => {
      if (!ka) return 1;
      if (!kb) return -1;
      return a.name.localeCompare(b.name, LANG);
    });
    const targetBoxes = areaGroups.map(([areaKey, group]) => {
      const picked = group.devices.filter((d) => draft.targets.has(d.serial)).length;
      const all = h("input", { type: "checkbox", "data-focus": `${key}:ca:${areaKey}` });
      all.checked = picked === group.devices.length;
      all.indeterminate = picked > 0 && picked < group.devices.length;
      all.addEventListener("change", () => {
        for (const d of group.devices) all.checked ? draft.targets.add(d.serial) : draft.targets.delete(d.serial);
        this._render();
      });
      return h("div", { class: "wp-area" },
        h("label", { class: "wp-check wp-area-all" }, all, h("b", {}, group.name), h("span", { class: "sub" }, t("ganzer Bereich"))),
        h("div", { class: "wp-days" }, group.devices.map((d) => {
          const box = h("input", { type: "checkbox", "data-focus": `${key}:c:${d.serial}` });
          box.checked = draft.targets.has(d.serial);
          box.addEventListener("change", () => {
            box.checked ? draft.targets.add(d.serial) : draft.targets.delete(d.serial);
            this._render();
          });
          return h("label", { class: "wp-check" }, box, d.name);
        })));
    });
    const copyButton = h("button", {
      class: "action", disabled: busy || !draft.targets.size,
      onclick: async () => {
        const targets = others.filter((d) => draft.targets.has(d.serial));
        const result = await this._call(`${key}:copy`,
          { type: "eq3_max/copy_week_profile", device_id: dev.device_id, target_device_id: targets.map((d) => d.device_id) },
          t("Wochenprogramm von {name} kopiert auf {targets}.", { name: dev.name, targets: targets.map((d) => d.name).join(", ") }));
        if (result !== undefined) { draft.targets = new Set(); this._render(); }
      },
    }, busy ? t("wird kopiert …") : t("Kopieren"));

    // Löschen = ein bestimmtes Programm schreiben: das Werksprogramm oder eine feste Temperatur.
    const factory = this._data.factory_week_profile || {};
    const writeDays = async (groups, done) => {
      // One request for all days: nothing is left to send from this page afterwards.
      const days = {};
      for (const [weekday, profile] of groups) for (const day of weekday) days[day] = profile;
      const result = await this._call(key, { type: "eq3_max/set_week_profile", device_id: dev.device_id, days, force: true }, null);
      if (result === undefined) return;
      this._showToast(done);
      this._render();
    };
    const factoryKey = `${key}:factory`;
    const constKey = `${key}:const`;
    const constTemp = h("input", { type: "number", min: "4.5", max: "30.5", step: "0.5", inputmode: "decimal", "data-focus": constKey, "aria-label": t("Feste Temperatur") });
    constTemp.value = draft.constant || "17";
    constTemp.addEventListener("input", () => { draft.constant = constTemp.value; });
    const constValue = () => Number(String(constTemp.value).replace(",", "."));
    const constOk = () => Number.isFinite(constValue()) && constValue() >= 4.5 && constValue() <= 30.5 && Math.round(constValue() * 2) === constValue() * 2;
    const confirmBox = (text, onYes) => h("div", { class: "confirm" },
      h("div", {}, text),
      h("div", { class: "setfoot" },
        h("button", { class: "action", onclick: () => { this._confirm = null; this._render(); } }, t("Abbrechen")),
        h("button", { class: "action danger", disabled: busy, onclick: () => { this._confirm = null; onYes(); } }, t("Schreiben"))));
    const groupsFactory = () => {
      const byProfile = new Map();
      for (const day of WP_DAYS) {
        const sig = JSON.stringify(factory[day] || []);
        if (!byProfile.has(sig)) byProfile.set(sig, { days: [], profile: factory[day] });
        byProfile.get(sig).days.push(day);
      }
      return [...byProfile.values()].map((g) => [g.days, g.profile.map((p, i) => (i === g.profile.length - 1 ? { temperature: p.temperature } : p))]);
    };
    const erase = h("fieldset", {},
      h("legend", {}, t("Löschen")),
      h("div", { class: "sub", style: "margin-bottom:6px" },
        t("Ein Thermostat hat immer ein Programm. Löschen heißt deshalb: ein neues schreiben, auf alle sieben Tage.")),
      h("div", { class: "row" },
        h("span", { class: "grow" }, t("Werksprogramm"), h("span", { class: "hint" },
          t("Mo–Fr 17 °C bis 06:00, 21 °C bis 09:00, 17 °C bis 17:00, 21 °C bis 23:00, 17 °C bis 24:00 · Sa/So 17 °C bis 06:00, 21 °C bis 22:00, 17 °C bis 24:00"))),
        h("button", { class: "action", disabled: busy || !dev.device_id || !Object.keys(factory).length,
          onclick: () => { this._confirm = factoryKey; this._render(); } }, t("Werksprogramm schreiben"))),
      this._confirm === factoryKey
        ? confirmBox(t("Werksprogramm auf {name} schreiben? Alle sieben Tage werden überschrieben (sieben Telegramme).", { name: dev.name }),
          () => writeDays(groupsFactory(), t("Werksprogramm auf {name} geschrieben.", { name: dev.name })))
        : null,
      h("div", { class: "row" },
        h("span", { class: "grow" }, t("Feste Temperatur"), h("span", { class: "hint" }, t("ein Punkt bis 24:00, jeden Tag dieselbe Temperatur"))),
        h("span", { class: "ctl" }, constTemp, h("span", { class: "sub" }, "°C")),
        h("button", { class: "action", disabled: busy || !dev.device_id,
          onclick: () => { if (!constOk()) { this._showToast(t("Temperatur 4,5 bis 30,5 °C in 0,5-Schritten"), true); return; } this._confirm = constKey; this._render(); } },
          t("Feste Temperatur schreiben"))),
      this._confirm === constKey
        ? confirmBox(t("{temperature} °C den ganzen Tag auf {name} schreiben? Alle sieben Tage werden überschrieben (sieben Telegramme).",
          { temperature: plainNum(constValue()), name: dev.name }),
          () => writeDays([[WP_DAYS, [{ temperature: constValue() }]]],
            t("{temperature} °C auf {name} geschrieben.", { temperature: plainNum(constValue()), name: dev.name })))
        : null);

    return [
      h("div", { class: "sub", style: "color:var(--e3-muted);font-size:13px" },
        t("Das Gerät folgt dem Wochenprogramm im Modus Automatik. Es meldet sein Programm nicht; gezeigt werden die Tage, die es zuletzt quittiert hat.")),
      progress,
      pendingNote,
      failure,
      h("fieldset", {}, h("legend", {}, t("Gespeichert")), storedRows),
      h("fieldset", {},
        h("legend", {}, t("Schreiben")),
        h("div", { class: "wp-days" }, dayBoxes, allButton),
        h("div", { class: "sub", style: "margin:6px 0" }, t("Jeder Punkt gilt bis zu seiner Uhrzeit (5-Minuten-Schritte), der letzte bis 24:00. Bis zu 13 Punkte je Tag.")),
        pointRows,
        h("div", { class: "add", style: "margin-top:6px" }, addPoint),
        error,
        h("div", { class: "setfoot" },
          h("span", { class: "sub" }, t("Je Tag ein bis zwei Telegramme. Geschrieben wird im Hintergrund, auch wenn die Seite geschlossen wird.")),
          write)),
      erase,
      // A virtual wall thermostat switches by Home Assistant's clock: nothing to set.
      dev.virtual ? null : h("fieldset", {},
        h("legend", {}, t("Uhr des Geräts")),
        h("div", { class: "row" },
          h("span", { class: "grow" }, t("Uhr stellen"), h("span", { class: "hint" },
            t("Das Gerät schaltet sein Wochenprogramm nach seiner eigenen Uhr. Gestellt wird sie auf die Zeit von Home Assistant; das Gerät quittiert."))),
          h("button", {
            class: "action", disabled: this._busy.has(`time:${dev.serial}`) || !dev.device_id,
            onclick: () => this._call(`time:${dev.serial}`, { type: "eq3_max/set_time", device_id: dev.device_id },
              t("Uhr von {name} gestellt.", { name: dev.name })),
          }, this._busy.has(`time:${dev.serial}`) ? t("wird gestellt …") : t("Uhr jetzt stellen")))),
      others.length
        ? h("fieldset", {},
          h("legend", {}, t("Auf andere Thermostate kopieren")),
          hasStored
            ? [
              h("div", { class: "sub", style: "margin:2px 0 6px" },
                t("Mit einem Thermostat verknüpfte Thermostate des Raums bekommen das Programm automatisch mit; je Raum reicht dann ein Gerät.")),
              targetBoxes, h("div", { class: "setfoot" }, copyButton)]
            : h("div", { class: "empty" }, t("Erst ein Programm schreiben, dann lässt es sich kopieren.")))
        : null,
    ];
  }

  // --- Funkmodul ---

  _renderRadio(entry, dev) {
    const rssi = dev.state.rssi_by_radio || {};
    const heard = entry.hub.radios.filter((r) => rssi[r.id] !== undefined);
    const best = heard.length ? heard.reduce((a, b) => (rssi[b.id] > rssi[a.id] ? b : a)).id : null;
    const busy = this._busy.has(`radio:${dev.serial}`);
    return [
      h("div", { class: "notice" },
        t("Alle Funkmodule nutzen dieselbe Zentralen-Adresse. Das zugeordnete Modul sendet die Befehle an das Gerät, empfangen wird über alle. Umstellen sendet nichts an das Gerät und braucht kein Neuanlernen.")),
      h("div", {}, entry.hub.radios.map((radio) => h("div", { class: "row" },
        h("span", { class: "grow" }, h("span", { class: `dot ${radio.connected ? "ok" : ""}`, style: "display:inline-block;margin-right:8px" }), radioLabel(radio)),
        rssiBars(rssi[radio.id]),
        h("span", {}, rssi[radio.id] === undefined ? t("nicht gehört") : `${num(rssi[radio.id])} dBm`),
        radio.id === best && heard.length > 1 ? chip(t("bester Empfang"), "ok") : null,
        dev.radio === radio.id
          ? chip(t("zugeordnet"), "ok")
          : h("button", {
            class: "action",
            disabled: busy || !dev.device_id,
            title: radio.connected ? "" : t("Funkmodul ist gerade nicht verbunden"),
            onclick: () => this._call(`radio:${dev.serial}`,
              { type: "eq3_max/set_radio", device_id: dev.device_id, radio: radio.id },
              t("{name} sendet jetzt über {radio}.", { name: dev.name, radio: radioLabel(radio) })),
          }, t("Zuordnen")),
        h("span", { class: "hint" }, `${radio.connection === "network" ? t("Netzwerk") : t("USB")} · ${radio.target}`)))),
      h("div", { class: "sub", style: "margin-top:6px;color:var(--e3-muted);font-size:12px" },
        t("Empfangswerte stammen aus den letzten Telegrammen des Geräts. Ein Modul, das das Gerät nie gehört hat, erreicht es vermutlich auch beim Senden nicht.")),
    ];
  }

  // --- Verknüpfungen ---

  _linkCall(op, dev, partner) {
    const key = `${op}:${dev.serial}:${partner.serial}`;
    const text = op === "link"
      ? t("Verknüpfung mit {name} beauftragt.", { name: partner.name })
      : t("Lösen von {name} beauftragt.", { name: partner.name });
    return this._call(key, { type: `eq3_max/${op}`, device_id: dev.device_id, partner_device_id: partner.device_id }, text);
  }

  _linkButton(op, dev, partner, label, danger = false) {
    return h("button", {
      class: `action ${danger ? "danger" : ""}`,
      disabled: this._busy.has(`${op}:${dev.serial}:${partner.serial}`) || !partner.device_id || !dev.device_id,
      onclick: (ev) => { ev.stopPropagation(); this._linkCall(op, dev, partner); },
    }, label);
  }

  // --- Virtuelle Geräte ---

  /** Source, changing it, and removing: only for a virtual device (top of the links tab). */
  _renderVirtual(entry, dev) {
    const sourceKey = `vsource:${dev.serial}`;
    const removeKey = `vremove:${dev.serial}`;
    const busy = this._busy.has(sourceKey) || this._busy.has(removeKey) || !dev.device_id;
    const editing = this._sourceEdit && this._sourceEdit.serial === dev.serial;
    const kind = dev.type === "wall_thermostat" ? "wall" : "window";

    let sourceRow;
    if (editing) {
      const options = sourceOptions(this._hass, kind, this._virtualEntities(entry));
      const save = h("button", { class: "action primary" }, t("Speichern"));
      const picker = this._sourcePicker(options, this._sourceEdit, `vsrcedit:${dev.serial}`,
        (valid) => { save.disabled = busy || !valid; });
      save.disabled = busy || !picker.valid();
      const cancel = () => { this._sourceEdit = null; this._render(); };
      save.addEventListener("click", async () => {
        const source = this._sourceEdit.value.trim();
        if (source === dev.source) { cancel(); return; }
        const result = await this._call(sourceKey, { type: "eq3_max/update_virtual", device_id: dev.device_id, source },
          t("Quelle von {name}: {source}", { name: dev.name, source }));
        if (result !== undefined) { this._sourceEdit = null; this._render(); }
      });
      sourceRow = h("div", { class: "vsrc" },
        h("span", { class: "source-edit" }, h("label", { for: picker.id, class: "sub" }, t("Quelle von {name}", { name: dev.name })), picker.nodes),
        h("button", { class: "action", onclick: cancel }, t("Abbrechen")),
        save);
    } else {
      const friendly = entityName(this._hass, dev.source);
      sourceRow = h("div", { class: "vsrc" },
        h("span", { class: "grow" }, h("div", { style: "font-weight:500" }, t("Quelle")),
          h("div", { class: "sub", style: "overflow-wrap:anywhere" }, friendly ? `${friendly} · ${dev.source}` : dev.source || "–")),
        dev.source_ok === false ? chip(t("Quelle nicht verfügbar"), "warn") : null,
        h("button", {
          class: "action", disabled: busy || dev.removing,
          onclick: () => {
            this._sourceEdit = { serial: dev.serial, value: dev.source || "" };
            this._render();
            const input = this.shadowRoot.querySelector(".drawer .source-input");
            if (input) { input.focus(); input.select(); }
          },
        }, t("Ändern")));
    }

    const confirmKey = `vremove:${dev.serial}`;
    const forceKey = `vforce:${dev.serial}`;
    const remove = async (force) => {
      this._confirm = null;
      const message = { type: "eq3_max/remove_virtual", device_id: dev.device_id };
      if (force) message.force = true;
      await this._call(removeKey, message, (res) => (res && res.removed
        ? t("„{name}“ entfernt.", { name: dev.name })
        : t("Wird entfernt, sobald alle verknüpften Geräte das Lösen quittiert haben.")));
    };
    const confirmBox = (text, label, force) => h("div", { class: "confirm" },
      h("div", {}, text),
      h("div", { class: "setfoot" },
        h("button", { class: "action", onclick: () => { this._confirm = null; this._render(); } }, t("Abbrechen")),
        h("button", { class: "action danger", disabled: busy, onclick: () => remove(force) }, label)));

    const removal = dev.removing
      ? [
        h("div", { class: "notice", style: "margin-top:10px" }, t("Wird entfernt, sobald alle verknüpften Geräte das Lösen quittiert haben.")),
        h("div", { class: "setfoot" },
          h("button", { class: "action danger", disabled: busy, onclick: () => { this._confirm = forceKey; this._render(); } },
            t("Trotzdem entfernen"))),
        this._confirm === forceKey
          ? confirmBox(t("Ein Thermostat, das die Verknüpfung noch kennt, sendet danach ins Leere und kann bis zu einer Stunde verstummen."),
            t("Trotzdem entfernen"), true)
          : null,
      ]
      : [
        h("div", { class: "setfoot" },
          h("span", { class: "sub", style: "flex:1" },
            t("Entfernen löst zuerst alle Verknüpfungen; das Gerät verschwindet, sobald die verknüpften Geräte das quittiert haben.")),
          h("button", { class: "action danger", disabled: busy, onclick: () => { this._confirm = confirmKey; this._render(); } },
            t("Entfernen"))),
        this._confirm === confirmKey
          ? confirmBox(t("„{name}“ entfernen? Die verknüpften Geräte bekommen zuerst den Auftrag, die Verknüpfung zu lösen.", { name: dev.name }),
            t("Entfernen"), false)
          : null,
      ];

    return h("fieldset", {},
      h("legend", {}, t("Virtuelles Gerät")),
      sourceRow,
      dev.source_ok === false && !editing
        ? h("div", { class: "sub", style: "margin-top:4px" }, t("Die Quelle meldet gerade keinen verwertbaren Wert; das Gerät sendet so lange nichts."))
        : null,
      removal);
  }

  /** Hints at a virtual wall thermostat's room: a window contact linked only with its
   * thermostats, and a thermostat whose stored week program differs from the room's. */
  _virtualWallHints(entry, dev) {
    const bySerial = new Map(entry.devices.map((d) => [d.serial, d]));
    const mine = new Set(dev.links.partners.map((p) => p.serial));
    for (const item of dev.links.pending) if (item.op !== "remove") mine.add(item.serial);
    const thermostats = dev.links.partners.map((p) => bySerial.get(p.serial)).filter((d) => d && d.type === "heating_thermostat");
    const hints = [];
    if (dev.program_known === false) {
      hints.push(h("div", { class: "notice" },
        t("Für diesen Raum ist noch kein vollständiges Wochenprogramm bekannt. Er läuft deshalb manuell; Automatik ist möglich, sobald hier ein Wochenprogramm geschrieben wurde."),
        h("div", { class: "setfoot" }, h("button", {
          class: "action",
          onclick: () => { this._tab = "week"; this._confirm = null; this._render(); },
        }, t("Wochenprogramm festlegen")))));
    }
    // Addressed room temperature: not while a group id is on its way; across modules
    // without the button (a group cannot help there).
    if (dev.room_form === "addressed" && dev.room_form_reason === "modules") {
      hints.push(h("div", { class: "notice" },
        t("Die Thermostate dieses Raums sind an verschiedenen Funkmodulen; die Temperatur geht an jedes einzeln (je Thermostat etwa 13 s Sendezeit je Stunde), und zeitweise regeln sie auf den eigenen Fühler. Eine Gruppe hilft hier nicht – dafür müssten alle am selben Funkmodul sein.")));
    } else if (dev.room_form === "addressed" && dev.room_form_reason !== "pending") {
      const key = `group:${dev.serial}`;
      hints.push(h("div", { class: "notice" },
        thermostats.length > 1
          ? t("Die Thermostate dieses Raums haben keine gemeinsame Gruppe; die Temperatur geht an jedes einzeln (je Thermostat etwa 13 s Sendezeit je Stunde), und zeitweise regeln sie auf den eigenen Fühler. Eine gemeinsame Gruppe behebt das.")
          : t("Das Thermostat dieses Raums hat keine Gruppen-ID; die Temperatur wird einzeln an es gesendet. Mit einer Gruppen-ID geht sie an die Gruppe, und später verknüpfte Thermostate kommen dazu."),
        h("div", { class: "setfoot" }, h("button", {
          class: "action", disabled: this._busy.has(key) || !dev.device_id,
          onclick: () => this._call(key, { type: "eq3_max/set_group", device_id: dev.device_id, room: true }, (res) =>
            t("Raum bekommt Gruppen-ID {group} ({n} Geräte) – wartet auf Quittung.", { group: res.group, n: res.devices.length })),
        }, t("Für den Raum vergeben")))));
    }
    const seen = new Set();
    for (const thermostat of thermostats) {
      for (const ref of thermostat.links.partners) {
        const contact = bySerial.get(ref.serial);
        if (!contact || contact.type !== "shutter_contact" || mine.has(ref.serial) || seen.has(ref.serial)) continue;
        seen.add(ref.serial);
        hints.push(h("div", { class: "notice" },
          t("{contact} ist mit {thermostat} verknüpft, aber nicht mit diesem Wandthermostat. Damit es bei offenem Fenster die Fenster-auf-Temperatur sendet, den Kontakt auch hier verknüpfen.",
            { contact: nameWithArea(ref), thermostat: thermostat.name }),
          h("div", { class: "setfoot" }, this._linkButton("link", dev, ref, t("Verknüpfen")))));
      }
    }
    // Week program: only where both sides have one stored (the devices do not report it).
    const sig = (profile) => JSON.stringify(WP_DAYS.map((day) =>
      (profile[day] || []).map((p) => [Number(p.temperature), String(p.until || "")])));
    const own = dev.week_profile || {};
    if (Object.keys(own).length) {
      for (const thermostat of thermostats) {
        const theirs = thermostat.week_profile || {};
        if (!Object.keys(theirs).length || sig(theirs) === sig(own)) continue;
        const key = `wp:${dev.serial}:copy:${thermostat.serial}`;
        const writing = (thermostat.week_profile_writing || []).length > 0;
        hints.push(h("div", { class: "notice" },
          t("Das Wochenprogramm von {name} weicht von dem des Wandthermostats ab.", { name: thermostat.name }),
          h("div", { class: "setfoot" }, h("button", {
            class: "action", disabled: this._busy.has(key) || writing || !dev.device_id || !thermostat.device_id,
            onclick: () => this._call(key,
              { type: "eq3_max/copy_week_profile", device_id: dev.device_id, target_device_id: [thermostat.device_id] },
              t("Wochenprogramm des Wandthermostats auf {name} kopiert.", { name: thermostat.name })),
          }, t("Programm des Wandthermostats übernehmen")))));
      }
    }
    return hints;
  }

  _renderLinks(entry, dev) {
    const rows = [];
    for (const partner of dev.links.partners) {
      rows.push(h("div", { class: "row" },
        h("span", { class: "grow" }, nameWithArea(partner)),
        chip(t("verknüpft"), "ok"),
        this._linkButton("unlink", dev, partner, t("Lösen"), true)));
    }
    for (const item of dev.links.pending) {
      const buttons = [];
      if (item.state === "failed" || item.state === "rejected") {
        buttons.push(this._linkButton(item.op === "remove" ? "unlink" : "link", dev, item, t("Erneut senden")));
      }
      if (item.state === "one_sided") buttons.push(this._linkButton("link", dev, item, t("Verknüpfen")));
      if (item.op !== "remove") buttons.push(this._linkButton("unlink", dev, item, t("Lösen"), true));
      // Drop the open request without sending anything (e.g. a refused removal, a partner deleted since).
      if (item.op) {
        const key = `cancel:${dev.serial}:${item.serial}`;
        buttons.push(h("button", {
          class: "action",
          title: t("Verwirft den offenen Auftrag, ohne etwas an die Geräte zu senden."),
          disabled: this._busy.has(key) || !dev.device_id,
          onclick: (ev) => {
            ev.stopPropagation();
            this._call(key, { type: "eq3_max/cancel_link", device_id: dev.device_id, partner: item.serial },
              t("Auftrag für {name} abgebrochen.", { name: item.name }));
          },
        }, t("Auftrag abbrechen")));
      }
      const what = item.op === "remove" ? t("Lösen") : item.op === "add" ? t("Verknüpfen") : null;
      // item.text kommt vom Server auf Deutsch; die bekannten Texte stehen in EN.
      const text = item.text ? t(item.text) : "";
      rows.push(h("div", { class: "row" },
        h("span", { class: "grow" }, nameWithArea(item)),
        chip(LINK_LABELS[item.state] ? t(LINK_LABELS[item.state]) : item.state, LINK_CHIP[item.state] || ""),
        buttons,
        h("span", { class: "hint" }, what ? t("{what}: {text}", { what, text }) : text)));
    }

    const select = h("select", { "data-focus": `cand:${dev.serial}`, "aria-label": t("Partner auswählen") },
      h("option", { value: "" }, dev.candidates.length ? t("Partner auswählen …") : t("kein weiteres Gerät möglich")),
      dev.candidates.map((c) => h("option", { value: c.serial }, nameWithArea(c))));
    if (this._candidate && dev.candidates.some((c) => c.serial === this._candidate)) select.value = this._candidate;
    select.addEventListener("change", () => { this._candidate = select.value; this._render(); });
    const chosen = dev.candidates.find((c) => c.serial === select.value);

    return [
      dev.replace_hint
        ? h("div", { class: "notice" }, t("Ersetzt es ein altes Gerät? Dann beim alten Gerät „Gerät ersetzen“ wählen."))
        : null,
      dev.virtual ? this._renderVirtual(entry, dev) : null,
      dev.virtual && dev.type === "wall_thermostat" ? this._virtualWallHints(entry, dev) : null,
      dev.sleeper && SLEEPER_HINTS[dev.type] ? h("div", { class: "notice" }, t(SLEEPER_HINTS[dev.type])) : null,
      h("div", {},
        rows.length ? rows : h("div", { class: "empty" }, t("Keine Verknüpfungen."))),
      h("div", {},
        h("div", { class: "sub", style: "margin-bottom:6px;font-weight:500" }, t("Partner hinzufügen")),
        h("div", { class: "add" },
          select,
          h("button", {
            class: "action primary",
            disabled: !chosen || this._busy.has(`link:${dev.serial}:${chosen ? chosen.serial : ""}`),
            onclick: async () => {
              if (!chosen) return;
              this._candidate = null;
              await this._linkCall("link", dev, chosen);
            },
          }, t("Verknüpfen"))),
        h("div", { class: "sub", style: "margin-top:6px;color:var(--e3-muted);font-size:12px" },
          t("Zur Auswahl stehen nur Geräte, die sich mit diesem verknüpfen lassen und noch nicht verknüpft oder beauftragt sind.")),
        this._renderAreaLink(dev)),
      dev.config && dev.config.length ? this._renderGroup(dev) : null,
      dev.virtual ? null : this._renderReplace(entry, dev),
    ];
  }

  /** "Gerät ersetzen" (#29): a freshly paired device of the same type takes this one's
   * place; the server names the candidates. */
  _renderReplace(entry, dev) {
    const options = replaceOptions(entry, dev);
    const key = `replace:${dev.serial}`;
    const busy = this._busy.has(key) || !dev.device_id;
    const select = h("select", { "data-focus": `replace:${dev.serial}`, "aria-label": t("Neues Gerät auswählen") },
      h("option", { value: "" }, options.length ? t("Neues Gerät auswählen …") : t("kein passendes neues Gerät")),
      options.map((o) => h("option", { value: o.serial }, o.fresh ? t("{label} · neu", { label: o.label }) : o.label)));
    if (this._replaceWith && options.some((o) => o.serial === this._replaceWith)) select.value = this._replaceWith;
    select.addEventListener("change", () => { this._replaceWith = select.value; this._render(); });
    const chosen = options.length ? entry.devices.find((d) => d.serial === select.value) : null;
    const chosenFresh = !!chosen && options.some((o) => o.serial === chosen.serial && o.fresh);
    const run = async () => {
      this._confirm = null;
      this._replaceWith = null;
      await this._call(key, { type: "eq3_max/replace_device", device_id: dev.device_id, new_device_id: chosen.device_id },
        (result) => {
          const done = t("{old} durch {new} ersetzt – die Integration lädt neu.", { old: dev.name, new: chosen.name });
          if (!result || result.reset == null || result.reset === "acked") return done;
          return `${done} ${t("{old} hat den Werksreset nicht bestätigt; ist es noch angelernt, von Hand zurücksetzen.", { old: dev.name })}`;
        });
    };
    return h("div", { class: "replace" },
      h("div", { class: "sub", style: "margin:14px 0 6px;font-weight:500" }, t("Gerät ersetzen")),
      options.length
        ? h("div", { class: "add" },
          select,
          h("button", { class: "action", disabled: !chosen || busy,
            onclick: () => { this._confirm = key; this._render(); } }, t("Ersetzen …")))
        : null,
      h("div", { class: "sub", style: "margin-top:6px;color:var(--e3-muted);font-size:12px" },
        options.length
          ? t("Für ein defektes oder ausgetauschtes Gerät: Das neue übernimmt alles, Entitäten und Verlauf bleiben.")
          : t("Zuerst das neue Gerät desselben Typs anlernen, dann hier ersetzen.")),
      this._confirm === key && chosen
        ? h("div", { class: "confirm" },
          h("div", {}, t("{old} wird durch {new} ersetzt. {new} übernimmt Name, Bereich, Verknüpfungen, Einstellungen und Wochenprogramm; {old} wird gelöscht.",
            { old: dev.name, new: chosen.name })),
          chosenFresh ? null : h("div", { class: "warn-text", style: "margin-top:6px;color:var(--e3-error)" },
            t("Achtung: {new} wurde nicht in den letzten sieben Tagen angelernt. Seine eigenen Entitäten und sein Verlauf werden gelöscht.",
              { new: chosen.name })),
          h("div", { class: "setfoot" },
            h("button", { class: "action", onclick: () => { this._confirm = null; this._render(); } }, t("Abbrechen")),
            h("button", { class: "action danger", disabled: busy, onclick: run }, t("Ersetzen"))))
        : null);
  }

  _renderAreaLink(dev) {
    const partners = dev.area_candidates || [];
    if (!partners.length) return null;
    const key = `arealink:${dev.serial}`;
    const confirm = this._areaConfirm === dev.serial;
    const busy = this._busy.has(key) || !dev.device_id;
    const run = async () => {
      this._areaConfirm = null;
      for (const partner of partners) {
        await this._call(key, { type: "eq3_max/link", device_id: dev.device_id, partner_device_id: partner.device_id });
      }
      this._showToast(t("{n} Verknüpfungen beauftragt.", { n: partners.length }));
    };
    return h("div", { style: "margin-top:10px" },
      h("button", {
        class: "action", disabled: busy, title: t("Verknüpft dieses Gerät mit allen passenden Geräten, die in Home Assistant im selben Bereich stehen."),
        onclick: () => { this._areaConfirm = confirm ? null : dev.serial; this._render(); },
      }, icon("mdi:link-plus"), " ", t("Mit allen Geräten im Bereich verknüpfen ({n})", { n: partners.length })),
      confirm ? h("div", { class: "confirm" },
        h("div", {}, t("Diese Verknüpfungen werden beauftragt:")),
        h("ul", {}, partners.map((p) => h("li", {}, `${dev.name} ↔ ${p.name}`))),
        h("div", { class: "setfoot" },
          h("button", { class: "action", onclick: () => { this._areaConfirm = null; this._render(); } }, t("Abbrechen")),
          h("button", { class: "action primary", disabled: busy, onclick: run }, t("Verknüpfen")))) : null);
  }

  _renderGroup(dev) {
    const key = `group:${dev.serial}`;
    const busy = this._busy.has(key) || !dev.device_id;
    const input = h("input", {
      type: "number", min: "1", max: "255", step: "1", inputmode: "numeric",
      "data-focus": `group:${dev.serial}`, "aria-label": t("Gruppen-ID"), style: "width:80px",
    });
    input.value = String(dev.pending_group ?? (dev.group || ""));
    const status = [chip(dev.group ? String(dev.group) : t("keine"), dev.group ? "ok" : "")];
    if (dev.pending_group !== null && dev.pending_group !== undefined) {
      status.push(chip(t("ausstehend: {value}", { value: dev.pending_group || t("keine") }), "warn"));
    }
    if (dev.group_failed) status.push(chip(t("nicht quittiert – wird beim nächsten Melden erneut gesendet"), "error"));
    const send = (message, text) => this._call(key, { type: "eq3_max/set_group", device_id: dev.device_id, ...message }, text);
    return h("div", {},
      h("div", { class: "sub", style: "margin:12px 0 6px;font-weight:500" }, t("Gruppen-ID")),
      h("div", { class: "add" },
        status,
        input,
        h("button", {
          class: "action primary", disabled: busy,
          onclick: () => {
            const group = Number(input.value);
            if (!Number.isInteger(group) || group < 1 || group > 255) return;
            send({ group }, t("Gruppen-ID {group} gesendet – wartet auf Quittung.", { group }));
          },
        }, t("Setzen")),
        h("button", {
          class: "action danger", disabled: busy || (!dev.group && !dev.pending_group),
          onclick: () => send({ group: 0 }, t("Gruppen-ID entfernt – wartet auf Quittung.")),
        }, t("Entfernen")),
        h("button", {
          class: "action", disabled: busy,
          onclick: () => send({ room: true }, (res) =>
            t("Raum bekommt Gruppen-ID {group} ({n} Geräte) – wartet auf Quittung.", { group: res.group, n: res.devices.length })),
        }, t("Für den Raum vergeben"))),
      h("div", { class: "sub", style: "margin-top:6px;color:var(--e3-muted);font-size:12px" },
        t("Geräte einer Gruppe übernehmen Stellbefehle gemeinsam. „Für den Raum vergeben“ gibt diesem Thermostat und den mit ihm verknüpften Thermostaten eine gemeinsame freie ID (1–255) und entfernt sie bei allen anderen.")));
  }

  // --- Konfiguration ---

  _draftKey(dev, set) {
    return `${dev.serial}:${set.kind}`;
  }

  _changes(dev, set) {
    const draft = this._drafts[this._draftKey(dev, set)] || {};
    const changes = {};
    for (const item of set.values) {
      if (!(item.key in draft)) continue;
      const raw = draft[item.key];
      const value = item.type === "number" ? Number(String(raw).replace(",", ".")) : this._optionValue(item, raw);
      if (!sameValue(value, effective(item))) changes[item.key] = value;
    }
    return changes;
  }

  _optionValue(item, raw) {
    const opt = item.options.find((o) => String(o.value) === String(raw));
    return opt ? opt.value : raw;
  }

  _valid(item, raw) {
    if (item.type !== "number") return true;
    const value = Number(String(raw).replace(",", "."));
    if (String(raw).trim() === "" || Number.isNaN(value) || value < item.min || value > item.max) return false;
    const steps = (value - item.min) / item.step;
    return Math.abs(steps - Math.round(steps)) < 1e-9;
  }

  _renderConfig(dev) {
    return [
      h("div", { class: "sub", style: "color:var(--e3-muted);font-size:13px" },
        t("Das Gerät übernimmt nur ganze Sätze: Werte ändern und den Satz mit einem Klick senden. Gezeigt wird der zuletzt quittierte Wert; „ausstehend“ heißt gesendet, aber noch nicht quittiert.")),
      dev.config.map((set) => this._renderSet(dev, set)),
      dev.poll_minutes === null || dev.poll_minutes === undefined ? null : this._renderPoll(dev),
    ];
  }

  _helpToggle(scope, key) {
    if (!CONFIG_HELP[key]) return null;
    const id = `${scope}:${key}`;
    return h("button", {
      class: "info-btn", title: t("Erklärung"), "aria-label": t("Erklärung"),
      onclick: (ev) => { ev.stopPropagation(); this._helpOpen = this._helpOpen === id ? null : id; this._render(); },
    }, icon("mdi:information-outline"));
  }

  _renderPoll(dev) {
    const key = `poll:${dev.serial}`;
    const select = h("select", {
      "aria-label": t("Ist-Temperatur abfragen"), disabled: this._busy.has(key) || !dev.device_id,
      onchange: () => this._call(key, { type: "eq3_max/set_poll", device_id: dev.device_id, minutes: Number(select.value) },
        t("Abfrage: {value}", { value: t(POLL_LABELS[Number(select.value)]) })),
    }, Object.entries(POLL_LABELS).map(([v, label]) => h("option", { value: v }, t(label))));
    select.value = String(dev.poll_minutes);
    return h("fieldset", {},
      h("legend", {}, t("Ist-Temperatur abfragen")),
      h("div", { class: "cfg" },
        h("span", { class: "label", title: t(CONFIG_HELP.ist_abfragen) }, t("Ist-Temperatur abfragen"), this._helpToggle(key, "ist_abfragen")),
        h("span", { class: "ctl" }, select),
        this._helpOpen === `${key}:ist_abfragen` ? h("div", { class: "help" }, t(CONFIG_HELP.ist_abfragen)) : null));
  }

  _renderSet(dev, set) {
    const dk = this._draftKey(dev, set);
    const busy = this._busy.has(`cfg:${dk}`);
    const draftOf = () => this._drafts[dk] || {};
    const refs = []; // {item, control, error}

    const rows = set.values.map((item) => {
      const draft = draftOf();
      const current = item.key in draft ? draft[item.key] : effective(item);
      let control;
      if (item.type === "select") {
        control = h("select", { "data-focus": `cfg:${dk}:${item.key}`, "aria-label": configLabel(item) },
          // Noch unbekannt (Anzeige meldet erst das Gerät): Platzhalter statt einer Option.
          (current === null || current === undefined
            ? [h("option", { value: "", disabled: true }, "–")] : [])
            .concat(item.options.map((o) => h("option", { value: String(o.value) }, optionLabel(item, o)))));
      } else {
        control = h("input", {
          type: "number", min: String(item.min), max: String(item.max), step: String(item.step),
          inputmode: "decimal", "data-focus": `cfg:${dk}:${item.key}`, "aria-label": configLabel(item),
        });
      }
      control.value = current === null || current === undefined ? "" : String(current);
      // Nur den Entwurf merken und den Satz vor Ort auffrischen: kein Neuaufbau, der
      // Fokus und Eingabe stören würde.
      control.addEventListener(item.type === "select" ? "change" : "input", () => {
        this._drafts[dk] = { ...draftOf(), [item.key]: control.value };
        if (this._confirm === dk) {
          this._confirm = null;
          confirmBox.replaceChildren();
        }
        update();
      });
      const error = h("span", { style: "color:var(--e3-error)" });
      refs.push({ item, control, error });
      const meta = [chip(SOURCE_LABELS[item.source] ? t(SOURCE_LABELS[item.source]) : item.source || t("unbekannt"),
        item.source === "werksvorgabe" ? "warn" : item.source === "gesetzt" || item.source === "gemeldet" ? "ok" : "info")];
      if (item.pending !== null && item.pending !== undefined) {
        meta.push(chip(t("ausstehend: {value}", { value: formatConfig(item, item.pending) }), "warn"));
        meta.push(h("span", {}, t("quittiert: {value}", { value: formatConfig(item, item.value) })));
      }
      if (item.type === "number") {
        meta.push(h("span", {}, t("{min} … {max}, Schritt {step}", { min: plainNum(item.min), max: plainNum(item.max), step: plainNum(item.step) })));
      }
      meta.push(error);
      return h("div", { class: "cfg" },
        h("span", { class: "label", title: CONFIG_HELP[item.key] ? t(CONFIG_HELP[item.key]) : null },
          configLabel(item), this._helpToggle(dk, item.key)),
        this._helpOpen === `${dk}:${item.key}` && CONFIG_HELP[item.key]
          ? h("div", { class: "help" }, t(CONFIG_HELP[item.key])) : null,
        h("span", { class: "ctl" }, control, item.unit ? h("span", { class: "sub" }, item.unit) : null),
        h("div", { class: "meta" }, meta));
    });

    const status = [];
    if (set.pending) status.push(chip(t("Satz ausstehend"), "warn"));
    if (set.failed) status.push(chip(t("nicht quittiert – wird beim nächsten Melden erneut gesendet"), "error"));

    const count = h("span", { class: "sub" });
    const discard = h("button", {
      class: "action",
      onclick: () => { delete this._drafts[dk]; this._confirm = null; this._render(); },
    }, t("Verwerfen"));
    const send = h("button", { class: "action primary", onclick: () => { this._confirm = dk; this._render(); } }, t("Satz senden"));
    const confirmBox = h("div", {});

    const update = () => {
      const draft = draftOf();
      const changes = this._changes(dev, set);
      let invalid = false;
      for (const { item, control, error } of refs) {
        const bad = item.key in draft && !this._valid(item, draft[item.key]);
        invalid = invalid || bad;
        control.classList.toggle("changed", item.key in changes);
        error.textContent = bad
          ? t("Wert muss zwischen {min} und {max} in Schritten von {step} liegen",
            { min: plainNum(item.min), max: plainNum(item.max), step: plainNum(item.step) })
          : "";
      }
      const n = Object.keys(changes).length;
      count.textContent = n ? t("{n} geändert", { n }) : "";
      discard.style.display = Object.keys(draft).length ? "" : "none";
      send.disabled = !n || invalid || busy || !dev.device_id;
      return { changes, invalid };
    };
    const { changes, invalid } = update();

    if (this._confirm === dk && Object.keys(changes).length && !invalid) {
      const factory = set.values.filter((item) => !(item.key in changes) && item.source === "werksvorgabe" &&
        (item.pending === null || item.pending === undefined));
      confirmBox.append(h("div", { class: "confirm" },
        h("div", {}, t("Satz „{title}“ an {name} senden:", { title: setTitle(set), name: dev.name })),
        h("ul", {}, set.values.filter((item) => item.key in changes).map((item) =>
          h("li", {}, `${configLabel(item)}: ${formatConfig(item, effective(item))} → ${formatConfig(item, changes[item.key])}`))),
        factory.length
          ? h("div", {}, t("Mit dem Satz gehen diese angenommenen Werksvorgaben mit (am Gerät nie gelesen):"),
            h("ul", {}, factory.map((item) => h("li", {}, `${configLabel(item)}: ${formatConfig(item, item.value)}`))))
          : h("div", {}, t("Alle übrigen Werte des Satzes sind bekannt.")),
        h("div", { class: "setfoot" },
          h("button", { class: "action", onclick: () => { this._confirm = null; this._render(); } }, t("Abbrechen")),
          h("button", { class: "action primary", disabled: busy || !dev.device_id, onclick: () => this._sendSet(dev, set, changes) }, t("Senden")))));
    }

    return h("fieldset", {},
      h("legend", {}, setTitle(set)),
      status.length ? h("div", { class: "add", style: "margin-bottom:6px" }, status) : null,
      rows,
      h("div", { class: "setfoot" }, count, discard, send),
      confirmBox);
  }

  async _sendSet(dev, set, changes) {
    const dk = this._draftKey(dev, set);
    const result = await this._call(`cfg:${dk}`,
      { type: "eq3_max/set_config", device_id: dev.device_id, kind: set.kind, values: changes },
      (res) => {
        const labels = set.values.filter((item) => res.factory_keys.includes(item.key)).map(configLabel);
        return t("Satz „{title}“ gesendet – wartet auf Quittung.", { title: setTitle(set) }) +
          (labels.length ? t(" Werksvorgaben mitgesendet: {labels}.", { labels: labels.join(", ") }) : "");
      });
    if (result !== undefined) {
      delete this._drafts[dk];
      this._confirm = null;
      this._render();
    }
  }
}

if (!customElements.get("eq3-max-panel")) customElements.define("eq3-max-panel", Eq3MaxPanel);
