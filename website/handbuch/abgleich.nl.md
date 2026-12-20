# Hydraulisch inregelen light

In veel huizen is de ene ruimte in twintig minuten warm en heeft een andere twee uur nodig. Vaak
komt dat gewoon doordat de ene radiator dicht bij de pomp hangt en het meeste water krijgt. Echt
hydraulisch inregelen met voorinstelling op de kleppen, pomp en aanvoertemperatuur is werk voor de
installateur. eq3_max kan iets eenvoudigers: het ziet hoe elke ruimte zich gedraagt en begrenst in
de snelle ruimtes de instelling „klep maximaal”. Dan blijft er meer water over voor de langzame.

Dit is een vuistregel en geen inregeling op warmteverlies. Het **knijpt alleen af**. Een ruimte
die te weinig krijgt, kan niet meer krijgen dan haar klep bij 100 % doorlaat. Staat een ruimte al
helemaal open en blijft ze toch koud, dan zegt de pagina dat en raadt aan de aanvoertemperatuur of
de pomp te laten controleren. Een verkeerd ingestelde radiator, een afgedekte thermostaat of een te
kleine radiator lossen zich zo ook niet op; ze worden alleen zichtbaar.

Voorstel en idee kwamen van Hansjshx in [#30](https://github.com/ma-schmitz/eq3_max/issues/30).

## Inschakelen

Instellingen → Apparaten & diensten → eQ-3 MAX! → Configureren → Instellingen, veld „Hydraulisch
inregelen light”. Er zijn drie standen:

| Stand | Wat er gebeurt |
|---|---|
| Uit (standaard) | Er wordt niets verzameld en niets getoond. |
| Alleen voorstellen | De integratie verzamelt gegevens. Onderaan de pagina „eQ-3 MAX!” verschijnt de sectie „Hydraulisch inregelen”. Er wordt alleen geschreven als je op „Overnemen” drukt en bevestigt. |
| Automatisch | Als „Alleen voorstellen”, maar de integratie schrijft de voorstellen ook zelf, 's nachts en hoogstens één ruimte per nacht. „Overnemen” blijft werken. |

Omschakelen werkt meteen, zonder herstart. Wie van „Automatisch” teruggaat naar „Alleen
voorstellen” of „Uit”, houdt de verzamelde gegevens en het verloop. Al geschreven waarden blijven in
de apparaten staan; „klep maximaal” is altijd terug te zetten in de
[apparaatconfiguratie](konfiguration.md).

In hetzelfde formulier kun je een **buitentemperatuursensor** kiezen (een temperatuurentiteit uit
Home Assistant). Dat is vrijwillig. Daarmee tellen opwarmingen niet als het buiten 15 °C of warmer
is; dan helpt de zon mee en zegt het resultaat weinig.

## Zo pak je het het beste aan

1. Zet de stand op **Alleen voorstellen** en laat het huis een week normaal verwarmen. In die tijd
   staat bij de meeste ruimtes „Leert nog”.
2. Bekijk daarna de voorstellen. Kloppen ze met jouw gevoel welke ruimte te snel en welke te langzaam
   warm wordt? Ruimtes met een kachel, een grote raampartij op het zuiden of een deur die altijd
   open staat, haal je eruit met „Uitsluiten”.
3. Neem losse voorstellen met de hand over en kijk een week. Na een stap tellen voor die ruimte
   alleen de gegevens daarna.
4. Kloppen de voorstellen, dan kun je op **Automatisch** zetten. Het gaat dan langzaam verder: één
   ruimte per nacht, elke ruimte hoogstens één keer per week.

## Het tabblad „Inregelen” op de pagina

![Tabblad „Inregelen” met vier voorbeeldruimtes op twee verdiepingen](../assets/abgleich-en.png)

Zodra het inregelen aanstaat, heeft de pagina „eQ-3 MAX!” bovenaan twee tabbladen: „Apparaten” en
„Inregelen”. De pagina, en dus het tabblad, is alleen voor beheerders. Naast de kop staat de
gekozen stand („Alleen voorstellen” of „Automatisch – één ruimte per nacht”).

Links laat een grafiek zien hoe het warme water door het huis wordt verdeeld. Heb je in Home
Assistant verdiepingen aangemaakt en de ruimtes eraan toegewezen, dan tekent hij een huis in
doorsnede: bovenaan de hoogste verdieping, per verdieping de ruimtes naast elkaar, en een
stijgleiding van de ketel naar elke verdieping. Ruimtes zonder verdieping staan onderaan onder
„Zonder verdieping”. Zonder verdiepingen toont de grafiek in plaats daarvan een leiding van de
ketel naar de ruimtes. De naam van een ruimte is de Home-Assistant-ruimte van de wandthermostaat
of radiatorthermostaat, zonder ruimte de apparaatnaam.

De grafiek beweegt een beetje, zodat je hem zonder legenda kunt lezen. Het water in de leiding naar
een ruimte stroomt breder en sneller naarmate de „klep maximaal” hoger staat. De radiator loopt
sneller vol naarmate de ruimte sneller warm wordt. De kleur van een ruimte zegt wat het inregelen
ervan vindt: oranje is te snel en wordt afgeknepen, blauw is te langzaam en moet meer krijgen,
groen klopt, grijs leert nog of is uitgesloten. Ernaast staat het voorstel als „−10 %” of
„+10 %”. Staat in je besturingssysteem „beweging beperken” aan, dan blijft de grafiek stil.

Een klik op een ruimte toont haar rechts in detail: de apparaten, de kengetallen, de reden, een
kleine grafiek en de knoppen. De grafiek toont de opwarmsnelheid van elke gemeten verwarmingsbeurt
(oranje), „klep maximaal” als treden (blauw) en gestippeld het gemiddelde van het huis. Na een
stap zie je daar of de ruimte daarna echt langzamer of sneller warm werd. Het label „alleen klep”
betekent: de ruimte heeft geen wandthermostaat en wordt alleen op de klep beoordeeld (zie onder);
daarvoor is er geen grafiek.

### Kengetallen

| Weergave | Betekenis |
|---|---|
| Opwarmen: 2,6 K/u · 35 min | Alleen bij ruimtes met wandthermostaat. Mediaan van de laatste opwarmingen: stijging in het eerste uur in kelvin per uur en de tijd tot de doeltemperatuur bereikt was. |
| Gemiddelde klep: 24 % | Hoe ver de kleppen van de ruimte over de dag gemiddeld open stonden (mediaan van de dagen), alleen geteld zolang de doeltemperatuur minstens 15 °C is en het huis verwarmt. |
| Klep max.: 100 % | De huidige „klep maximaal”. Heeft een ruimte meerdere radiatoren met verschillende waarden, dan staat hier de kleinste, bij een voorstel om af te knijpen de grootste. |
| Klep max.: **100 → 90 %** | Er is een voorstel: van 100 naar 90 %. |

### Reden

Onder de kengetallen staat in één zin waarom het inregelen iets voorstelt, waarop het wacht of
waarom het nu niets mag doen. Er kunnen meerdere zinnen samen staan.

| Zin | Betekenis | Wat te doen |
|---|---|---|
| Haalt de doeltemperatuur vaak niet – meer doorstroming. | Meer dan de helft van de opwarmingen haalde de doeltemperatuur niet. | Voorstel overnemen. |
| Warmt duidelijk langzamer op dan de andere ruimtes – meer doorstroming. | Heeft meer dan anderhalf keer zo lang nodig als gemiddeld. | Voorstel overnemen. |
| De klep staat blijvend verder open dan in de andere ruimtes – meer doorstroming. | Gemiddelde klep minstens 60 % en meer dan 1,6 keer het gemiddelde. | Voorstel overnemen. |
| Warmt duidelijk sneller op dan de andere ruimtes – minder doorstroming. | Stijgt in het eerste uur meer dan 1,4 keer zo snel en is in minder dan 60 % van de tijd op temperatuur. | Voorstel overnemen. |
| Ontlast een ruimte die al volledig open staat – minder doorstroming. | Een andere ruimte heeft meer nodig maar staat al op 100 %. Deze ruimte is sneller dan gemiddeld en geeft wat af. | Voorstel overnemen. |
| De klep staat blijvend veel minder open dan in de andere ruimtes – minder doorstroming. | Gemiddelde klep onder de helft van het gemiddelde. | Voorstel overnemen. |
| Staat al op 100 % en krijgt toch te weinig: aanvoertemperatuur of pomp controleren. | Via de klep kan er niet meer bij. | Aanvoertemperatuur of pompstand laten verhogen, radiator ontluchten, controleren of de thermostaat afgedekt is. |
| Klep nauwelijks open: de radiator is ruim voor de ruimte. | Gemiddelde klep onder 8 %. Alleen een hint. | Niets, of bewust afknijpen. |
| Leert nog – 2 opwarmingen, 5 dagen. | Nog niet genoeg gegevens, of minder dan drie vergelijkbare ruimtes. | Afwachten. |
| Klepinstellingen nog niet gelezen – ze worden opgevraagd. | Een apparaat van de ruimte heeft zijn klepset nog niet gemeld. Zonder gelezen waarden zou schrijven boost, ontkalking en correctie op fabriekswaarden zetten. | Afwachten; de integratie vraagt de set op. |
| Uitgesloten van inregelen. | Met „Uitsluiten” eruit gehaald. | „Meenemen” als de ruimte weer mee moet doen. |
| Bevroren: de laatste stappen gingen heen en weer. | Twee stappen in tegengestelde richting binnen 28 dagen. | Ruimte bekijken (raam, kachel, zon?), dan „Bevriezing opheffen” of „Uitsluiten”. |
| Met de hand gewijzigd – de automatische stand wacht 28 dagen. | Iemand heeft „klep maximaal” zelf gewijzigd. | Niets; jouw waarde gaat voor. Met de hand overnemen kan nog steeds. |
| Laatste stap minder dan een week geleden. | De ruimte heeft net een stap gehad. | Afwachten. |
| Prima – geen stap nodig. | De ruimte ligt in lijn met de andere. | Niets. |

### Knoppen

| Knop | Werking |
|---|---|
| Overnemen | Verschijnt als er een voorstel is en niets blokkeert; een wijziging met de hand blokkeert alleen de automatische stand. Na de vraag („‚Klep maximaal’ in … van 100 naar 90 % zetten?”) krijgen de radiatorthermostaten van de ruimte de nieuwe waarde per radio, één telegram per apparaat. Elk apparaat gaat 10 % van zijn eigen waarde uit; een apparaat dat al op de grens staat, krijgt niets. Tot een apparaat bevestigt, staat de instelling zoals elke andere als „in behandeling” op zijn kaart. |
| Uitsluiten / Meenemen | Haalt de ruimte uit het inregelen of er weer in. Een uitgesloten ruimte telt ook in de vergelijking van de andere niet mee. Er wordt niets verzonden; gegevens worden verder verzameld. |
| Bevriezing opheffen | Alleen bij bevroren ruimtes. De ruimte doet weer mee. |

Onder de knoppen staat het verloop: de laatste 20 wijzigingen, nieuwste eerst, met datum,
oud → nieuw, „automatisch” of „met de hand” en de reden.

## De kaart voor het dashboard

![Kaart „eQ-3 MAX! Inregelen” met vier voorbeeldruimtes](../assets/abgleich-karte-en.png)

De kaart „eQ-3 MAX! Inregelen” (`custom:eq3-max-balancing-card`) zet de grafiek op een dashboard,
ook voor gebruikers zonder beheerdersrechten. Hij toont de leiding met alle ruimtes, de
opwarmsnelheid van elke ruimte als balk met het huisgemiddelde als streepje en onderaan het aantal
open voorstellen. Overnemen of uitsluiten kan op de kaart niet. Beheerders komen via „Details” of
een klik op een ruimte in het tabblad „Inregelen” van de pagina, met die ruimte geselecteerd. Staat
het inregelen uit, dan zegt de kaart waar je het aanzet.

```yaml
type: custom:eq3-max-balancing-card
title: Inregelen       # optioneel
layout: auto           # optioneel: pipes (standaard) of auto = huis per verdieping
entry: 01J…            # optioneel: alleen dit item, anders alle
```

De kaart vraagt de waarden elke vijf minuten opnieuw op; ze veranderen toch alleen na verwarmingsbeurten.

## Wat er gemeten wordt

Een ruimte is een MAX!-ruimte: een wandthermostaat met zijn radiatorthermostaten, of een
radiatorthermostaat zonder wandthermostaat op zichzelf. Virtuele wandthermostaten tellen als
echte. Ruimtes zonder radiatorthermostaat komen niet voor, omdat er geen klep is.

Heeft de ruimte een wandthermostaat, dan telt vooral hoe snel ze opwarmt. Een opwarming begint als
de doeltemperatuur met minstens 1 K stijgt, van boven 6 naar minstens 15 °C, terwijl de ruimte
onder de nieuwe doeltemperatuur ligt. Typisch is 's ochtends de sprong van 17 naar 21 °C. De
integratie meet de stijging in het eerste uur en de tijd tot de doeltemperatuur bereikt is,
hoogstens vier uur lang. Er wordt alleen geteld als tegelijk ook andere ruimtes verwarmen, want
alleen dan concurreren de radiatoren om het water. Een raam dat in het halfuur ervoor of tijdens de
opwarming open staat, gooit de opwarming weg, net als boost en een sprong terug van de
raam-open-temperatuur. Na een herstart van Home Assistant vervalt een lopende opwarming; al het
andere blijft.

Zonder wandthermostaat meldt een radiatorthermostaat de ruimtetemperatuur te zelden om opwarmen te
meten. Voor deze ruimtes telt alleen de **gemiddelde klep**: hoe ver de klep over de dag gemiddeld
open staat, zonder de eerste drie uur na het begin van een opwarming, zonder tijden met een open
raam en alleen zolang ook een andere ruimte verwarmt en het buiten (met buitensensor) onder 15 °C
is. Ruimtes met wandthermostaat gebruiken dat ook. Staat de klep van de middelste ruimte minder dan
15 % open, dan verwarmt het huis nauwelijks en rechtvaardigt de gemiddelde klep geen stap.

Elke ruimte wordt vergeleken met de mediaan van de andere, opwarmwaarden alleen onder ruimtes met
wandthermostaat. Daarvoor zijn minstens drie vergelijkbare ruimtes nodig. Gegevens ouder dan een
week tellen niet, en na een wijziging tellen alleen de gegevens daarna. In de zomer, als niets
verwarmt, zijn er dus ook geen voorstellen uit oude gegevens.

## De voorstellen

Een stap is altijd 10 %, en „klep maximaal” blijft tussen 30 en 100 %. Meer doorstroming wordt
voorgesteld als een ruimte haar doeltemperatuur vaak niet haalt, duidelijk langzamer opwarmt dan de
andere of haar klep blijvend veel verder open staat. Minder als ze duidelijk sneller opwarmt of haar
klep blijvend veel minder open staat. Spreken de tekenen elkaar tegen, dan wordt niets voorgesteld.

Staat een ruimte die meer nodig heeft al op 100 %, dan neemt het inregelen in plaats daarvan 10 %
weg bij de ruimtes die sneller zijn dan gemiddeld. Dat helpt de koude ruimte via een omweg.

## Remmen

Er zijn vaste grenzen zodat niets uit de hand loopt:

| Rem | Regel |
|---|---|
| Eén week | Per ruimte hoogstens één stap in 7 dagen, of die nu met de hand is overgenomen of automatisch. |
| Pendelbeveiliging | Gaat een stap binnen 28 dagen de andere kant op dan de vorige, dan wordt de ruimte bevroren en wacht ze op jou. |
| Uw wijziging gaat voor | Wie „klep maximaal” zelf wijzigt, in de apparaatconfiguratie of via een actie, houdt de automatische stand 28 dagen bij de ruimte weg; „Overnemen” met de hand blijft mogelijk. Waarden die bij het [vervangen van een apparaat](anlernen.md) worden teruggeschreven, tellen niet als eigen wijziging; de ruimte houdt haar gegevens en verloop. |
| Alleen gelezen waarden | De klepset (boost, ontkalking, klep maximaal, correctie) gaat altijd samen in één telegram. Zijn die waarden nog niet van het apparaat gelezen, dan wordt niets geschreven, zodat geen echte instelling door een fabriekswaarde wordt vervangen. |
| 's Nachts en zuinig | De automatische stand schrijft alleen tussen 2 en 5 uur (tijdzone van Home Assistant), één ruimte per nacht, en alleen als de radiomodule van de ruimte in het laatste uur minder dan 18 s heeft gezonden, dus minder dan de helft van de toegestane zendtijd. Ruimtes die te weinig warmte krijgen, gaan voor. |

## Sensor warmtevraag

`sensor.eq3_max_waermebedarf` heeft twee attributen voor het inregelen:

| Attribuut | Betekenis |
|---|---|
| `am_limit` | Namen van de radiatorthermostaten waarvan de klep meer dan 10 % open is en op hun „klep maximaal” staat (hoogstens 3 % eronder). |
| `median` | Mediaan van alle klepstanden in %. |

Staan er veel radiatoren op het limiet, dan wijst dat op een te lage aanvoertemperatuur. Een
voorbeeld voor een template: `{{ state_attr('sensor.eq3_max_waermebedarf', 'am_limit') | count }}`.

## Diagnose

De diagnose van de integratie (Apparaten & diensten → eQ-3 MAX! → ⋮ → Diagnose downloaden) bevat
onder `balancing` de stand en de hele tabel met kengetallen, voorstel, blokkade en verloop per
ruimte. De verzamelde gegevens zelf staan in `.storage/eq3_max.balancing.<item>`.

## Veelgestelde vragen

**Waarom staat er na dagen nog overal „Leert nog”?** Er zijn minstens drie ruimtes met gegevens
nodig. Bij opwarmingen betekent dat: drie ruimtes met wandthermostaat waarvan de doeltemperatuur in
het weekprogramma springt terwijl ook andere ruimtes verwarmen. Een huis dat de hele dag dezelfde
temperatuur houdt, levert alleen de gemiddelde klep.

**Een ruimte heeft een houtkachel en wordt daardoor afgeknepen.** Haal haar eruit met
„Uitsluiten”. Een open raam herkent het inregelen zelf, een kachel niet.

**Kan ik terug naar de oude toestand?** In het verloop staat elke oude waarde. Zet „klep maximaal”
terug in de apparaatconfiguratie; de automatische stand laat de ruimte daarna 28 dagen met rust.

**Kost het zendtijd?** Alleen het schrijven: één telegram per radiator en stap, hoogstens één keer
per week per ruimte. Het meten gebruikt alleen wat de apparaten toch al zenden.
