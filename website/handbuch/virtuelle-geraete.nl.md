# Virtuele apparaten


Een virtueel apparaat bestaat alleen in Home Assistant, niet als hardware. eq3_max gebruikt het
om zich tegenover je echte radiatorthermostaten als MAX!-apparaat voor te doen, gevoed door een
entiteit die Home Assistant al kent.

| Soort | Bron | Effect |
|---|---|---|
| Virtueel **raamcontact** | een `binary_sensor` (bijvoorbeeld een Zigbee-raamcontact) | de gekoppelde thermostaten krijgen ‘open’ of ‘dicht’ en gaan omlaag naar de raam-open-temperatuur |
| Virtuele **wandthermostaat** | een temperatuur-`sensor` (°F en K worden omgerekend) | de thermostaten van een kamer regelen op deze temperatuur in plaats van op hun eigen sensor, en een doeltemperatuur geldt voor de hele kamer |

**Waarvoor?** Een radiatorthermostaat meet direct bij de radiator, waar het het warmst is. Een
kamersensor die je al hebt (Zigbee, ESPHome, ...) meet beter. Op dezelfde manier kan een
raamcontact dat je al hebt geïnstalleerd de thermostaten direct via de radio laten verlagen,
zonder een tweede MAX!-contact op het raam.

## Aanmaken

Kies op de pagina ‘eQ-3 MAX!’ **‘Virtueel apparaat aanmaken’** (alleen beheerders) en vul in:

1. de **soort** (raamcontact of wandthermostaat),
2. een **naam**,
3. de **bron**: een `binary_sensor` voor het contact, een temperatuur-`sensor` voor de
   wandthermostaat (apparaatklasse temperatuur of eenheid °C, °F of K).

