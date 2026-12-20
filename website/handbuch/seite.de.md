# Seite „eQ-3 MAX!“

![Seite „eQ-3 MAX!“: Funkmodule im Kopf, Gerätekarten nach Bereich](../assets/panel-de.png)


Alles aus [Gerätekonfiguration](konfiguration.md) und [Verknüpfungen](verknuepfungen.md) (und das Anlernen) gibt es auch grafisch: Eintrag **„eQ-3 MAX!“** in der
Seitenleiste (nur Administratoren). Auf der Geräteseite des Funkmoduls und jedes Geräts führt
**„Besuchen“** dorthin.

**Kopf:** Name der Zentrale mit Zustand (verbunden / getrennt) und Knopf **„Anlernen (60 s)“**
mit Countdown. Darunter eine Kachel je Funkmodul: USB-Pfad bzw. Netzwerkziel (der Stift neben dem Namen benennt das Modul um), Warteschlange
und Sendezeit der letzten Stunde als Balken (Grenze 36 s; gelb ab der Hälfte, rot ab 80 %).
Ein Klick auf **„Warteschlange N“** klappt die Liste der anstehenden Befehle auf (ab 0.9.3):
Gerät, Art des Befehls und Zustand („wird gesendet“, „wartet auf Sendezeit“, „wartet“), in
Sendereihenfolge. Steht dort „Funkmodul wartet auf Sendezeit“ (ab 0.11.0), hält nicht die
Integration den Befehl zurück, sondern das Funkmodul selbst: Seine Firmware hält die
1-%-Regel ein, die Einstellung „Sendezeit auf 36 s pro Stunde begrenzen“ ändert daran nichts. Die Zahl zählt die wartenden Befehle; der Befehl, der gerade auf Sendung
ist, steht zusätzlich in der Liste.
**„Empfang“** daneben (ab 0.12.0) klappt die Empfangsübersicht auf: alle Geräte, die
schwächsten zuerst, mit Empfangsstärke (bei mehreren Funkmodulen je Modul, ● = zugeordnet) und
einer Bewertung: „nicht gehört“, „schwach“ (unter −85 dBm am besten Modul), „besser über …“
(ein anderes Modul hört das Gerät mindestens 6 dB besser als das zugeordnete) oder „gut“. Die
Zahl der schwachen Geräte steht schon am Link. Ein Klick auf den Namen öffnet das Gerät, bei
mehreren Modulen gleich den Reiter „Funkmodul“ zum Umstellen. So sieht man, wo ein Modul besser
stehen sollte oder ein [zweites Funkmodul](funkmodule.md) hilft.
Eine Leiste mit Kennzahlen zählt Thermostate, gerade heizende Thermostate (Ventil offen),
offene Fenster, schwache Batterien und auffällige Geräte (ausstehend, nicht quittiert,
Funkfehler); was nicht null ist, ist farbig hinterlegt.

**Gerätekarten**, nach HA-Bereich gruppiert („Ohne Bereich“ zuletzt):

| Gerät | Karte zeigt |
|---|---|
| Heizkörperthermostat | Ist → Soll, Modus/Preset, Ventil-Balken |
| Wandthermostat | Ist → Soll, Modus/Preset |
| Fensterkontakt | offen / geschlossen |
| Eco-Taster | – |

Die Symbole der Karten folgen Home Assistant (ab 0.11.0): Ein Symbol, das in den
Einstellungen der Entität gewählt ist, wird übernommen; ein Fensterkontakt, der dort als
„Tür“ oder „Garagentor“ angezeigt wird, erscheint auch hier als Tür bzw. Tor.

Ein Klick auf die Überschrift eines Bereichs klappt ihn ein und wieder auf (ab 0.11.0); das
merkt sich der Browser, am Handy können also andere Bereiche zu sein als am Rechner.
**„Anordnen“** rechts über den Bereichen blendet Pfeilknöpfe ein, mit denen sich Bereiche
und die Geräte darin verschieben lassen. Die Reihenfolge wird je Benutzer in Home Assistant
gespeichert und gilt auf allen Geräten; Neues reiht sich dahinter ein, „Reihenfolge
zurücksetzen“ stellt die alphabetische wieder her.

