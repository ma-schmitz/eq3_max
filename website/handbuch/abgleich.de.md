# Hydraulischer Abgleich light

In vielen Häusern wird ein Raum in zwanzig Minuten warm und ein anderer braucht zwei Stunden.
Oft liegt das schlicht daran, dass der eine Heizkörper nah an der Pumpe hängt und das meiste
Wasser abbekommt. Ein richtiger hydraulischer Abgleich mit Voreinstellung an den Ventilen,
Pumpe und Vorlauf ist Arbeit für den Heizungsbauer. eq3_max kann aber etwas Einfacheres: Es
sieht, wie sich jeder Raum verhält, und begrenzt bei den schnellen Räumen die Einstellung
„Ventil maximal“. Dann bleibt mehr Wasser für die langsamen übrig.

Das ist eine Faustregel und kein Abgleich nach Heizlast. Der Abgleich **drosselt nur**. Einem
Raum, der zu wenig bekommt, kann er nicht mehr geben, als sein Ventil bei 100 % durchlässt. Steht
ein Raum schon ganz offen und bleibt trotzdem kalt, sagt die Seite das und rät, Vorlauftemperatur
oder Pumpe prüfen zu lassen. Auch ein falsch eingestellter Heizkörper, ein verdecktes Thermostat
oder ein zu kleiner Heizkörper lassen sich so nicht beheben, nur sichtbar machen.

