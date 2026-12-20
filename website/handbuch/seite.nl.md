# De pagina ‘eQ-3 MAX!’

![De pagina ‘eQ-3 MAX!’: radiomodules in de kop, apparaatkaarten per ruimte](../assets/panel-en.png)


Alles uit [Apparaatconfiguratie](konfiguration.md) en [Koppelingen](verknuepfungen.md) (en het inleren) is ook grafisch beschikbaar: het item **‘eQ-3 MAX!’** in de
zijbalk (alleen beheerders). Op de apparaatpagina van de radiomodule en van elk apparaat leidt
**‘Bezoeken’** erheen.

**Kop:** naam van de centrale met haar status (verbonden / verbroken) en de knop
**‘Inleren (60 s)’** met aftelling. Daaronder één tegel per radiomodule: USB-pad of
netwerkdoel (het potlood naast de naam hernoemt de module), wachtrij en de zendtijd van het afgelopen uur als balk (grens 36 s; geel
vanaf de helft, rood vanaf 80 %). Een klik op **‘Wachtrij N’** klapt de lijst met openstaande opdrachten open
(vanaf 0.9.3): apparaat, soort opdracht en status (‘wordt verzonden’, ‘wacht op zendtijd’,
‘wacht’), in verzendvolgorde. ‘radiomodule wacht op zendtijd’ (vanaf 0.11.0) betekent dat niet
de integratie de opdracht tegenhoudt, maar de radiomodule zelf: zijn firmware houdt zich aan
de 1%-regel, en de instelling ‘Zendtijd begrenzen tot 36 s per uur’ verandert daar niets aan. Het getal telt de wachtende opdrachten; de opdracht die in de lucht is,
wordt daarnaast vermeld. **‘Ontvangst’** ernaast (vanaf 0.12.0) klapt het ontvangstoverzicht open:
alle apparaten, zwakste eerst, met signaalsterkte (bij meerdere radiomodules per module, ● =
toegewezen) en een oordeel: ‘niet gehoord’, ‘zwak’ (onder −85 dBm op de beste module), ‘beter via …’
(een andere module hoort het apparaat minstens 6 dB beter dan de toegewezen module) of ‘goed’. Het
aantal zwakke apparaten staat al bij de link. Een klik op de naam opent het apparaat,
bij meerdere modules direct op het tabblad ‘Radiomodule’ om om te schakelen. Zo zie je waar een module
beter geplaatst moet worden of waar een [tweede radiomodule](funkmodule.md) helpt. Een balk met kerncijfers telt thermostaten, thermostaten die
op dit moment verwarmen (klep open), open ramen, zwakke batterijen en apparaten die aandacht vragen (in behandeling,
niet bevestigd, radiofout); alles wat niet nul is, wordt in kleur gemarkeerd.

**Apparaatkaarten**, gegroepeerd per HA-ruimte (‘Zonder ruimte’ als laatste):

| Apparaat | Kaart toont |
|---|---|
| Radiatorthermostaat | huidig → doel, modus/preset, klepbalk |
| Wandthermostaat | huidig → doel, modus/preset |
| Raamcontact | open / dicht |
| Eco-schakelaar | – |

De pictogrammen van de kaarten volgen Home Assistant (vanaf 0.11.0): een pictogram dat in de
instellingen van de entiteit is gekozen, wordt overgenomen; een raamcontact dat daar als ‘Deur’
of ‘Garagedeur’ wordt weergegeven, verschijnt ook hier als deur of garagedeur.

Een klik op de kop van een ruimte klapt die in en weer uit (vanaf 0.11.0); de browser onthoudt
dit, zodat op de telefoon andere ruimtes dicht kunnen zijn dan op de desktop. **‘Ordenen’**
rechtsboven de ruimtes toont pijlknoppen die ruimtes en de apparaten daarin verplaatsen. De
volgorde wordt per gebruiker in Home Assistant opgeslagen en geldt op elk apparaat; nieuwe items
sluiten achteraan aan, en ‘Volgorde herstellen’ brengt de alfabetische terug.

**Hydraulisch inregelen:** is het in de opties ingeschakeld, dan heeft de pagina bovenaan de
tabbladen „Apparaten” en „Inregelen”. In het tabblad „Inregelen” toont een bewegende grafiek het
huis per verdieping; een klik op een ruimte toont kengetallen, een voorstel voor „klep maximaal”,
de reden, een grafiek en de knoppen „Overnemen” en „Uitsluiten”. Alles daarover staat onder
[Hydraulisch inregelen](abgleich.md).

![‘Ordenen’ op een telefoon: pijlen bij ruimtes en apparaten, bovenverdieping ingeklapt](../assets/panel-handy-en.png){ width="360" }

**‘Aan’/‘Uit’ in plaats van 30,5/4,5 °C** (vanaf 0.9.1): onder Instellingen → Apparaten & diensten →
eQ-3 MAX! → Configureren → Instellingen kun je de kaarten de twee grensdoeltemperaturen laten
tonen zoals het display van de apparaten dat doet. De thermostaatentiteiten melden nog steeds
de temperatuur.

Daarnaast op alle kaarten: batterij, RSSI (balk en dBm), ‘laatst gemeld’, aantal koppelingen
(bij meerdere radiomodules ook de module). Kleur en zijstreep tonen de status:
**oranje** = klep open of raam open, **rood** = batterij zwak, radiofout of niet
bevestigd, geen streep = rust.
Markeringen: **in behandeling** (opdracht, configuratie of koppeling nog niet bevestigd),
**niet bevestigd** (pogingen opgebruikt, gaat bij de volgende melding opnieuw uit),
**Radiofout**, **Batterij zwak**.