**Hydraulischer Abgleich:** Ist er in den Optionen eingeschaltet, hat die Seite oben die Reiter
„Geräte“ und „Abgleich“. Im Reiter „Abgleich“ zeigt eine bewegte Grafik das Haus nach Etagen; ein
Klick auf einen Raum zeigt Kennzahlen, Vorschlag für „Ventil maximal“, Begründung, eine Kurve
und die Knöpfe „Übernehmen“ und „Ausnehmen“. Alles dazu steht unter
[Hydraulischer Abgleich](abgleich.md).

![„Anordnen“ am Handy: Pfeile an Bereichen und Geräten, Obergeschoss eingeklappt](../assets/panel-handy-de.png){ width="360" }

**„On“/„Off“ statt 30,5/4,5 °C** (ab 0.9.1): Unter Einstellungen → Geräte & Dienste →
eQ-3 MAX! → Konfigurieren → Einstellungen lässt sich einschalten, dass die Karten die beiden
Grenz-Sollwerte wie das Display der Geräte zeigen. Die Thermostat-Entitäten melden weiter die
Temperatur.

Dazu bei allen: Batterie, RSSI (Balken und dBm), „zuletzt gemeldet“, Zahl der Verknüpfungen
(bei mehreren Funkmodulen auch das Modul). Farbe und Randstreifen zeigen den Zustand:
**orange** = Ventil offen bzw. Fenster offen, **rot** = Batterie schwach, Funkfehler oder nicht
quittiert, ohne Streifen = Ruhe.
Markierungen: **ausstehend** (Befehl, Konfiguration oder Verknüpfung noch nicht quittiert),
**nicht quittiert** (Versuche ausgeschöpft, geht beim nächsten Melden erneut raus),
**Funkfehler**, **Batterie schwach**.

**Klick auf eine Karte** öffnet das Seitenfenster. Oben steht neben dem Gerätetyp der
**Bereich** als Auswahl (ab 0.8.2) – dort lässt er sich direkt setzen, etwa für neu angelernte
Geräte.

