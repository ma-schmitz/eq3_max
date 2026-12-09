# Een thermostaat bedienen


## Modi

| Modus in HA | Apparaat | Werking |
|---|---|---|
| **Verwarmen** (`heat`) | handmatig | houdt de ingestelde doeltemperatuur vast |
| **Auto** (`auto`) | weekprogramma van het apparaat | het apparaat volgt zijn eigen programma |
| **Uit** (`off`) | handmatig 4,5 °C | vorstbescherming |

### Doeltemperatuur wijzigen

Wat een nieuwe temperatuur doet, hangt af van de modus, niet van de plek waar ze wordt ingesteld — in
Home Assistant, op de thermostaatkaart of aan het draaiwiel werkt het hetzelfde (vanaf 0.10.0):

| Modus | Een nieuwe temperatuur geldt … |
|---|---|
| **Auto** | tot het volgende schakelpunt van het weekprogramma; de thermostaat blijft in Auto en volgt daarna weer zijn programma |
| **Verwarmen** (handmatig) | blijvend, tot ze opnieuw wordt gewijzigd |
| **Afwezig** | tot de eindtijd; een nieuwe temperatuur beëindigt Afwezig en geldt dan blijvend (handmatig) |

Voor een blijvende waarde vanuit Auto kies je eerst ‘Verwarmen’ en stel je daarna de temperatuur in. In
automatiseringen gaat dat in één stap met [`climate.set_temperature`](aktionen.md#climateset_temperature) en `hvac_mode: heat`;
`hvac_mode: auto` met een temperatuur keert terug naar het programma en houdt de temperatuur vast tot
het volgende schakelpunt. Tot en met 0.9.x schakelde elke wijziging vanuit Home Assistant blijvend naar handmatig.

Weergave ‘Verwarmen (Verwarmen)’ of ‘Verwarmen (Inactief)’: vóór de haakjes de modus, ertussen de
huidige actie — Verwarmen bij open klep, Inactief bij 0 %. De klepstand komt pas binnen als de klep
beweegt; laad na een wijziging zo nodig de pagina opnieuw.

## Presets

| Preset | Werking |
|---|---|
| **Geen** | normaal bedrijf; in Auto terug naar het weekprogramma (een wijziging tot het schakelpunt vervalt) |
| **Comfort** | comforttemperatuur uit de apparaatconfiguratie (vanaf 0.8.0); in Auto tot het volgende schakelpunt, anders handmatige modus |
| **Eco** | eco-temperatuur uit de apparaatconfiguratie (vanaf 0.8.0); in Auto tot het volgende schakelpunt, anders handmatige modus |
| **Boost** | klep kort wijd open (duur en opening zie apparaatconfiguratie), daarna terug |
| **Afwezig** | vaste temperatuur tot een eindtijd (modus ‘tijdelijk’) |

**Afwezig** vanuit het thermostaatvenster gebruikt de opties van de integratie:
afwezigheidstemperatuur (standaard **18,0 °C**) en duur (standaard **24 u**). De eindtijd wordt
**naar boven afgerond** op het volgende hele of halve uur (de apparaten kennen alleen :00 en :30).
Is ze verstreken, dan keert het apparaat vanzelf terug naar zijn vorige modus.

**Terug uit Afwezig of Boost:** kies modus ‘Verwarmen’ of preset ‘Geen’ → de laatst ingestelde
comfortwaarde geldt weer (ongeacht of die in HA of aan het wiel is ingesteld; de raam-open-temperatuur
telt niet als comfortwaarde).

**Comfort en Eco** stellen die waarde in, zoals de toetsen op het apparaat (telegram 0x40): in de
handmatige modus blijvend, in Auto tot het volgende schakelpunt. HA toont de preset ook als de doeltemperatuur er op een andere manier komt, in
de handmatige modus net als in Auto; bij een open raam staat er ‘Geen’. Eco is geen comfortwaarde: na Afwezig
of Boost gaat het terug naar de laatste comfortwaarde.

## Opdrachten en bevestigingen

Elke opdracht heeft ongeveer 1 s wekpreambule nodig; het apparaat bevestigt haar. Tot de
bevestiging staat de waarde in `ausstehend` (in behandeling), terwijl de weergave de laatst
**gemelde** waarde blijft tonen. Zonder bevestiging wordt de opdracht tot drie keer herhaald
(telkens 3 s wachten), dus er kan tot ~13 s verstrijken. Blijft ze onbevestigd, dan gaat
`funkfehler` aan en wordt de opdracht bij de volgende melding van het apparaat automatisch opnieuw
verzonden. Meerdere snelle wijzigingen aan hetzelfde apparaat: alleen de laatste wordt verzonden.

Uitzondering: een wijziging in Auto geldt alleen tot het volgende schakelpunt. Is ze tot dan niet
bevestigd (als eq3_max het weekprogramma niet kent: na 15 minuten), dan wordt ze niet meer
verzonden; de thermostaat krijgt in plaats daarvan gewoon Auto en volgt zijn programma.