**Een klik op een kaart** opent het zijpaneel. Naast het apparaattype bovenaan is de **ruimte** een
keuzelijst (vanaf 0.8.2) – stel haar daar direct in, bijv. voor nieuw ingeleerde apparaten.

- **Koppelingen:** elke partner met zijn status — gekoppeld · in behandeling · wacht op apparaat ·
  mislukt · geweigerd · eenzijdig — met de uitleg in gewone taal eronder (bijv. ‘wacht op
  raamcontact – druk kort op de inleerknop (of open en sluit het raam)’). Knoppen: **Ontkoppelen**,
  bij mislukte **Opnieuw verzenden**, bij eenzijdige **Koppelen**.
  **Partner toevoegen** biedt alleen apparaten aan die met dit apparaat te koppelen zijn en nog niet
  gekoppeld of aangevraagd zijn; bij elk staat zijn ruimte (vanaf 0.8.1).
  **Met alle apparaten in de ruimte koppelen** (vanaf 0.8.1) koppelt het apparaat met alle geschikte
  apparaten in dezelfde Home Assistant-ruimte en toont vooraf wat er wordt aangevraagd.
  Bij raamcontacten en schakelaars meldt een opmerking bovenaan dat wijzigingen pas
  uitgaan na het volgende openen/sluiten of indrukken.
  Helemaal onderaan **Apparaat vervangen** (vanaf 0.14.0, niet bij virtuele apparaten): kies een
  vers ingeleerd apparaat van hetzelfde type, zie [Apparaat vervangen](anlernen.md#apparaat-vervangen).
- **Configuratie** (alleen thermostaten): **Temperaturen** instellen (komfort, eco, maximal, minimal,
  offset, fenster_temperatur, fenster_dauer), bij radiatorthermostaten daarnaast **Klep**
  (boost_dauer, boost_ventil, entkalkung_tag, entkalkung_stunde, ventil_max, ventil_offset);
  bij wandthermostaten **Klep** alleen met boost_dauer, plus **Display** (doel- of huidige
  temperatuur op het display, vanaf 0.8.0).
  - Per waarde de herkomst (**Homegear** / **Fabrieksinstelling** / **gemeld** / **ingesteld**) en, als ze
    verzonden maar niet bevestigd is, ‘in behandeling: &lt;waarde&gt;’ naast de bevestigde. Dat verschijnt
    alleen bij waarden die afwijken van de bevestigde; dat de hele set onderweg is, toont
    ‘Set in behandeling’ (de entiteiten daarentegen noemen elke waarde van de set onder `ausstehend`).
  - Wijzig meerdere waarden (gewijzigde velden krijgen een blauwe rand, waarden buiten het raster
    worden rood met een hint), daarna **‘Set verzenden’**. De pagina toont eerst de wijzigingen en
    de **fabrieksinstellingen die meegaan** (waarden die nooit van het apparaat zijn gelezen) — pas
    ‘Verzenden’ verstuurt de set, als **één** telegram. ‘Verwerpen’ zet het formulier terug.
  - Elke waarde heeft een **hovertekst** die uitlegt wat ze op het apparaat doet; de **ⓘ** ernaast
    klapt dezelfde uitleg open (voor telefoons en tablets, vanaf 0.8.0).
  - Bij radiatorthermostaten daaronder **‘Huidige temperatuur opvragen’** (uit, elke 15 min … 4 uur,
    vanaf 0.8.0), zie [Apparaatconfiguratie](konfiguration.md#huidige-temperatuur-opvragen-vanaf-080).
- **Groeps-ID** (op het tabblad Koppelingen, alleen thermostaten, vanaf 0.8.0): huidige ID, ID in
  behandeling, **Instellen**, **Verwijderen** en **Voor de kamer toewijzen**, zie
  [Koppelingen](verknuepfungen.md#groeps-id-vanaf-080).
- De pagina ververst zichzelf. Terwijl je in een veld typt, wacht het verversen tot je het
  verlaat.
- **Weekprogramma** (alleen thermostaten, vanaf 0.6.0): bovenaan de laatst bevestigde dagen
  (‘niet geschreven’ zolang de dag onbekend is; ontbrekende dagen leest eq3_max vanaf 0.13.1 van
  het apparaat), ‘Naar de editor’ neemt een dag over. Daaronder de editor: dagen aanvinken
  (of ‘alle’), punten met temperatuur en eindtijd (het laatste geldt tot 24:00, tot 13),
  **‘Schrijven’** wacht op de bevestigingen van het apparaat. Het schrijven gebeurt op de
  achtergrond: de pagina mag tussendoor gesloten worden; wordt ze weer geopend, dan toont het
  bovenste deel welke dagen nog moeten, of de radiomodule op dit moment op zendtijd wacht (dan
  duurt een hele week een kwartier en meer) of waarom het laatste schrijven werd afgebroken. Als
  laatste ‘Naar andere thermostaten kopiëren’ met het opgeslagen programma. Onder **Wissen** twee
  knoppen, beide met een bevestiging en voor alle zeven dagen: **Fabrieksprogramma schrijven** (het
  programma zoals geleverd) en **Vaste temperatuur schrijven** (één punt tot 24:00 met de
  ingevoerde temperatuur) – een thermostaat heeft altijd een programma, wissen betekent een nieuw
  programma schrijven.

De pagina volgt de taal van de gebruiker in Home Assistant (Duits of Engels vanaf 0.7.0, Nederlands vanaf 0.12.0; andere talen krijgen Engels).
Bij meerdere radiomodules staat de modulekeuze naast ‘Inleren’
(zie [Apparaten inleren](anlernen.md)).

Niet op de pagina: fabrieksreset ([Acties](aktionen.md#eq3_maxfactory_reset)) en namen (zoals gebruikelijk in HA).

De hele pagina kan ook in een eigen dashboard: [beheerkaart](karte.md#beheerkaart).
