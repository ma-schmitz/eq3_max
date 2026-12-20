# Apparaatconfiguratie


Op de apparaatpagina van elke thermostaat onder **Configuratie**:

| Entiteit (voorbeeld `ht_wohnzimmer`) | Waarde | Radiator | Wand |
|---|---|---|---|
| `number.…_komfort` / `_eco` | Comfort-/eco-temperatuur (4,5–30,5 °C) | ✓ | ✓ |
| `number.…_maximal` / `_minimal` | Grenzen voor de bediening op het apparaat | ✓ | ✓ |
| `number.…_offset` | Correctie van de gemeten temperatuur (−3,5…+3,5 K) | ✓ | ✓ |
| `number.…_fenster_temperatur` / `_fenster_dauer` | Temperatuur en duur bij open raam | ✓ | ✓ |
| `select.…_boost_dauer` | Boostduur | ✓ | ✓ (vanaf 0.7.0) |
| `number.…_boost_ventil` | Klepopening tijdens boost | ✓ | – |
| `select.…_entkalkung_tag`, `number.…_entkalkung_stunde` | Wekelijkse ontkalking van de klep | ✓ | – |
| `number.…_ventil_max` / `_ventil_offset` | Maximale opening, klepcorrectie (%); het maximum kan ook [hydraulisch inregelen](abgleich.md) zetten | ✓ | – |
| `select.…_anzeige` | Display toont doel- of huidige temperatuur | – | ✓ (vanaf 0.8.0) |
| `select.…_ist_abfragen` | Huidige temperatuur opvragen (uit, 15 min … 4 uur) | ✓ (vanaf 0.8.0) | – |

**Goed om te weten:**

- De apparaten kennen alleen **volledige sets** (alle temperaturen of alle klepwaarden). Wijzig je
  één waarde, dan zendt de integratie de hele set met de andere opgeslagen waarden.
- Getoond wordt de laatst **bevestigde** of **uitgelezen** stand; een verzonden maar nog niet
  bevestigde waarde staat in `ausstehend` (in behandeling).
  **Display:** de wandthermostaat meldt zelf of hij de doel- of de
  huidige temperatuur toont. Tot zijn eerste melding is `select.…_anzeige` onbekend (geen aangenomen
  fabrieksinstelling). Op het apparaat is het niet te wijzigen: zijn menu (punt ‘S-A’) is vergrendeld
  zolang de wandthermostaat aan een centrale is ingeleerd.
- Attribuut **`quelle`** (bron): `homegear` (uit de import), `werksvorgabe` (aangenomen
  fabrieksinstelling, nooit bevestigd), `gesetzt` (door het apparaat bevestigd) of `gemeldet`
  (uit het apparaat uitgelezen).
- **Uitlezen in plaats van raden (vanaf 0.13.1).** Een minuut na de start vraagt eq3_max elke
  radiator- en wandthermostaat naar de sets die het niet zelf heeft ingesteld (`werksvorgabe` of
  `homegear`) en naar een ontbrekend weekprogramma – na elkaar, met pauzes en als
  achtergrondtelegram dat de zendtijd ruimte laat. Het apparaat antwoordt met wat het heeft; de
  waarden staan dan met `quelle: gemeldet`. Nieuw ingeleerde apparaten worden net zo uitgelezen.
  Niet uit te lezen zijn groeps-ID (ruimte), koppelingen en firmware.
- **Als een apparaat niet antwoordt** (drie keer, met 15 minuten ertussen), blijven zijn waarden
  onbekend. Het apparaat neemt alleen volledige sets aan; daarom weigert een entiteit een
  wijziging zolang de set waarden met `quelle: werksvorgabe` bevat, en neemt een thermostaat geen
  ruimtewaarden (hieronder) over. Onder **Instellingen → Reparaties** staan de betrokken
  apparaten bij ‘Instellingen onbekend bij N apparaten’; **OK** schrijft voor alle de getoonde
  fabrieksinstellingen, bekende waarden blijven; andere waarden stel je in op de pagina
  **eQ-3 MAX!** (een bevestiging laat daar zien wat meegaat).
