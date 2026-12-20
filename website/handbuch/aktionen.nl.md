# Acties en automatiseringen

Alles wat je met eq3_max vanuit automatiseringen, scripts en de ontwikkelhulpmiddelen kunt doen:
de acties van de integratie, de standaardacties van Home Assistant op MAX!-apparaten, de
instellingsentiteiten en de triggers. Kant-en-klare voorbeelden staan aan het eind.

Elke actie kun je uitproberen onder **Ontwikkelhulpmiddelen → Acties**. Heb je geen apparaat-ID
bij de hand: kies het apparaat in de visuele editor en schakel dan over naar ‘Bewerken in YAML’ –
daar staat de ID.

## Overzicht

| Actie | Waarvoor | Wie mag | Wacht op het apparaat |
|---|---|---|---|
| [`climate.set_temperature`](#climateset_temperature) | doeltemperatuur, optioneel met modus | iedereen | nee |
| [`climate.set_hvac_mode`](#climateset_hvac_mode) | verwarmen, auto, uit | iedereen | nee |
| [`climate.set_preset_mode`](#climateset_preset_mode) | comfort, eco, boost, afwezig, geen | iedereen | nee |
| [`climate.turn_on` / `turn_off`](#climateturn_on-en-climateturn_off) | verwarmen of uit | iedereen | nee |
| [`eq3_max.set_away`](#eq3_maxset_away) | vaste temperatuur tot een tijdstip | iedereen | nee |
| [`eq3_max.set_week_profile`](#eq3_maxset_week_profile) | weekprogramma schrijven | optie¹ | **ja** |
| [`eq3_max.copy_week_profile`](#eq3_maxcopy_week_profile) | weekprogramma kopiëren | optie¹ | **ja** |
| [`eq3_max.set_time`](#eq3_maxset_time) | klok van de thermostaten instellen | iedereen | **ja** |
| [`eq3_max.import_week_profile`](#eq3_maximport_week_profile) | weekprogramma's overnemen uit een exportbestand (vanaf 0.11.4) | beheerders | – (verzendt niets) |
| [`eq3_max.link`](#eq3_maxlink) | apparaten koppelen | beheerders | nee |
| [`eq3_max.unlink`](#eq3_maxunlink) | koppeling verwijderen | beheerders | nee |
| [`eq3_max.cancel_link`](#eq3_maxcancel_link) | openstaande koppelingsopdracht verwerpen | beheerders | – (verzendt niets) |
| [`eq3_max.factory_reset`](#eq3_maxfactory_reset) | fabrieksreset, apparaat verwijderen | beheerders | **ja** |
| [`number.set_value` / `select.select_option`](#instellingsentiteiten) | apparaatconfiguratie | optie² | nee |
| [`select.select_option` (radiomodule)](#van-radiomodule-wisselen) | apparaat aan een radiomodule toewijzen | beheerders | nee |
| [`button.press` (inleren)](#inleren) | inleren 60 s openen | beheerders | nee |

¹ ‘Gebruikers zonder beheerdersrechten mogen weekprogramma's wijzigen’, ² ‘… mogen
apparaatinstellingen wijzigen’ (beide standaard aan). Automatiseringen die door hun trigger
worden gestart, mogen altijd alles; details onder
[Wie mag wat](dienste.md#wie-mag-wat-vanaf-080).

**‘Wacht niet op het apparaat’** betekent: de actie zet de opdracht in de wachtrij en keert
meteen terug. De thermostaat bevestigt hem seconden later; tot dan staat de waarde in het
attribuut `ausstehend`. Zonder bevestiging wordt hij tot drie keer herhaald, daarna gaat
`binary_sensor.…_funkfehler` aan en gaat de opdracht bij de volgende melding van het apparaat
opnieuw de deur uit (zie [Opdrachten en bevestigingen](bedienung.md#opdrachten-en-bevestigingen)).
De actie zelf mislukt alleen bij ongeldige invoer of ontbrekende rechten.

**‘Wacht op het apparaat’** betekent: de actie eindigt pas als elk genoemd apparaat heeft
bevestigd, en meldt een fout als er een weigert of niet antwoordt. Een automatisering staat zo
lang stil – bij een weekprogramma en weinig zendtijd kan dat minuten duren.

## Een thermostaat aansturen

Alle acties in deze sectie hebben een eq3_max-`climate`-entiteit als doel (radiator- of
wandthermostaat, ook een virtuele wandthermostaat).

### `climate.set_temperature`

| Veld | Verplicht | Waarden |
|---|---|---|
| `temperature` | ja (tenzij alleen `hvac_mode`) | 4,5 tot 30,5 °C in stappen van 0,5; 4,5 = uit, 30,5 = volledig open |
| `hvac_mode` | nee | `heat`, `auto`, `off` |

Wat er gebeurt, hangt af van de modus:

| Aanroep | Effect op de thermostaat |
|---|---|
| alleen `temperature`, thermostaat in **auto** | geldt tot het volgende schakelpunt, daarna weer het programma |
| alleen `temperature`, thermostaat in **heat** | geldt blijvend |
| alleen `temperature`, thermostaat in **afwezig** | beëindigt afwezig, geldt blijvend |
| `temperature` + `hvac_mode: heat` | blijvend, schakelt naar heat |
| `temperature` + `hvac_mode: auto` | terug naar het programma, de temperatuur blijft tot het volgende schakelpunt |
| `hvac_mode: off` (met of zonder temperatuur) | uit (4,5 °C) |

```yaml
action: climate.set_temperature
target:
  entity_id: climate.ht_living_room
data:
  temperature: 21.5
  hvac_mode: heat
```

Meerdere snelle aanroepen naar dezelfde thermostaat verzenden alleen de laatste toestand. Een
wijziging in de modus auto die tot het schakelpunt niet is bevestigd, vervalt; de thermostaat
volgt dan zijn programma.

### `climate.set_hvac_mode`

| `hvac_mode` | Effect |
|---|---|
| `heat` | verwarmen met de huidige doeltemperatuur; komend van uit, afwezig of boost met de laatst handmatig ingestelde waarde |
| `auto` | auto: de thermostaat volgt zijn weekprogramma |
| `off` | uit (handmatig 4,5 °C, vorstbeveiliging) |

Een virtuele wandthermostaat biedt `auto` pas aan als er een volledig weekprogramma naar is
geschreven.

```yaml
action: climate.set_hvac_mode
target:
  entity_id: climate.ht_living_room
data:
  hvac_mode: auto
```

### `climate.set_preset_mode`

| `preset_mode` | Effect |
|---|---|
| `comfort` | comforttemperatuur uit de apparaatconfiguratie; in auto tot het volgende schakelpunt |
| `eco` | eco-temperatuur uit de apparaatconfiguratie; in auto tot het volgende schakelpunt |
| `boost` | klep wijd open voor de boostduur, daarna terug |
| `away` | afwezigheidstemperatuur uit de opties voor de afwezigheidsduur (standaard 18 °C, 24 u) |
| `none` | beëindigt afwezig of boost (terug naar de laatste handmatige waarde); in auto terug naar het gewone programma |

```yaml
action: climate.set_preset_mode
target:
  entity_id: climate.ht_bathroom
data:
  preset_mode: boost
```

Zonder bekende comfort- of eco-temperatuur melden `comfort`/`eco` ‘Ongeldige waarde’; stel de
waarden eenmaal in onder [Apparaatconfiguratie](konfiguration.md).

### `climate.turn_on` en `climate.turn_off`

`turn_off` is `hvac_mode: off`, `turn_on` is `hvac_mode: heat` (zie hierboven).

### `eq3_max.set_away`

Een vaste temperatuur tot een tijdstip; daarna keert de thermostaat **uit zichzelf** terug naar
zijn vorige modus – ook als Home Assistant dan niet draait. Handig voor de vakantie.

| Veld | Verplicht | Waarden |
|---|---|---|
| doel | ja | een of meer eq3_max-`climate`-entiteiten |
| `until` | ja | datum en tijd; **naar boven** afgerond op het volgende hele of halve uur, moet daarna in de toekomst liggen |
| `temperature` | nee | 4,5 tot 30,5 °C; zonder waarde de afwezigheidstemperatuur uit de opties |

```yaml
action: eq3_max.set_away
target:
  entity_id:
    - climate.ht_living_room
    - climate.ht_kitchen
data:
  temperature: 16
  until: "2026-12-27 18:00:00"
```

Het attribuut `bis` van de thermostaat toont de eindtijd zodra het apparaat die meldt. Eerder
beëindigen: `climate.set_preset_mode` met `none` of `climate.set_hvac_mode` met `heat`/`auto`.

## Weekprogramma en klok

### `eq3_max.set_week_profile`

Schrijft hele dagen van het weekprogramma naar een of meer thermostaten. Het apparaat volgt het
programma in de modus **auto**.

| Veld | Verplicht | Waarden |
|---|---|---|
| `device_id` | ja | een of meer thermostaten (radiator-, wand-, virtuele wandthermostaat) |
| `weekday` | ja | een of meer dagen: `saturday` … `friday` of Duits `Samstag` … `Freitag`, of `all`/`alle`; hoofd- en kleine letters maken niet uit |
| `profile` | ja | 1 tot 13 punten `{temperature, until}`; elk geldt **tot** zijn tijd |
| `force` | nee | `true`: ook dagen schrijven die het apparaat al precies zo heeft |

Regels voor `profile`:

- `until` als `hh:mm`, in stappen van 5 minuten, oplopend; bij het laatste punt weglaten of
  `24:00` gebruiken (het geldt tot middernacht).
- `temperature` 4,5 tot 30,5 °C in stappen van 0,5.
- Een tijd zonder aanhalingstekens (`until: 06:00`) leest YAML als getal; dat werkt ook.

```yaml
action: eq3_max.set_week_profile
data:
  device_id: <wall thermostat living room>
  weekday: [monday, tuesday, wednesday, thursday, friday]
  profile:
    - {temperature: 17, until: "06:00"}
    - {temperature: 21, until: "08:30"}
    - {temperature: 18, until: "16:00"}
    - {temperature: 21, until: "22:30"}
    - {temperature: 17}
```

Goed om te weten:

- **De hele kamer krijgt het programma.** Is de thermostaat via een wandthermostaat gekoppeld,
  dan schrijft de integratie dezelfde dagen ook naar de andere thermostaten van de kamer. De
  actie wacht op de genoemde apparaten; de andere lopen mee.
- **Ongewijzigde dagen worden niet opnieuw verzonden.** Een dag die een apparaat al precies zo
  heeft bevestigd, wordt overgeslagen. `force: true` schrijft toch alles, bijv. nadat het
  programma op het apparaat zelf is gewijzigd.
- **Het kan even duren.** Eén à twee telegrammen per dag (twee vanaf acht punten). Op een
  nanoCUL is de zendtijd in één keer genoeg voor een paar dagen; daarna wacht elk telegram
  ongeveer twee minuten, een hele week duurt een kwartier en meer. Het schrijven gaat door, ook
  als de automatisering niet meer wacht; de pagina ‘eQ-3 MAX!’ toont de voortgang op het
  tabblad ‘Weekprogramma’, net als het attribuut `wochenprogramm_schreibt`.
- **Terwijl er geschreven wordt**, wordt een tweede schrijfopdracht voor dezelfde thermostaat
  geweigerd (‘er wordt op dit moment een weekprogramma geschreven’).
- Een herstart van Home Assistant breekt het af; schrijf de ontbrekende dagen daarna opnieuw.

Mogelijke fouten: ‘het apparaat heeft het weekprogramma voor *dag* geweigerd’, ‘… niet
bevestigd’, ‘er wordt op dit moment een weekprogramma geschreven’, ‘alleen thermostaten hebben
een weekprogramma’, en de meldingen over ongeldige punten (aantal, temperatuur, tijd, volgorde).

#### Een programma ‘wissen’

Een thermostaat heeft altijd een programma; wissen betekent een nieuw programma schrijven.
Fabrieksprogramma:

```yaml
- action: eq3_max.set_week_profile
  data:
    device_id: <thermostat>
    weekday: [monday, tuesday, wednesday, thursday, friday]
    profile:
      - {temperature: 17, until: "06:00"}
      - {temperature: 21, until: "09:00"}
      - {temperature: 17, until: "17:00"}
      - {temperature: 21, until: "23:00"}
      - {temperature: 17}
- action: eq3_max.set_week_profile
  data:
    device_id: <thermostat>
    weekday: [saturday, sunday]
    profile:
      - {temperature: 17, until: "06:00"}
      - {temperature: 21, until: "22:00"}
      - {temperature: 17}
```

Een vaste temperatuur de klok rond: `weekday: all` en `profile: [{temperature: 17}]`. De
pagina ‘eQ-3 MAX!’ heeft daarvoor de knoppen ‘Fabrieksprogramma schrijven’ en ‘Vaste
temperatuur schrijven’.

### `eq3_max.copy_week_profile`

Schrijft het opgeslagen programma van een thermostaat (de laatst bevestigde dagen) naar andere.

| Veld | Verplicht | Waarden |
|---|---|---|
| `device_id` | ja | bron, één thermostaat |
| `target_device_id` | ja | een of meer doelen |

```yaml
action: eq3_max.copy_week_profile
data:
  device_id: <thermostat living room>
  target_device_id:
    - <thermostat dining room>
    - <thermostat kitchen>
```

De integratie kent het programma dat ze heeft geschreven of (vanaf 0.13.1) uit het apparaat heeft
gelezen. Zolang het niet is gelezen (het apparaat heeft nog niet geantwoord), kan het niet worden gekopieerd (‘voor … is geen weekprogramma opgeslagen’). Net
als bij `set_week_profile` krijgt de hele kamer van een doel het programma, en ongewijzigde
dagen worden overgeslagen.

### `eq3_max.set_time`

Zet de klok van thermostaten op de lokale tijd van Home Assistant en wacht op elke bevestiging.

| Veld | Verplicht | Waarden |
|---|---|---|
| `device_id` | ja | een of meer radiator- of wandthermostaten |

```yaml
action: eq3_max.set_time
data:
  device_id:
    - <thermostat>
```

Tijdens het gebruik halen de apparaten de tijd af en toe zelf op, en de integratie corrigeert
uit zichzelf de klok van een wandthermostaat die afwijkt. De actie is voor het geval dat een
klok toch verkeerd staat. Raamcontacten en eco-schakelaars hebben geen klok.

### `eq3_max.import_week_profile`

Vanaf 0.11.4. Neemt de weekprogramma's van thermostaten uit een exportbestand (FHEM-export, zie
[Overstappen van FHEM](../umstieg/fhem.md)) over als de programma's die de apparaten draaien,
toegewezen op serienummer. **Er wordt niets verzonden:** de programma's staan al op de
thermostaten, eq3_max leert ze alleen kennen. Bedoeld voor installaties die zijn ingesteld
voordat de export weekprogramma's bevatte.

| Veld | Verplicht | Waarden |
|---|---|---|
| `path` | nee | pad van het exportbestand, standaard `/config/eq3_max_export.json`; alleen in de configuratiemap of in een onder `allowlist_external_dirs` toegestane map (vanaf 0.13.1) |
| `overwrite` | nee | `true`: ook dagen vervangen die eq3_max al kent; standaard `false`: alleen onbekende dagen |

```yaml
action: eq3_max.import_week_profile
data:
  path: /config/eq3_max_export.json
```

Het antwoord (voer de actie uit met ‘antwoord’) somt per apparaat de overgenomen dagen op en de
serienummers uit het bestand die eq3_max niet heeft. Dagen die op dat moment worden geschreven
en dagen die een thermostaat niet zou accepteren (bijv. niet eindigend op 24:00), blijven
ongewijzigd.

## Koppelingen

Gekoppelde apparaten praten **rechtstreeks via de radio** met elkaar, ook als Home Assistant
niet draait. Achtergrond en toestanden: [Koppelingen](verknuepfungen.md).

De acties plaatsen een opdracht en keren meteen terug. De voortgang is te zien in
`sensor.<device>_verknuepfungen` (toestand: aantal voltooide koppelingen; attributen `partner`
en `ausstehend`). **Raamcontacten en eco-schakelaars slapen**: een opdracht voor hen wacht tot
ze zich melden – open en sluit het raam, druk op de schakelaar of kort op de inleerknop.

### `eq3_max.link`

| Veld | Verplicht | Waarden |
|---|---|---|
| `device_id` | ja | één apparaat |
| `partner_device_id` | ja | het andere apparaat (bij hetzelfde integratie-item) |

```yaml
action: eq3_max.link
data:
  device_id: <window contact bathroom>
  partner_device_id: <thermostat bathroom>
```

Toegestaan:

| Apparaat | kan worden gekoppeld met |
|---|---|
| radiatorthermostaat | radiatorthermostaat, wandthermostaat, raamcontact, eco-schakelaar |
| wandthermostaat | radiatorthermostaat, raamcontact, eco-schakelaar |
| raamcontact, eco-schakelaar | radiatorthermostaat, wandthermostaat |

Een radiatorthermostaat heeft hoogstens één wandthermostaat. Fouten: ‘deze apparaten kunnen
niet worden gekoppeld’, ‘de apparaten zijn al gekoppeld’, ‘de koppeling is al aangevraagd’,
‘deze thermostaat heeft al een wandthermostaat’.

### `eq3_max.unlink`

| Veld | Verplicht | Waarden |
|---|---|---|
| `device_id` | ja | één apparaat |
| `partner_device_id` | ja | de partner |
| `force` | nee | `true`: alleen op `device_id` verwijderen, er wordt niets naar de partner verzonden; ook voor partners die de integratie niet als gekoppeld kent |

```yaml
action: eq3_max.unlink
data:
  device_id: <thermostat>
  partner_device_id: <old window contact>
  force: true
```

`force` is voor restanten: een apparaat heeft nog een partner die is vervangen of die de
koppeling niet meer kent (kenmerken: radiofout bij elke wijziging, een contact dat minutenlang
herhaalt).

### `eq3_max.cancel_link`

Verwerpt openstaande of mislukte opdrachten van een apparaat **zonder iets te verzenden**.

| Veld | Verplicht | Waarden |
|---|---|---|
| `device_id` | ja | het apparaat met de opdracht |
| `partner` | nee | serienummer of apparaat-ID van de partner; leeg: alle opdrachten van het apparaat |

```yaml
action: eq3_max.cancel_link
data:
  device_id: <thermostat>
  partner: MEQ0000001
```

## Een apparaat resetten

### `eq3_max.factory_reset`

Zet een apparaat terug naar de fabrieksinstellingen en verwijdert het uit de integratie. Daarna
moet het opnieuw worden ingeleerd; zijn koppelingen worden ook bij de partners verwijderd.

| Veld | Verplicht | Waarden |
|---|---|---|
| `device_id` | ja | een MAX!-apparaat (niet de radiomodule) |

```yaml
action: eq3_max.factory_reset
data:
  device_id: <device>
```

De actie wacht op de bevestiging. ‘Fabrieksreset niet verzonden’: radiomodule niet verbonden of
het apparaat heeft zich niet op tijd gemeld. ‘… niet bevestigd – mogelijk is het toch gereset’:
controleer het apparaat (display ‘rES’ of klaar om in te leren).

!!! danger "Bewust gebruiken"
    Een fabrieksreset kan niet ongedaan worden gemaakt. Om een apparaat alleen uit Home
    Assistant te verwijderen, zonder radio-opdracht: apparaatpagina → ‘Apparaat verwijderen’. Een
    defect apparaat door een nieuw vervangen: beter [Apparaat vervangen](anlernen.md#apparaat-vervangen) –
    entiteiten en verloop blijven.

## Instellingsentiteiten

De apparaatconfiguratie is beschikbaar als `number`- en `select`-entiteiten op het apparaat
(lijst onder [Apparaatconfiguratie](konfiguration.md)). Vanuit automatiseringen worden ze met de
standaardacties ingesteld:

```yaml
action: number.set_value
target:
  entity_id: number.ht_living_room_eco
data:
  value: 17
```

```yaml
action: select.select_option
target:
  entity_id: select.ht_living_room_boost_dauer
data:
  option: "10 min"
```

| Entiteit | Waarden |
|---|---|
| `number.…_komfort`, `_eco`, `_maximal`, `_minimal`, `_fenster_temperatur` | 4,5 tot 30,5 °C, stap 0,5 |
| `number.…_offset` | −3,5 tot +3,5 K, stap 0,5 |
| `number.…_fenster_dauer` | 0 tot 60 min, stap 5 (0 = eigen raamdetectie uit) |
| `number.…_boost_ventil` | 0 tot 100 %, stap 5 |
| `number.…_ventil_max`, `_ventil_offset` | 0 tot 100 %, stap 1 |
| `number.…_entkalkung_stunde` | 0 tot 23 |
| `select.…_boost_dauer` | `0 min`, `5 min` … `30 min`, `60 min` |
| `select.…_entkalkung_tag` | `saturday` … `friday` |
| `select.…_anzeige` | `setpoint` of `actual`, alleen wandthermostaat |
| `select.…_ist_abfragen` | `off`, `15`, `30`, `60`, `120`, `240` (minuten), alleen radiator |

- Elke wijziging verzendt de hele set van het apparaat (alle temperaturen of alle klepwaarden).
- **Kamerwaarden** (comfort, eco, grenzen, raam, boost, ontkalking) worden ook op de andere
  thermostaten van de kamer ingesteld.
- Waarden buiten het raster worden geweigerd (‘waarde moet tussen … liggen, in stappen van …’);
  21,3 °C werkt niet.
- De entiteit toont de laatst bevestigde of uitgelezen
  waarde, het attribuut `quelle` waar die vandaan kwam.

### Van radiomodule wisselen

Bij meerdere radiomodules heeft elk apparaat `select.<device>_funkmodul`. De optie is de naam
van de module; de attributen `rssi_<module>` tonen hoe goed elke module het apparaat hoort.

```yaml
action: select.select_option
target:
  entity_id: select.ht_bathroom_upstairs_funkmodul
data:
  option: Upstairs
```

### Inleren

`button.eq3_max_anlernen` opent het inleren voor 60 seconden – net als de knop op de pagina
‘eQ-3 MAX!’.

```yaml
action: button.press
target:
  entity_id: button.eq3_max_anlernen
```

## Triggers en toestanden

Wat als trigger of voorwaarde werkt:

| Entiteit | Toestand / gebeurtenis | Typisch gebruik |
|---|---|---|
| `event.<button>` | gebeurtenistype `auto` of `eco` | de eco-schakelaar schakelt iets anders, bijv. licht |
| `binary_sensor.<contact>_state` | `on` = open | raam lang open → melding |
| `binary_sensor.<device>_lowbat` | `on` = batterij zwak | herinnering batterij vervangen |
| `binary_sensor.<device>_funkfehler` | `on` = radiofout of opdracht niet bevestigd | storing melden |
| `sensor.<device>_zuletzt_gemeldet` | tijdstempel | apparaat meldt zich niet meer |
| `sensor.<radiator>_ventil` | klepopening in % | warmtevraag doorgeven aan de ketel |
| `sensor.<thermostat>_temperatur` | huidige temperatuur in °C | kamertemperatuur als trigger, geschiedenis |
| `climate.<thermostat>` | modus, attributen `temperature`, `current_temperature`, `preset_mode` | kamertemperatuur, doeltemperatuur |
| `binary_sensor.eq3_max_verbunden` | `off` = een radiomodule verbroken | uitval melden |
| `sensor.eq3_max_sendezeit_1h` | zendtijd van het afgelopen uur in s | de grens van 36 s bewaken |

**Attributen van de thermostaat**, handig in sjablonen:

| Attribuut | Inhoud |
|---|---|
| `ausstehend`, `ausstehend_modus` | doeltemperatuur en modus verzonden, maar nog niet bevestigd |
| `bis` | eindtijd van afwezig |
| `abwesend_temperatur` | afwezigheidstemperatuur uit de opties (standaard van de huiskaart) |
| `valve` | klepopening (alleen radiator) |
| `id` | serienummer |
| `fenster` | gekoppelde raamcontacten van het apparaat en zijn kamer (entiteit-ID's) |
| `raum` | de andere thermostaten van de kamer |
| `wochenprogramm` | het opgeslagen programma per weekdag |
| `wochenprogramm_schreibt`, `wochenprogramm_fehler` | dagen die op dit moment worden geschreven, en waarom een schrijfactie werd afgebroken |

**Eco-schakelaar:** elke druk levert precies één gebeurtenis op; herhalingen door het apparaat
worden eruit gefilterd. De schakelaar schakelt zijn gekoppelde thermostaten nog steeds zelf –
de automatisering komt daar bovenop.

## Voorbeelden

### Vakantie voor alle kamers

```yaml
alias: Heating holiday
triggers:
  - trigger: state
    entity_id: input_boolean.holiday
    to: "on"
actions:
  - action: eq3_max.set_away
    target:
      entity_id: all
    data:
      temperature: 15
      until: "{{ states('input_datetime.holiday_end') }}"
```

`entity_id: all` omvat alle eq3_max-`climate`-entiteiten (de actie hoort bij de integratie). De
thermostaten keren op de eindtijd uit zichzelf terug.

### Eco-schakelaar schakelt ook het licht

```yaml
alias: Eco button hallway
triggers:
  - trigger: state
    entity_id: event.button_hallway
actions:
  - choose:
      - conditions: "{{ trigger.to_state.attributes.event_type == 'eco' }}"
        sequence:
          - action: light.turn_off
            target:
              area_id: hallway
      - conditions: "{{ trigger.to_state.attributes.event_type == 'auto' }}"
        sequence:
          - action: light.turn_on
            target:
              area_id: hallway
```

### Raam 15 minuten open

```yaml
alias: Window open reminder
triggers:
  - trigger: state
    entity_id:
      - binary_sensor.fk_bathroom_state
      - binary_sensor.fk_kitchen_state
    to: "on"
    for: "00:15:00"
actions:
  - action: notify.notify
    data:
      message: "{{ trigger.to_state.name }} has been open for 15 minutes."
```

De thermostaat regelt uit zichzelf al terug zolang het raam open is; de automatisering is
alleen de herinnering.

### Winter- en zomerprogramma

```yaml
alias: Summer program
triggers:
  - trigger: state
    entity_id: input_boolean.summer
    to: "on"
actions:
  - action: eq3_max.set_week_profile
    data:
      device_id:
        - <wall thermostat living room>
        - <thermostat bathroom>
      weekday: all
      profile:
        - {temperature: 4.5}
```

`4.5` is ‘uit’. Het winterprogramma wordt op dezelfde manier teruggeschreven. Omdat de actie op
de apparaten wacht, loopt zo'n automatisering een paar minuten; latere stappen komen pas daarna.

### Batterijen zwak

```yaml
alias: MAX! battery low
triggers:
  - trigger: state
    entity_id:
      - binary_sensor.ht_living_room_lowbat
      - binary_sensor.fk_bathroom_lowbat
    to: "on"
actions:
  - action: notify.notify
    data:
      message: "Battery low: {{ trigger.to_state.name }}"
```

## Als iets niet werkt

- **‘Alleen beheerders mogen dit doen’ / ‘Alleen beheerders mogen … wijzigen (optie van de
  integratie)’:** een gebruiker zonder beheerdersrechten heeft de actie gestart (ook via een
  dashboardknop). Het geldt niet als de automatisering via haar trigger loopt.
- **‘Radiomodule niet verbonden’:** de module van het apparaat is verbroken; de pagina
  ‘eQ-3 MAX!’ toont welke.
- **Waarde komt niet aan, `funkfehler` aan:** apparaat buiten bereik, batterij, of de zendtijd
  is op (pagina ‘eQ-3 MAX!’: ‘wacht op zendtijd’). De opdracht wordt herhaald zodra het
  apparaat zich meldt.
- **De automatisering blijft hangen:** `set_week_profile`, `copy_week_profile`, `set_time` en
  `factory_reset` wachten op het apparaat. Bij weinig zendtijd duurt dat even; met
  `continue_on_error: true` gaat de automatisering na een fout verder.