- **Verknüpfungen:** jeder Partner mit Zustand — verknüpft · ausstehend · wartet auf Gerät ·
  fehlgeschlagen · abgelehnt · einseitig — darunter der Klartext (z. B. „wartet auf
  Fensterkontakt – bitte Anlerntaste kurz drücken (oder Fenster öffnen und schließen)“). Knöpfe: **Lösen**,
  bei fehlgeschlagenen **Erneut senden**, bei einseitigen **Verknüpfen**.
  **Partner hinzufügen** bietet nur Geräte an, die sich mit diesem verknüpfen lassen und
  noch nicht verknüpft oder beauftragt sind; hinter jedem steht sein Bereich (ab 0.8.1).
  **Mit allen Geräten im Bereich verknüpfen** (ab 0.8.1) verknüpft das Gerät mit allen
  passenden Geräten desselben Home-Assistant-Bereichs und listet vorher auf, was beauftragt wird. Bei Fensterkontakt und Taster steht oben der
  Hinweis, dass Änderungen erst nach dem nächsten Öffnen/Schließen bzw. Drücken rausgehen.
  Ganz unten **Gerät ersetzen** (ab 0.14.0, nicht bei virtuellen Geräten): ein frisch angelerntes
  Gerät desselben Typs wählen, siehe [Gerät ersetzen](anlernen.md#gerat-ersetzen).
- **Konfiguration** (nur Thermostate): Satz **Temperaturen** (komfort, eco, maximal, minimal,
  offset, fenster_temperatur, fenster_dauer), beim Heizkörperthermostat zusätzlich **Ventil**
  (boost_dauer, boost_ventil, entkalkung_tag, entkalkung_stunde, ventil_max, ventil_offset),
  beim Wandthermostat **Ventil** nur mit boost_dauer und zusätzlich **Anzeige**
  (Soll- oder Ist-Temperatur im Display, ab 0.8.0).
  - Je Wert die Quelle (**Homegear** / **Werksvorgabe** / **gemeldet** / **gesetzt**) und, wenn gesendet aber
    nicht quittiert, „ausstehend: <Wert>“ neben dem quittierten. Das steht nur bei Werten, die
    sich vom quittierten unterscheiden; dass der ganze Satz unterwegs ist, zeigt „Satz
    ausstehend“ (die Entitäten führen dagegen jeden Wert des Satzes unter `ausstehend`).
  - Mehrere Werte ändern (geänderte Felder sind blau umrandet, Werte außerhalb des Rasters
    rot mit Hinweis), dann **„Satz senden“**. Die Seite zeigt vorher die Änderungen und die
    **Werksvorgaben, die mitgehen** (nie vom Gerät gelesene Werte) — erst „Senden“ schickt
    den Satz, als **ein** Telegramm. „Verwerfen“ setzt das Formular zurück.
  - Jeder Wert hat einen **Mouseover-Text**, der erklärt, was er am Gerät bewirkt; das **ⓘ**
    daneben klappt dieselbe Erklärung auf (für Handy und Tablet, ab 0.8.0).
  - Beim Heizkörperthermostat darunter **„Ist-Temperatur abfragen“** (aus, alle 15 min … 4 h,
    ab 0.8.0), siehe [Gerätekonfiguration](konfiguration.md#ist-temperatur-abfragen-ab-080).
- **Gruppen-ID** (im Reiter Verknüpfungen, nur Thermostate, ab 0.8.0): aktuelle ID, ausstehende
  ID, **Setzen**, **Entfernen** und **Für den Raum vergeben**, siehe
  [Verknüpfungen](verknuepfungen.md#gruppen-id-ab-080).
- Die Seite aktualisiert sich von selbst. Während man in ein Feld tippt, wartet die
  Aktualisierung, bis man es verlässt.
- **Wochenprogramm** (nur Thermostate, ab 0.6.0): oben die zuletzt quittierten Tage („nicht
  geschrieben“, solange der Tag unbekannt ist; fehlende Tage liest eq3_max ab 0.13.1 vom Gerät), „In den Editor“ übernimmt einen Tag. Darunter der Editor: Tage ankreuzen
  (oder „alle“), Punkte mit Temperatur und Bis-Uhrzeit (der letzte gilt bis 24:00, bis zu 13),
  **„Schreiben“** wartet auf die Quittungen des Geräts. Geschrieben wird im Hintergrund: Die
  Seite darf zwischendurch geschlossen werden, beim nächsten Öffnen steht oben, welche Tage noch
  offen sind, ob das Funkmodul gerade auf Sendezeit wartet (dann dauert eine ganze Woche eine
  Viertelstunde und mehr) oder warum das letzte Schreiben abgebrochen ist. Zuletzt „Auf andere Thermostate
  kopieren“ mit dem gespeicherten Programm. Unter **Löschen** zwei Knöpfe, beide mit Nachfrage und
  für alle sieben Tage: **Werksprogramm schreiben** (das Programm ab Werk) und **Feste Temperatur
  schreiben** (ein Punkt bis 24:00 mit der eingegebenen Temperatur) – ein Thermostat hat immer ein
  Programm, löschen heißt ein neues schreiben.

Die Seite folgt der Sprache des Benutzers in Home Assistant (Deutsch oder Englisch ab 0.7.0, Niederländisch ab 0.12.0; andere Sprachen bekommen Englisch).
Mit mehreren Funkmodulen steht neben „Anlernen“ die Auswahl des Moduls
(siehe [Geräte anlernen](anlernen.md)).

Nicht auf der Seite: Werksreset ([Aktionen](aktionen.md#eq3_maxfactory_reset)) und Namen (wie gewohnt in HA).

Die ganze Seite lässt sich auch in ein eigenes Dashboard holen: [Verwaltungskarte](karte.md#verwaltungskarte).