- Waarden moeten op het raster liggen (0,5 °C of 5 min/5 %); 21,3 °C wordt geweigerd.
- Elke wijziging kost één radiotelegram; meerdere snelle wijzigingen → alleen de laatste stand.
- Een configuratiewijziging laat het weekprogramma van het apparaat ongemoeid.
- **Kamerwaarden gelden voor de hele kamer (vanaf 0.7.0).** Elk apparaat slaat zijn instellingen
  zelf op, en de apparaten stemmen ze niet met elkaar af: de wandthermostaat telt
  de boost af volgens zijn eigen duur, elke radiator volgens de zijne. Zonder centrale stel je
  deze waarden voor de kamer in het menu van de wandthermostaat in; zodra hij aan een centrale is ingeleerd,
  is het menu vergrendeld en is het de taak van de centrale. Wijzig je dus een kamerwaarde
  op één thermostaat, dan stelt de integratie die ook in op de andere thermostaten die via een
  wandthermostaat ermee gekoppeld zijn (de wandthermostaat zelf en zijn radiatoren):

    | Kamerwaarde (gedeeld) | blijft per apparaat |
    |---|---|
    | Comfort- en eco-temperatuur | Temperatuurcorrectie |
    | Minimum- en maximumtemperatuur | Maximale klepopening, klepcorrectie |
    | Raam-open-temperatuur en -duur | |
    | Boostduur en boost-klepstand | |
    | Ontkalking (dag, uur) | |
    | Weekprogramma ([Acties](aktionen.md#eq3_maxset_week_profile)) | |

    Dat kost per set één telegram voor elk betrokken apparaat. Apparaten waarvan de waarden nu al
    verschillen, blijven zo tot de waarde een keer wordt gewijzigd. Thermostaten zonder
    wandthermostaat blijven op zichzelf.

## Huidige temperatuur opvragen (vanaf 0.8.0)

Een radiatorthermostaat meldt zijn gemeten temperatuur alleen in zijn status, en die zendt hij
alleen als er bij hem iets verandert (klep, doeltemperatuur, modus). In een kamer zonder
wandthermostaat staat de huidige temperatuur daardoor vaak urenlang stil.

Met `select.…_ist_abfragen` geeft eq3_max het apparaat met een vaste tussenpoos een duwtje, maar alleen als
er in die tijd niet vanzelf een melding kwam: doeltemperatuur 0,5 °C omhoog (aan de bovengrens omlaag), wachten
tot het apparaat zijn status met de gemeten temperatuur zendt (gemeten: 20 s tot iets meer dan
3 min, afhankelijk van het apparaat; eq3_max geeft het na 5 min op), daarna terug. In de automatische modus keert hij terug naar automatisch; een temperatuur die daar aan het
draaiwiel werd gewijzigd, gaat mee terug zolang haar schakelpunt nog niet voorbij is. Zolang een temperatuur geldt die in
Auto vanuit Home Assistant werd ingesteld, pauzeert het opvragen voor die thermostaat (tot het schakelpunt of
tot het apparaat iets anders meldt, hoogstens 12 uur). Home Assistant blijft tijdens het duwtje de echte
doeltemperatuur tonen; een eigen opdracht in die tijd heeft voorrang.

- **Kosten:** twee telegrammen per duwtje (zendtijd, batterij); de klepmotor beweegt meestal
  niet. Overgeslagen bij afwezig, bij boost, bij open raam, een openstaande opdracht of weinig zendtijd:
  vanaf 18 s zendtijd in het afgelopen uur (de helft van de toegestane 36 s) pauzeert het opvragen via die
  radiomodule, zodat opdrachten hun ruimte houden – ook als de zendtijdrem uit staat (vanaf 0.11.1).
- **Rekensom:** één duwtje kost iets meer dan 2 s zendtijd. Zes thermostaten elke 15
  minuten komen al op zo'n 50 s per uur; dan komt maar een deel van het opvragen erdoor. 30
  of 60 minuten is voor geschiedenisgrafieken meestal genoeg.
- Wandthermostaten hebben het niet nodig, die melden hun temperatuur om de paar minuten.
- Snel heen en weer (doeltemperatuur of modus na een seconde terug) laat het apparaat **niet**
  melden; het moet de gewijzigde doeltemperatuur ongeveer een minuut houden.
