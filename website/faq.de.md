# FAQ

??? question "Das Ventil bleibt bei 0 %, obwohl es kalt ist"
    Der Thermostat steckt nach einem Neustart (etwa einem Batterie-Wackler) im
    Installationsmodus und zeigt „InS“. Am Thermostat die **Boost-Taste** drücken.
    Erkennen lässt sich das in HA so: Ventil 0 %, Ist-Temperatur bewegt sich nicht, keine
    Funkfehler.

??? question "Der Stick empfängt nichts mehr"
    Die Integration öffnet den Port selbst neu und legt bei Dauerproblemen eine
    Reparaturmeldung an. Zuerst den **USB-Port wechseln**: oft bricht die Port-Spannung beim
    Senden ein (siehe [Hardware](loslegen/hardware.md)). Danach den neuen `by-path`-Pfad in
    den Optionen wählen.

??? question "Wer quittiert die Meldungen der Geräte an die Zentrale?"
    Was Geräte an die Zentrale schicken (Fensterkontakt 0x30, Stellbefehl vom
    Wandthermostat 0x40, Taster 0x50), braucht eine Quittung. Bis 0.6.x gab sie die culfw
    selbst (`Za<Adresse>`). Seit 0.7.0 quittiert mit einem USB-Hauptmodul die Integration,
    genau einmal und über das Modul, das die Meldung zuerst geliefert hat; mit einem
    Netzwerk-Hauptmodul weiter dessen Firmware. Ein ESP32 mit CC1101 als Hauptmodul (ab 0.13.0)
    quittiert zusätzlich für die virtuellen Geräte. Warum: siehe
    [Mehrere Funkmodule](handbuch/funkmodule.md). 0x60/0x70 sind Rundsendungen und werden
    nicht quittiert.

??? question "Der Wandthermostat zeigt nur die Soll-Temperatur, das Menü „S-A“ fehlt"
    Solange der Wandthermostat an einer Zentrale angelernt ist (hier am CUL), sperrt er sein
    Konfigurationsmenü; „S-A“ (Soll/Ist umschalten) erscheint dann nicht. Die Zentrale setzt
    die Anzeige per Funk: ab 0.8.0 über `select.…_anzeige` oder auf der Seite „eQ-3 MAX!“ im
    Reiter Konfiguration, Satz **Anzeige** (siehe [Gerätekonfiguration](handbuch/konfiguration.md)).

??? question "Wird der MAX! Zwischenstecker unterstützt?"
    Ab 0.8.0 wird er angelernt und erscheint mit RSSI und „zuletzt gemeldet“, steuern lässt er
    sich noch nicht: Welche Telegramme er schickt, ist nirgends belegt. Seine Telegramme stehen
    im Log („plug adapter, not supported yet“). Ein Mitschnitt als Issue hilft, ihn einzubauen.

??? question "Ein Thermostat steht plötzlich auf 12 °C"
    Meist ist es die **Fenster-auf-Erkennung des Thermostats selbst**: Fällt die gemessene
    Temperatur schnell, nimmt es ein offenes Fenster an und geht für die Fenster-auf-Dauer auf
    die Fenster-auf-Temperatur (ab Werk 12 °C, 15 min), auch ohne Fensterkontakt. Abschalten
    lässt sie sich mit `fenster_dauer` 0 (siehe [Gerätekonfiguration](handbuch/konfiguration.md)).
    Bleiben die 12 °C nach dem Schließen eines Fensters stehen, lohnt ein Blick in die eigenen
    Automationen: Eine Heizungssteuerung, die beim Öffnen einen Schnappschuss nimmt und beim
    Schließen zurückspielt, kann dabei die Fenster-auf-Temperatur wiederherstellen. Beim
    Blueprint „Advanced Heating Control“ hilft dagegen die Option *Legacy restore*.

??? question "Geht das auch mit einem geflashten MAX! Cube?"
    Ja. Mit a-culfw geflasht ist der Cube eines der möglichen Funkmodule (neben nanoCUL und
    ESP32 mit CC1101),
    per Netzwerk (Port 2323) oder per USB; geflashte Cubes laufen in zwei weiteren
    Installationen. Ein Cube mit Original-Firmware wird vorher ausgelesen und geflasht, die
    Geräte bleiben dabei angelernt: [Umstieg vom Cube](umstieg/cube.md). Details zum Funkmodul:
    [Hardware](loslegen/hardware.md).

??? question "eQ-3 hat MAX! eingestellt. Wie lange funktionieren meine Geräte noch?"
    Die Geräte brauchen keine Cloud, nur eine Zentrale; abgeschaltet wurde 2023 nur die Cloud
    für App und Fernzugriff. Was das heißt und welche Wege es gibt:
    [MAX! weiter nutzen](weiter-nutzen.md).

??? question "Ein Thermostat ist defekt – muss ich alles neu einrichten?"
    Nein. Das neue Gerät anlernen und beim alten unter „Gerät ersetzen“ auswählen; Name,
    Einstellungen, Verknüpfungen und Entity-IDs bleiben. Siehe [Gerät ersetzen](handbuch/anlernen.md#gerat-ersetzen).

??? question "Manche Räume werden viel schneller warm als andere"
    Oft nimmt das Wasser den bequemsten Weg durch die schnellen Räume. eq3_max kann die Räume
    vergleichen und die schnellen drosseln: [Hydraulischer Abgleich light](handbuch/abgleich.md).

??? question "Warum dauert ein Stellbefehl manchmal bis zu etwa 13 Sekunden?"
    Jedes Telegramm braucht 1 s Weckpräambel. Kommt die Quittung nicht innerhalb von 3 s,
    wird bis zu dreimal wiederholt. Bei gleichzeitiger Bedienung am Gerät (Wandthermostat,
    Taster) können sich Funktelegramme überlagern.

??? question "Kann ich mehrere Funkmodule gleichzeitig nutzen?"
    Ja, alle mit derselben Zentralen-Adresse. Jedes Gerät sendet über das Modul, dem es
    zugeordnet ist; umstellen geht ohne Neuanlernen. Siehe
    [Mehrere Funkmodule](handbuch/funkmodule.md).