Vorschlag und Idee kamen in [#30](https://github.com/ma-schmitz/eq3_max/issues/30) von Hansjshx.

## Einschalten

Einstellungen → Geräte & Dienste → eQ-3 MAX! → Konfigurieren → Einstellungen, Feld
„Hydraulischer Abgleich light“. Es gibt drei Stellungen:

| Stellung | Was passiert |
|---|---|
| Aus (Vorgabe) | Es wird nichts gesammelt und nichts angezeigt. |
| Nur Vorschläge | Die Integration sammelt Daten. Auf der Seite „eQ-3 MAX!“ erscheint unten der Abschnitt „Hydraulischer Abgleich“. Geschrieben wird nur, wenn Sie auf „Übernehmen“ drücken und die Rückfrage bestätigen. |
| Automatisch | Wie „Nur Vorschläge“, aber die Integration schreibt die Vorschläge zusätzlich selbst, nachts und höchstens einen Raum pro Nacht. „Übernehmen“ geht weiterhin. |

Das Umschalten wirkt sofort, ohne Neustart. Wer von „Automatisch“ auf „Nur Vorschläge“ oder
„Aus“ geht, behält die gesammelten Daten und den Verlauf. Die bisher geschriebenen Werte bleiben
in den Geräten stehen; zurückdrehen lässt sich „Ventil maximal“ jederzeit in der
[Gerätekonfiguration](konfiguration.md).

Im selben Formular lässt sich ein **Außentemperatursensor** wählen (eine Temperatur-Entität aus
Home Assistant). Er ist freiwillig. Mit ihm zählen Aufheizvorgänge nicht, wenn es draußen 15 °C
oder wärmer ist; dann heizt die Sonne mit und das Ergebnis taugt wenig.

## So gehen Sie am besten vor

1. Schalten Sie auf **Nur Vorschläge** und lassen Sie das Haus eine Woche normal heizen. In dieser
   Zeit steht bei den meisten Räumen „Lernt noch“.
2. Sehen Sie sich danach die Vorschläge an. Passen sie zu Ihrem Gefühl, welcher Raum zu schnell
   und welcher zu langsam warm wird? Räume mit Ofen, großer Südfensterfront oder dauernd offener
   Tür nehmen Sie mit „Ausnehmen“ heraus.
3. Übernehmen Sie einzelne Vorschläge von Hand und beobachten Sie eine Woche. Nach einem Schritt
   zählen für diesen Raum nur die Daten danach.
4. Wenn die Vorschläge stimmig sind, können Sie auf **Automatisch** stellen. Dann geht es
   langsam weiter: ein Raum pro Nacht, jeder Raum höchstens einmal pro Woche.

## Der Reiter „Abgleich“ auf der Seite

![Reiter „Abgleich“ mit vier Beispielräumen auf zwei Etagen](../assets/abgleich-de.png)

Sobald der Abgleich eingeschaltet ist, hat die Seite „eQ-3 MAX!“ oben zwei Reiter: „Geräte“ und
„Abgleich“. Die Seite und damit der Reiter sind nur für Administratoren da. Neben der Überschrift
steht die gewählte Stellung („Nur Vorschläge“ oder „Automatisch – ein Raum pro Nacht“).

Links zeigt eine Grafik, wie das warme Wasser im Haus verteilt wird. Haben Sie in Home Assistant
Etagen angelegt und die Bereiche den Etagen zugeordnet, steht dort ein Haus im Schnitt: oben die
höchste Etage, je Etage die Räume nebeneinander, vom Kessel führt ein Steigstrang zu jeder Etage.
Räume, deren Bereich keiner Etage zugeordnet ist, stehen unten unter „Ohne Etage“. Ganz ohne
Etagen zeigt die Grafik stattdessen einen Rohrstrang vom Kessel zu den Räumen. Der Name eines
Raums ist der Home-Assistant-Bereich des Wandthermostats bzw. Heizkörperthermostats, ohne Bereich
der Gerätename.

Die Grafik bewegt sich ein wenig, damit man sie ohne Legende lesen kann. Das Wasser in der
Leitung zu einem Raum fließt umso breiter und schneller, je höher dessen „Ventil maximal“ steht.
Der Heizkörper füllt sich umso schneller, je schneller der Raum warm wird. Die Farbe des Raums
sagt, was der Abgleich von ihm hält: orange heißt zu schnell und wird gedrosselt, blau heißt zu
langsam und soll mehr bekommen, grün passt, grau lernt noch oder ist ausgenommen. Daneben steht
der Vorschlag als „−10 %“ oder „+10 %“. Wer in seinem Betriebssystem „Bewegung reduzieren“
eingeschaltet hat, sieht die Grafik ohne Bewegung.

Ein Klick auf einen Raum zeigt ihn rechts im Detail: die Geräte des Raums, die Kennzahlen, die
Begründung, eine kleine Kurve und die Knöpfe. Die Kurve zeigt die Aufheizrate jedes gemessenen
Heizvorgangs (orange), „Ventil maximal“ als Stufen (blau) und gestrichelt das Mittel des Hauses.
Nach einem Schritt sieht man dort, ob der Raum danach wirklich langsamer oder schneller warm
wurde. Die Marke „nur Ventil“ heißt: Der Raum hat kein Wandthermostat und wird nur nach dem
Ventil beurteilt (siehe unten); für ihn gibt es keine Kurve.

### Kennzahlen

| Anzeige | Bedeutung |
|---|---|
| Aufheizen: 2,6 K/h · 35 min | Nur bei Räumen mit Wandthermostat. Median der letzten Aufheizvorgänge: Anstieg in der ersten Stunde in Kelvin pro Stunde und Zeit, bis das Soll erreicht war. |
| Dauerventil: 24 % | Wie weit die Ventile des Raums über den Tag im Mittel offen standen (Median der Tage), gezählt nur, solange das Soll bei mindestens 15 °C liegt und das Haus heizt. |
| Ventil max.: 100 % | Der aktuelle Wert von „Ventil maximal“. Hat ein Raum mehrere Heizkörper mit unterschiedlichen Werten, steht hier der kleinste, bei einem Vorschlag zum Drosseln der größte. |
| Ventil max.: **100 → 90 %** | Es gibt einen Vorschlag: von 100 auf 90 %. |

### Begründung

Unter den Kennzahlen steht in einem Satz, warum der Abgleich etwas vorschlägt, worauf er wartet
oder warum er gerade nichts tun darf. Mehrere Sätze können zusammen stehen.

| Satz | Bedeutung | Was tun |
|---|---|---|
| Erreicht die Solltemperatur oft nicht – mehr Durchfluss. | Mehr als die Hälfte der Aufheizvorgänge kam nicht ans Soll. | Vorschlag übernehmen. |
| Heizt deutlich langsamer auf als die anderen Räume – mehr Durchfluss. | Braucht mehr als anderthalbmal so lange bis zum Soll wie der Durchschnitt. | Vorschlag übernehmen. |
| Ventil steht dauerhaft weiter offen als in den anderen Räumen – mehr Durchfluss. | Dauerventil mindestens 60 % und mehr als das 1,6-Fache des Durchschnitts. | Vorschlag übernehmen. |
| Heizt deutlich schneller auf als die anderen Räume – weniger Durchfluss. | Steigt in der ersten Stunde um mehr als das 1,4-Fache und ist in weniger als 60 % der Zeit am Soll. | Vorschlag übernehmen. |
| Entlastet einen Raum, der schon ganz offen steht – weniger Durchfluss. | Ein anderer Raum bräuchte mehr, steht aber schon bei 100 %. Dieser Raum ist schneller als der Durchschnitt und gibt etwas ab. | Vorschlag übernehmen. |
| Ventil steht dauerhaft weit weniger offen als in den anderen Räumen – weniger Durchfluss. | Dauerventil unter der Hälfte des Durchschnitts. | Vorschlag übernehmen. |
| Steht schon bei 100 % und bekommt trotzdem zu wenig: Vorlauftemperatur oder Pumpe prüfen. | Mehr geht über das Ventil nicht. | Vorlauf oder Pumpenstufe erhöhen lassen, Heizkörper entlüften, prüfen, ob das Thermostat verdeckt ist. |
| Ventil kaum offen: der Heizkörper ist für den Raum reichlich. | Dauerventil unter 8 %. Nur ein Hinweis. | Nichts, oder bewusst drosseln. |
| Lernt noch – 2 Ereignisse, 5 Tage. | Es gibt noch nicht genug Daten, oder weniger als drei vergleichbare Räume. | Abwarten. |
| Ventil-Einstellungen noch nicht gelesen – sie werden gerade abgefragt. | Ein Gerät des Raums hat seinen Ventil-Satz noch nicht gemeldet. Ohne gelesene Werte würde das Schreiben Boost, Entkalkung und Offset auf Werksvorgaben setzen. | Abwarten, die Integration fragt den Satz ab. |
| Vom Abgleich ausgenommen. | Mit „Ausnehmen“ herausgenommen. | „Einbeziehen“, wenn der Raum wieder mitmachen soll. |
| Eingefroren: die letzten Schritte gingen hin und her. | Zwei Schritte in entgegengesetzte Richtung innerhalb von 28 Tagen. | Raum ansehen (Fenster, Ofen, Sonne?), dann „Einfrieren aufheben“ oder „Ausnehmen“. |
| Von Hand geändert – die Automatik wartet 28 Tage. | Jemand hat „Ventil maximal“ selbst geändert. | Nichts, Ihr Wert hat Vorrang. Von Hand übernehmen können Sie weiterhin. |
| Letzter Schritt vor weniger als einer Woche. | Der Raum hatte gerade einen Schritt. | Abwarten. |
| Passt – kein Schritt nötig. | Der Raum liegt im Rahmen der anderen. | Nichts. |

### Knöpfe

| Knopf | Wirkung |
|---|---|
| Übernehmen | Erscheint, wenn es einen Vorschlag gibt und nichts sperrt; eine Änderung von Hand sperrt nur die Automatik. Nach der Rückfrage („‚Ventil maximal‘ in … von 100 auf 90 % setzen?“) bekommen die Heizkörperthermostate des Raums den neuen Wert per Funk, je Gerät ein Telegramm. Jedes Gerät geht um 10 % von seinem eigenen Wert aus; eines, das schon an der Grenze steht, bekommt nichts. Bis ein Gerät quittiert, steht die Einstellung wie jede andere als „ausstehend“ an seiner Karte. |
| Ausnehmen / Einbeziehen | Nimmt den Raum aus dem Abgleich heraus oder wieder hinein. Ein ausgenommener Raum zählt auch im Vergleich der anderen nicht mit. Es wird nichts gesendet; die Daten werden weiter gesammelt. |
| Einfrieren aufheben | Nur bei eingefrorenen Räumen. Der Raum macht wieder mit. |

Unter den Knöpfen steht der Verlauf: die letzten 20 Änderungen, neueste zuerst, mit Datum,
alt → neu, „automatisch“ oder „von Hand“ und dem Grund.

## Die Kachel fürs Dashboard

![Kachel „eQ-3 MAX! Abgleich“ mit vier Beispielräumen](../assets/abgleich-karte-de.png)

Die Kachel „eQ-3 MAX! Abgleich“ (`custom:eq3-max-balancing-card`) bringt die Grafik auf ein
Dashboard, auch für Nutzer ohne Adminrechte. Sie zeigt den Rohrstrang mit allen Räumen, die
Aufheizrate jedes Raums als Balken mit dem Hausmittel als Strich und unten die Zahl der offenen
Vorschläge. Übernehmen oder ausnehmen kann man auf der Kachel nichts. Administratoren kommen über
„Details“ oder einen Klick auf einen Raum in den Reiter „Abgleich“ der Seite, dort mit diesem Raum
ausgewählt. Ist der Abgleich aus, sagt die Kachel, wo man ihn einschaltet.

```yaml
type: custom:eq3-max-balancing-card
title: Abgleich        # optional
layout: auto           # optional: pipes (Standard) oder auto = Haus nach Etagen
entry: 01J…            # optional: nur dieser Eintrag, sonst alle
```

Die Kachel fragt die Werte alle fünf Minuten neu ab; sie ändern sich ohnehin nur nach Heizvorgängen.

## Was gemessen wird

Ein Raum ist ein MAX!-Raum: ein Wandthermostat mit seinen Heizkörperthermostaten, oder ein
Heizkörperthermostat ohne Wandthermostat für sich allein. Virtuelle Wandthermostate zählen wie
echte. Räume ohne Heizkörperthermostat kommen nicht vor, weil es dort kein Ventil gibt.

Hat der Raum ein Wandthermostat, zählt vor allem, wie schnell er warm wird. Ein Aufheizvorgang
beginnt, wenn der Sollwert um mindestens 1 K steigt, von über 6 auf mindestens 15 °C, und der
Raum dabei unter dem neuen Soll liegt. Typisch ist morgens der Sprung von 17 auf 21 °C. Die
Integration misst den Anstieg in der ersten Stunde und die Zeit, bis das Soll erreicht ist,
höchstens vier Stunden lang. Gezählt wird nur, wenn gleichzeitig auch andere Räume heizen, denn
nur dann konkurrieren die Heizkörper ums Wasser. Ein Fenster, das in der halben Stunde davor oder
währenddessen offen ist, wirft den Vorgang weg, ebenso Boost und ein Sollwertsprung durch die
Fensterabsenkung. Nach einem Neustart von Home Assistant wird ein laufender Vorgang verworfen,
alles andere bleibt.

Ohne Wandthermostat meldet ein Heizkörperthermostat die Raumtemperatur zu selten, um Aufheizen zu
messen. Für diese Räume zählt nur das **Dauerventil**: wie weit das Ventil über den Tag im Mittel
offen steht, ohne die ersten drei Stunden nach einem Aufheizbeginn, ohne Zeiten mit offenem
Fenster und nur, solange auch ein anderer Raum heizt und es draußen (mit Außensensor) unter 15 °C
ist. Räume mit Wandthermostat nutzen das Dauerventil zusätzlich. Steht das Ventil im mittleren
Raum unter 15 %, heizt das Haus kaum, und das Dauerventil begründet keinen Schritt.

Verglichen wird jeder Raum mit dem Median der anderen, Aufheizwerte nur unter Räumen mit
Wandthermostat. Damit das etwas aussagt, braucht es mindestens drei vergleichbare Räume. Daten
älter als eine Woche zählen nicht, und nach einer Änderung zählen nur die Daten danach. Im
Sommer, wenn nichts heizt, gibt es deshalb auch keine Vorschläge aus alten Daten.

## Die Vorschläge

Ein Schritt ist immer 10 %, und „Ventil maximal“ bleibt zwischen 30 und 100 %. Mehr Durchfluss
schlägt der Abgleich vor, wenn ein Raum sein Soll oft nicht erreicht, deutlich langsamer warm
wird als die anderen oder sein Ventil dauernd weit mehr offen steht. Weniger, wenn er deutlich
schneller warm wird oder sein Ventil dauernd viel weniger offen steht. Widersprechen sich die
Zeichen, schlägt er nichts vor.

Steht ein Raum, der mehr bräuchte, schon bei 100 %, nimmt der Abgleich stattdessen den Räumen,
die schneller als der Durchschnitt sind, 10 % weg. Das hilft dem kalten Raum auf dem Umweg.

## Bremsen

Damit nichts davonläuft, gibt es feste Grenzen:

| Bremse | Regel |
|---|---|
| Eine Woche | Je Raum höchstens ein Schritt in 7 Tagen, egal ob von Hand übernommen oder automatisch. |
| Pendelschutz | Geht ein Schritt innerhalb von 28 Tagen in die Gegenrichtung des vorigen, wird der Raum eingefroren und wartet auf Sie. |
| Ihre Änderung hat Vorrang | Wer „Ventil maximal“ selbst ändert, in der Gerätekonfiguration oder über eine Aktion, sperrt den Raum 28 Tage für die Automatik; „Übernehmen“ von Hand bleibt möglich. Werte, die beim [Gerätetausch](anlernen.md) zurückgeschrieben werden, zählen nicht als eigene Änderung; der Raum behält dabei Daten und Verlauf. |
| Nur gelesene Werte | Der Ventil-Satz (Boost, Entkalkung, Ventil maximal, Offset) geht immer zusammen in einem Telegramm. Sind seine Werte noch nicht vom Gerät gelesen, wird nicht geschrieben, damit keine echte Einstellung durch eine Werksvorgabe ersetzt wird. |
| Nachts und sparsam | Die Automatik schreibt nur zwischen 2 und 5 Uhr (Zeitzone von Home Assistant), einen Raum pro Nacht, und nur wenn das Funkmodul des Raums in der letzten Stunde weniger als 18 s gesendet hat, also weniger als die Hälfte der erlaubten Sendezeit. Räume, die zu wenig Wärme bekommen, kommen zuerst dran. |

## Sensor Wärmebedarf

`sensor.eq3_max_waermebedarf` hat zwei Attribute für den Abgleich:

| Attribut | Bedeutung |
|---|---|
| `am_limit` | Namen der Heizkörperthermostate, deren Ventil mehr als 10 % offen ist und an seinem „Ventil maximal“ ansteht (höchstens 3 % darunter). |
| `median` | Median aller Ventilstellungen in %. |

Stehen viele Heizkörper am Limit, ist das ein Hinweis auf zu niedrigen Vorlauf. Ein Beispiel für
eine Vorlage: `{{ state_attr('sensor.eq3_max_waermebedarf', 'am_limit') | count }}`.

## Diagnose

Die Diagnose der Integration (Geräte & Dienste → eQ-3 MAX! → ⋮ → Diagnose herunterladen)
enthält unter `balancing` die Stellung und die ganze Tabelle mit Kennzahlen, Vorschlag, Sperre und
Verlauf je Raum. Die gesammelten Daten selbst liegen in `.storage/eq3_max.balancing.<Eintrag>`.

## Häufige Fragen

**Warum steht nach Tagen noch überall „Lernt noch“?** Es braucht mindestens drei Räume mit
Daten. Bei Aufheizvorgängen heißt das: drei Räume mit Wandthermostat, deren Sollwert im
Wochenprogramm springt, während auch andere Räume heizen. Ein Haus, das den ganzen Tag dieselbe
Temperatur hält, liefert nur das Dauerventil.

**Ein Raum hat einen Kaminofen und wird deshalb gedrosselt.** Nehmen Sie ihn mit „Ausnehmen“
heraus. Ein offenes Fenster erkennt der Abgleich selbst, einen Ofen nicht.

**Kann ich den alten Zustand wiederherstellen?** Im Verlauf steht jeder alte Wert. Setzen Sie
„Ventil maximal“ in der Gerätekonfiguration zurück; die Automatik lässt den Raum danach 28 Tage in Ruhe.

**Kostet das Sendezeit?** Nur das Schreiben, ein Telegramm je Heizkörper und Schritt, und das
höchstens einmal pro Woche und Raum. Das Messen nutzt nur, was die Geräte ohnehin senden.
