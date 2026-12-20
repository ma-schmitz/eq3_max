# Thermostaatkaart

Een eigen dashboardkaart voor MAX!-thermostaten:
`eq3-max-thermostat-card`. Sinds eq3_max 0.11.0 wordt ze met de integratie meegeleverd (daarvoor:
een eigen repository). Ze toont in één oogopslag wat de ingebouwde HA-kaart niet toont –
klepstand, batterij, radio-ontvangst, gekoppeld raam – en laat je instellingen en het
weekprogramma direct in het dashboard wijzigen.

Hetzelfde bestand brengt ook twee kaarten voor het hele huis mee: de [huiskaart](#huiskaart) en de
[beheerkaart](#beheerkaart) – niets extra te installeren.

![Thermostaatkaart, layout compact](../assets/karte/card-kompakt-en-light.png#only-light)
![Thermostaatkaart, layout compact](../assets/karte/card-kompakt-en-dark.png#only-dark)

## Installatie

Er valt niets te installeren: de integratie brengt de kaart mee en zet haar zelf onder
Instellingen → Dashboards → Bronnen (`/eq3_max_static/eq3-max-thermostat-card.js`), bij elke
update in de passende versie. Kaart en integratie delen één versienummer.

Kies in het dashboard **Kaart toevoegen → ‘eQ-3 MAX! Thermostaat’** en kies de thermostaat. Verschijnt
de kaart na een update niet, laad de pagina dan één keer opnieuw in de browser.

!!! note "Bronnen in configuration.yaml"
    Houd je de dashboardbronnen bij in `configuration.yaml` (`resource_mode: yaml`), dan hoef je
    ook niets te doen: de integratie laadt de kaart dan zelf.

!!! info "Kaart tot nu toe via HACS geïnstalleerd?"
    De apart geïnstalleerde kaart blijft in gebruik tot ze verwijderd is; de integratie laadt
    haar eigen kaart er niet bovenop en meldt dit onder Instellingen → Reparaties. Verwijder de
    kaart in HACS (met de hand geïnstalleerd: verwijder het item onder Bronnen en het bestand in
    `/config/www/`), laad daarna de integratie eQ-3 MAX! opnieuw (Home Assistant herstarten
    werkt ook) en laad de browser opnieuw. In de dashboards verandert niets.

```yaml
type: custom:eq3-max-thermostat-card
entity: climate.living_room
layout: kompakt      # kompakt | ring | kachel
name: Living room    # optional, otherwise the device name
show_modes: true     # optional, show the mode buttons
temperature_sensor: sensor.living_room_temperature  # optional
humidity_sensor: sensor.living_room_humidity        # optional
```

Voor MAX!-thermostaten wordt ze voorgesteld onder ‘Community’ in ‘Kaart toevoegen → Op
entiteit’.

### Externe sensoren

Een thermostaat op de radiator meet vaak warmer of kouder dan de kamer. `temperature_sensor`
toont in plaats daarvan een kamersensor als huidige temperatuur; is die niet beschikbaar, dan valt
de kaart terug op de waarde van de thermostaat. `humidity_sensor` toont de luchtvochtigheid.
Beide zijn in de visuele editor te kiezen.

Dit is **alleen weergave**: de thermostaat blijft op zijn eigen sensor regelen. Daarom blijft
zijn waarde klein eronder staan (‘Thermostaat 21,4 °C’, in de ring als tooltip op ‘Nu’) – een
groot verschil verklaart waarom een kamer warmer of kouder wordt dan verwacht.

## Drie layouts

| Layout | Afbeelding | Voor |
|---|---|---|
| `kompakt` (standaard) | ![](../assets/karte/card-kompakt-en-light.png) | dashboardrasters; smalle kaarten tonen de modi als één rij symbolen |
| `ring` | ![](../assets/karte/card-ring-en-light.png) | zoals de HA-thermostaatkaart: **doeltemperatuur instellen door de ring te slepen of erop te tikken**, klepopening binnenin |
| `kachel` (tegel) | ![](../assets/karte/card-kachel-en-light.png) | liggend formaat voor tablets en wandpanelen, klep als verticaal niveau |

## Bediening

- **−/+** wijzigt de doeltemperatuur in stappen van 0,5 °C (4,5–30,5 °C). Een nog niet bevestigde
  doeltemperatuur telt mee, zodat meerdere tikken optellen. In Auto geldt de nieuwe waarde tot het
  volgende schakelpunt, in de handmatige modus blijvend (zie
  [Een thermostaat bedienen](bedienung.md#doeltemperatuur-wijzigen)).
- **Modusknoppen:** Handmatig, Auto (weekprogramma), Comfort, Eco, Boost, Uit. Staat de thermostaat
  op afwezig, dan verschijnt ‘Afwezig tot …’; een modusknop beëindigt dat.
- **Klik op de huidige temperatuur** om de dialoog van Home Assistant met de geschiedenis te
  openen, **klik op de klep** voor de klepgeschiedenis. Tik in de ring op het midden voor de
  geschiedenis; de regels voor luchtvochtigheid en klep openen hun eigen geschiedenis.
  Alleen de boog zelf stelt de doeltemperatuur in (0.1.2+; daarvoor zette een tik op de klep 30,5 °C).
- De kleur van de bediening toont de status: oranje = verwarmt, amber = raam open.
  **Batterij zwak** en **Radiofout** staan als melding met tekst onder de temperatuur (vanaf 0.13.1;
  daarvoor kleurde een rode streep de hele kaart).

## Symbolen

| Symbool | Betekenis |
|---|---|
| raam dicht / open (amber) | gekoppeld raamcontact van het apparaat of zijn kamer – of de eigen raam-open-detectie van de thermostaat |
| batterij / batterijwaarschuwing (rood) | MAX! meldt alleen ‘ok’ of ‘zwak’ |
| signaal 3 / 2 / 1 (amber) / uit (rood) | boven −70 dBm, −70…−85, onder −85 dBm, radiofout (hover: dBm) |
| schakel | gekoppeld (hover: met wie) |
| slot | bedieningsvergrendeling op het apparaat |
| zandloper | opdracht verzonden, nog niet bevestigd |
| ‘2 min geleden’ | wanneer het apparaat voor het laatst heeft gemeld |

**Eigen pictogrammen** (vanaf 0.11.0): de kaart neemt over wat in Home Assistant voor de entiteit
is ingesteld. Een pictogram dat daar voor de thermostaat is gekozen (bijvoorbeeld voor
vloerverwarming), vervangt radiator of thermostaat in de kop van de kaart. Een gekoppeld contact
met de apparaatklasse ‘Deur’ of ‘Garagedeur’ verschijnt als deur of garagedeur en toont ‘Deur
open’; heeft het contact een eigen pictogram, dan wordt dat getoond. Bij meerdere gekoppelde
contacten bepaalt een open contact het pictogram. Beide stel je in bij de instellingen van de
betreffende entiteit (‘Pictogram’ en ‘Weergeven als’).

## Instellingen in de pop-up

Het **tandwiel** opent de instellingen zonder het dashboard te verlaten (op telefoons van
onderen). Elke waarde heeft een hovertekst en een **ⓘ** die de uitleg openklapt.

![Pop-up, tabblad Raam](../assets/karte/popup-temp-en-light.png#only-light)
![Pop-up, tabblad Raam](../assets/karte/popup-temp-en-dark.png#only-dark)

| Tabblad | Inhoud |
|---|---|
| **Temperaturen** | comfort, eco, maximum, minimum, correctie; bij radiatoren ‘Huidige temperatuur opvragen’ |
| **Raam** | raam-open-temperatuur en -duur; welke raamcontacten gekoppeld zijn en hun status |
| **Boost & klep** | boostduur en -opening, ontkalking, klep maximaal/correctie – bij de wandthermostaat **Boost & display** (boostduur, display doel/huidig) |
| **Weekprogramma** | zie hieronder |
| **Info** | batterij, radio per module, laatst gezien, koppelingen, bedieningsvergrendeling, serienummer, firmware |

Gewijzigde waarden worden blauw gemarkeerd en gaan pas uit met **Toepassen** – elke set als één
telegram. Daarna verschijnt ‘Verzonden – wacht op bevestiging’ tot het apparaat bevestigt (‘Door
het apparaat bevestigd’). Waarden die gemarkeerd zijn met **‘geldt voor de kamer’**, geeft eq3_max
door aan de gekoppelde thermostaten.

### Weekprogramma

![Pop-up, weekprogramma](../assets/karte/popup-week-en-light.png#only-light)
![Pop-up, weekprogramma](../assets/karte/popup-week-en-dark.png#only-dark)

- Bovenaan de week als gekleurde balken (blauw = koel, oranje = warm). De apparaten melden hun
  programma niet: getoond wordt wat ze het laatst hebben bevestigd; onbekende dagen zijn grijs.
- Tik op een dag → bewerk zijn periodes (eindtijd in stappen van 5 minuten, temperatuur,
  invoegen, verwijderen). Een onbekende dag begint met het fabrieksprogramma als sjabloon.
- **Voorbeeld:** tijdens het bewerken tonen de balken van de dag en van de gekozen dagen al het
  concept, gestippeld omrand, tot het geschreven of verworpen is.
- **Schrijven naar:** kies de dagen waar het programma naartoe gaat (‘alle’ voor de hele week).
- **Kopiëren van …** laadt de dag van een andere thermostaat in de editor.
- **Gaat ook naar:** eq3_max schrijft het programma ook naar de thermostaten van de kamer.
- Elke dag is één radiotelegram; met weinig resterende zendtijd kan een week een paar minuten
  duren. De voortgang staat in het tabblad (‘schrijft: Di, Wo’).

## Wie mag wat

Temperatuur, modus en presets staan open voor alle gebruikers. Apparaatinstellingen en
weekprogramma's kunnen in de [opties](dienste.md#opties) van eq3_max worden vergrendeld voor
gebruikers zonder beheerdersrechten; de kaart toont hun dan alleen de waarden (‘Alleen
weergave’). De integratie dwingt dit zelf af, dus het geldt ook buiten de kaart.

## Huiskaart

Kies in het dashboard **Kaart toevoegen → ‘eQ-3 MAX! Huis’**. `eq3-max-overview-card` toont alle ruimtes in één oogopslag, geordend naar de ruimtes van Home
Assistant (verdiepingen, dan naam). Elke MAX!-ruimte krijgt één regel met huidige en
doeltemperatuur, modus, klep, open raam, zwakke batterij en radiofout. Leidt een
wandthermostaat de ruimte, dan staat alleen zijn regel er, met de hoogste klep van zijn
radiatoren. Tikken op een regel opent het detailvenster van Home Assistant. Onderaan telt de
kaart hoeveel ruimtes verwarmen, hoeveel ramen open staan en hoeveel batterijen zwak zijn.

Met **Afwezig …** zet je het hele huis of losse ruimtes tot een tijdstip op een vaste
temperatuur (standaard: morgen 18:00 en de afwezigheidstemperatuur uit de opties). De kaart
roept daarvoor `eq3_max.set_away` aan. Zolang thermostaten de opdracht nog niet bevestigd
hebben, staat in de kop ‘nog … open’. Na 10 minuten noemt een melding de ruimtes die nog
ontbreken; de radiomodule blijft zenden. Loopt er een afwezigheid, dan toont de kop ‘Afwezig
tot …’. Tikken daarop wijzigt haar, **beëindigen** zet de afwezige ruimtes terug op automatisch.
Een virtuele wandthermostaat zonder volledig weekprogramma kan geen automatisch en krijgt in
plaats daarvan zijn comforttemperatuur.

```yaml
type: custom:eq3-max-overview-card
title: Verwarming           # optioneel
areas: [woonkamer, badkamer] # optioneel, leeg = alle
show_counts: true           # tellers
show_away: true             # afwezig-knop
```

De kaart heeft geen beheerdersrechten nodig. Voor de standaardwaarde leest ze het attribuut
`abwesend_temperatur` van de thermostaten.

## Beheerkaart

Kies in het dashboard **Kaart toevoegen → ‘eQ-3 MAX! Beheer’**. `eq3-max-panel-card` sluit de pagina ‘eQ-3 MAX!’ (apparaten, koppelen, verbindingen,
radiomodules) in een dashboard in, zonder de eigen kopbalk van de pagina. Ze heeft geen
instellingen:

```yaml
type: custom:eq3-max-panel-card
```

Het best in een weergave van het type ‘Paneel’ (één kaart over de volle breedte). Gebruikers
zonder beheerdersrechten zien alleen de melding ‘alleen voor beheerders’; de pagina en haar
opdrachten blijven voorbehouden aan beheerders.

## Kaart Inregelen

Kies in het dashboard **Kaart toevoegen → ‘eQ-3 MAX! Inregelen’**. `eq3-max-balancing-card` toont
het hydraulisch inregelen als bewegende grafiek en het aantal open voorstellen, ook voor
gebruikers zonder beheerdersrechten. Hij wordt beschreven onder
[Hydraulisch inregelen](abgleich.md#de-kaart-voor-het-dashboard).

```yaml
type: custom:eq3-max-balancing-card
```

## Waar de kaart haar gegevens vandaan haalt

De kaart heeft geen beheerdersrechten en geen eigen instellingen nodig: ze vindt alle entiteiten
van een thermostaat via zijn apparaat (hernoemde entiteiten maken niet uit) en leest raam, kamer,
weekprogramma en rechten uit attributen van de thermostaat (`fenster`, `raum`,
`wochenprogramm`, `wochenprogramm_schreibt`, `wochenprogramm_fehler`, `einstellungen_frei`,
`wochenprogramm_frei`; niet vastgelegd in de recorder). Ze schrijft via de normale entiteiten en
de dienst `eq3_max.set_week_profile`.