Je kiest geen radiomodule: een virtueel apparaat zendt via de radiomodule van de betreffende
thermostaat en antwoordt via de module die als eerste een telegram heeft gehoord. Is de
hoofdmodule een ESP32 met CC1101, dan bevestigt de ESP zelf. De thermostaten van een virtuele
wandthermostaat moeten aan een radiomodule hangen die via **USB of serieel** is aangesloten of,
vanaf 0.13.0, aan een ESP32-hoofdmodule (zie [Beperkingen](#beperkingen-in-0100)); eq3_max
controleert dit bij het koppelen.

!!! tip "Welke bron?"

    Gebruik een sensor van een apparaat dat regelmatig meldt (Zigbee, ESPHome, ...). Sensoren die
    alleen een nieuwe status schrijven als de waarde verandert (template- of helpersensoren),
    gelden na **3 uur** zonder melding als niet beschikbaar, ook als de temperatuur gewoon niet
    veranderd is.

Het virtuele apparaat verschijnt zoals een gekocht apparaat: als apparaat in Home Assistant, met
een `binary_sensor` (contact) of een `climate`-entiteit (wandthermostaat). Het heeft geen
entiteit voor batterij, signaalsterkte of radiofout.

## Koppelen

**Koppel** het daarna met de thermostaten, precies zoals een gekocht apparaat
([Koppelingen](verknuepfungen.md)): op de pagina ‘eQ-3 MAX!’ op het tabblad Koppelingen, of met
de dienst `eq3_max.link`.

!!! info "De eerste thermostaat bepaalt de kamer"

    De eerste thermostaat die je koppelt, geeft zijn doeltemperatuur, modus, weekprogramma en de
    comfort-, eco- en raaminstellingen door aan de virtuele wandthermostaat, maar alleen zolang de
    virtuele wandthermostaat nog geen eigen doeltemperatuur heeft. Wat je daar al hebt ingevuld
    (het weekprogramma van afzonderlijke dagen, opgeslagen instellingen), blijft staan. Staat de
    thermostaat op dat moment op de raam-open-temperatuur of op boost, dan wordt dat niet de
    doeltemperatuur van de kamer; in plaats daarvan wordt zijn laatste comfortwaarde gebruikt.
    Staat hij in de automatische modus terwijl er geen volledig weekprogramma bekend is, dan
    loopt de kamer handmatig met zijn huidige doeltemperatuur, en wordt ook de thermostaat op
    handmatig gezet (zie [Automatisch](#wat-de-virtuele-wandthermostaat-doet)). Later gekoppelde
    thermostaten krijgen de doeltemperatuur en modus van de kamer. Hun **weekprogramma wordt niet
    ongevraagd overschreven**: de pagina toont een hint en biedt aan het programma van de kamer te
    kopiëren.

!!! warning "Koppel het raamcontact ook met de wandthermostaat"

    Om ‘raam open’ in de kamer te laten werken, koppel je het contact (echt of virtueel) **ook
    met de virtuele wandthermostaat**, niet alleen met de thermostaten. Ontbreekt die koppeling,
    dan toont de pagina een hint.

## Wat de virtuele wandthermostaat doet

**Temperatuur.** De temperatuur van de bron gaat **elke 5 minuten** naar de thermostaten, vast en
op tijd, of ze veranderd is of niet (vanaf 0.10.1 minder vaak bij meer dan twee kamers per
radiomodule, zie [Zendtijd](#zendtijd-hoeveel-kamers-per-radiomodule)). Een thermostaat wacht
iets minder dan **10 minuten** op zijn wandthermostaat; komt er tot dan niets, dan regelt hij op
zijn eigen sensor en toont hij een radiofout tot het volgende telegram aankomt.

Als alle thermostaten van de kamer een groep (een groeps-ID die alle thermostaten van een kamer
delen en die eq3_max bij het koppelen zelf toewijst) en een radiomodule delen, is **één
telegram** (één enkel radiobericht) **voor de hele kamer** genoeg. Anders wordt de temperatuur
na elkaar naar elke thermostaat gestuurd: elke thermostaat heeft dan elke 5 minuten een eigen
telegram nodig, wat ongeveer **13 s per uur per thermostaat** kost. Met meer dan één
thermostaat kan de zendtijd daarvoor krap worden, en regelen ze af en toe op hun eigen sensor.
Geef de kamer dus een gemeenschappelijke groep: de pagina toont bij de virtuele wandthermostaat
een hint en biedt **‘Voor de kamer toewijzen’** aan. Hangen de thermostaten aan verschillende
radiomodules, dan helpt een groep niet; de hint zegt dat dan.

Als een thermostaat de virtuele kamer verlaat (koppeling verwijderd of virtuele wandthermostaat
verwijderd), neemt eq3_max zijn groeps-ID weer weg, tenzij hij nog bij een andere
wandthermostaat hoort.

Een **dalende** temperatuur wordt doorgegeven in stappen van hoogstens **1,0 °C** per telegram.
Een plotselinge daling zou anders de ingebouwde raam-open-detectie van de thermostaat activeren,
en die zou zijn doeltemperatuur verlagen.

**Doeltemperatuur.** Een doeltemperatuur geldt voor de hele kamer:

- Draai je aan het handwiel van één thermostaat, dan bereikt de wijziging na een paar seconden de
  virtuele wandthermostaat en van daaruit de andere thermostaten van de kamer.
- Een doeltemperatuur die in Home Assistant op de virtuele wandthermostaat of op een van zijn
  thermostaten wordt ingesteld, geldt ook voor de hele kamer.

**Automatisch en afwezig.** Elk temperatuurtelegram stelt ook de doeltemperatuur van de
thermostaten in. De automatische modus is daarom alleen mogelijk als de virtuele wandthermostaat
een **volledig weekprogramma** kent, een dat voor alle zeven dagen via eq3_max is geschreven (op
het tabblad Weekprogramma of met `eq3_max.set_week_profile`). Zonder programma loopt de kamer
**handmatig**: Home Assistant biedt Auto niet aan, de pagina toont een hint met
**‘Weekprogramma vastleggen’**, en als iemand op een thermostaat de Auto-knop indrukt, zet
eq3_max hem kort daarna terug op de doeltemperatuur van de kamer (tijdens een afwezigheidsperiode
beëindigt de Auto-knop de afwezigheid voor de hele kamer). Het schrijven van het programma
verandert de modus niet; daarna kun je Auto kiezen.

In de automatische modus volgt de kamer het weekprogramma. Een wijziging aan het handwiel of in
Home Assistant geldt tot het **volgende schakelpunt** van het programma, daarna geldt het
programma weer, zoals bij een echte wandthermostaat; een nieuw geschreven programma heft haar
op. Een afwezigheidsperiode (‘afwezig’ met een eindtijd) werkt ook zonder programma. Ze eindigt
vanzelf op het ingestelde tijdstip; daarna geldt weer wat daarvoor gold: de automatische modus
(met programma) of de handmatige doeltemperatuur van daarvoor.

**Boost.** Een boost op één thermostaat (handwiel of Home Assistant) blijft bij die thermostaat,
zoals bij een echte wandthermostaat; de virtuele wandthermostaat blijft de modus van de kamer
tonen, niet ‘boost’. Een boost op de virtuele wandthermostaat boost **elke** thermostaat van de
kamer; hij eindigt na de boostduur van de thermostaten, uiterlijk na een uur.

**Raam.** Zie hierboven: koppel het contact ook met de virtuele wandthermostaat. Een
raamwijziging gaat **meteen** naar de thermostaten (bij ‘open’ met de raam-open-temperatuur), niet
pas met het volgende 5-minutentelegram; een verdere wijziging binnen dezelfde minuut volgt aan het
eind van die minuut. Hoogstens **12** van zulke directe telegrammen gaan er per uur en per kamer
uit; daarboven draagt het volgende reguliere telegram de raamstatus mee.

**Virtueel raamcontact.** Het stuurt ‘open’ of ‘dicht’ met bevestiging (de thermostaat bevestigt
de ontvangst) naar elke gekoppelde thermostaat. Bevestigt een thermostaat niet, dan wordt de
status **elke 5 minuten** herhaald, na drie mislukkingen op rij **elke 15 minuten**, en één keer
direct zodra de radiomodule na een onderbreking terug is. Twee statuswijzigingen naar dezelfde
thermostaat liggen **minstens één minuut** uit elkaar: een wijziging binnen die minuut gaat aan
het eind ervan uit, en dan alleen de status die op dat moment actueel is. Hoogstens **12
telegrammen per uur** gaan naar elke thermostaat (herhalingen meegeteld); daarboven wacht de
nieuwste status tot er weer ruimte is. Er wordt niets periodiek verzonden. Na een herstart
zendt eq3_max alleen als de status afwijkt van de laatst afgeleverde.

**Bron niet beschikbaar.** Is de bron niet beschikbaar, dan is de `climate`-entiteit of sensor van
het virtuele apparaat niet beschikbaar en wordt er niets verzonden. De instellingen blijven
bruikbaar. Zonder telegrammen valt een thermostaat na iets minder dan 10 minuten vanzelf terug
op zijn eigen sensor. Een temperatuurbron die **3 uur** niet heeft gemeld, geldt ook als niet
beschikbaar (een sensor met een lege batterij blijft vaak gewoon zijn laatste waarde tonen). Een
virtueel raamcontact zonder bron geldt voor de virtuele wandthermostaat als dicht.

**Bron hernoemd.** Krijgt de bronentiteit in Home Assistant een nieuwe entiteit-ID, dan volgt het
virtuele apparaat haar (vanaf 0.11.3). Dat werkt voor hernoemingen terwijl eq3_max draait; wordt
een bron hernoemd of verwijderd terwijl de integratie gestopt is, kies dan op de pagina
‘eQ-3 MAX!’ een nieuwe bron voor het apparaat.

## Zendtijd: hoeveel kamers per radiomodule?

Radio in de 868-MHz-band mag per apparaat maar **1 % van de tijd** zenden, dat is **36 seconden
per uur per radiomodule**. Met zijn telegram elke 5 minuten heeft een virtuele wandthermostaat
ongeveer **13 s per uur** nodig. Met de optie **‘Zendtijd begrenzen tot 36 s per uur’**
ingeschakeld blijft er per uur 10 s vrij voor opdrachten, en een temperatuurtelegram dat deze
reserve zou aanspreken, wordt overgeslagen; zonder de optie beslist de radiomodule zelf.

**Vanaf 0.10.1 past eq3_max het ritme aan het aantal kamers aan.** Tot twee kamers per
radiomodule blijft het bij 5 minuten. Bij meer kamers vertraagt het ritme van alle kamers van die
module naar verhouding, tot hoogstens 8 minuten:

| Kamers per radiomodule | Ritme | Zendtijd per uur |
|---|---|---|
| 1 | 5 min | ongeveer 13 s |
| 2 | 5 min | ongeveer 27 s |
| 3 | 7,5 min | ongeveer 27 s |
| 4 en meer | 8 min | 33 s en meer: past niet meer |

Een kamer zonder gemeenschappelijke groep (één voor één aangesproken) telt één keer per
thermostaat. Het tragere ritme heeft een prijs: een thermostaat wacht iets minder dan 10 minuten
op zijn wandthermostaat. Gaat er bij 7,5 minuten een telegram verloren, dan regelt hij tot het
volgende op zijn eigen sensor.

**Vuistregel: één radiomodule is genoeg voor drie virtuele wandthermostaten, ruim voor twee.**
Verdeel meer kamers over meerdere radiomodules ([Meerdere radiomodules](funkmodule.md)).

!!! note "Lange opdrachten verdringen de temperatuur"

    Een lange opdracht, bijvoorbeeld een weekprogramma naar drie thermostaten schrijven (dat meer
    nodig heeft dan de 36 s van een uur), kan een kamer tot ongeveer **een uur** zonder
    temperatuurtelegrammen laten. De thermostaten regelen dan op hun eigen sensor en keren daarna
    terug naar de kamersensor.

**Stille radiatorthermostaten (vanaf 0.14.0).** Laat een radiatorthermostaat de
kamertemperatuur drie keer achter elkaar onbeantwoord (batterij leeg, buiten bereik), dan krijgt
hij die nog maar na 10, dan 20, dan elke 30 minuten. Elk van deze telegrammen kost meer dan een
seconde van de 36 s per uur. De andere thermostaten van de kamer houden hun ritme. Zodra het
apparaat weer iets zendt, is het meteen terug. Het log meldt beide, de diagnose noemt de
apparaten onder `silent_room_mates`.

## Beperkingen in 0.10.0

- De **thermostaten** die je met een virtuele wandthermostaat koppelt, moeten aan een radiomodule
  hangen die via **USB of serieel** is aangesloten, niet aan een netwerkmodule (bijvoorbeeld een
  geflashte MAX! Cube); anders weigert eq3_max de koppeling. Het virtuele **raamcontact** werkt met
  elke module.
  **Vanaf 0.13.0** geldt een uitzondering: is de **hoofdmodule een ESP32-radiomodule** (component
  `eq3_max_radio`), dan antwoordt die zelf voor de virtuele apparaten, ook via wifi. De thermostaten
  van een virtuele wandthermostaat moeten dan aan de **hoofdmodule** hangen.
- Een virtuele wandthermostaat heeft **geen eco-schakelaar**.
- Een thermostaat kan maar **één** wandthermostaat hebben (echt of virtueel).

## Als Home Assistant niet draait

Zolang Home Assistant niet draait, antwoordt niemand voor de virtuele wandthermostaat. Hetzelfde
geldt zolang de integratie niet geladen is (radiomodule ontbreekt, integratie uitgeschakeld of
wordt opnieuw geladen). De thermostaten **blijven verwarmen**, na iets minder dan 10 minuten met
hun eigen sensor. Een wijziging van de doeltemperatuur aan het handwiel in die tijd kost de
thermostaat wel zendtijd: in het slechtste geval (binnen ongeveer de eerste 10 minuten van de
uitval) herhaalt hij ongeveer **16 minuten** lang en zwijgt hij daarna tot **een uur** lang. Hij
blijft intussen verwarmen. Er is geen technische oplossing.

## Verwijderen

- **‘Verwijderen’** verwijdert eerst de koppelingen bij de thermostaten. Het virtuele apparaat
  blijft zichtbaar als **‘wordt verwijderd’** en blijft antwoorden tot elk gekoppeld apparaat
  het heeft bevestigd.
- **‘Toch verwijderen’** verwijdert het meteen. Een thermostaat die de koppeling nog kent, zendt
  daarna in het niets en kan tot **een uur** lang zwijgen.
- Hetzelfde geldt als je een virtueel apparaat verwijdert terwijl de integratie is
  uitgeschakeld: het wordt meteen verwijderd, met hetzelfde gevolg.

!!! warning "Voordat je teruggaat naar een oudere versie"

    Verwijder alle virtuele apparaten voordat je teruggaat naar een versie ouder dan 0.10.0. Een
    oudere versie houdt ze voor echte apparaten op een adres waar niemand antwoordt.

!!! tip "Heb geduld"

    Kies ‘Verwijderen’ en wacht tot het apparaat verdwijnt. ‘Toch verwijderen’ is bedoeld voor het
    geval dat een thermostaat blijvend onbereikbaar is (kapot, verwijderd, geen batterij).
    Een virtueel apparaat verwijderen terwijl de integratie is uitgeschakeld, verwijdert het ook
    meteen, met hetzelfde gevolg.
