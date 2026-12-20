# Blauwdrukken

Kant-en-klare automatiseringen voor de meest voorkomende gevallen. Importeren met de knop (opent Home
Assistant), en daarna onder **Instellingen → Automatiseringen & scènes →
Blauwdrukken** er een automatisering van maken. De bestanden staan in de repository onder `blueprints/automation/eq3_max/`.

## Warmtebron op basis van warmtevraag

[![Blauwdruk importeren](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fma-schmitz%2Feq3_max%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Feq3_max%2Fwaermebedarf.yaml)

Schakelt een ketel, pelletkachel, warmtepompvrijgave of circulatiepomp in zolang de
radiatorthermostaten warmte vragen, en uit als ze dat niet meer doen. Basis is
`sensor.eq3_max_waermebedarf`: de **verst geopende klep** van alle radiatorthermostaten in procent
(één koude kamer is genoeg om warmte nodig te hebben).

| Invoer | Standaard | Betekenis |
|---|---|---|
| Warmtebron | – | `switch`, `input_boolean` of iets anders met aan/uit |
| Aan vanaf klepopening | 25 % | inschakelen als een klep zo ver open is … |
| Aan na | 5 min | … en dat zo lang blijft |
| Uit onder klepopening | 10 % | uitschakelen als geen klep meer zo ver open is … |
| Uit na | 15 min | … en dat zo lang blijft |
| Alleen als | – | extra voorwaarde voor het inschakelen, bijv. stookseizoen of buitentemperatuur |

De twee drempels en vertragingen voorkomen vaak aan- en uitschakelen. Na een herstart van Home Assistant beslist de
automatisering op basis van de huidige waarde.

!!! tip "Attributen van de sensor"
    `mittel` (gemiddelde klepopening), `offen` (aantal open kleppen), `thermostate` en
    `bereiche` (verst geopende klep per ruimte in Home Assistant), `am_limit` (radiatoren op hun
    „klep maximaal”) en `median` (mediaan van de klepopening), zie
    [Hydraulisch inregelen](abgleich.md#sensor-warmtevraag). Voor één ruimte apart:
    `{{ state_attr('sensor.eq3_max_waermebedarf', 'bereiche')['Living room'] }}` in een
    template-sensor.

## Verlagen bij afwezigheid

[![Blauwdruk importeren](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fma-schmitz%2Feq3_max%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Feq3_max%2Fabwesenheit.yaml)

Zet de gekozen thermostaten op **eco** als niemand thuis is en terug als er iemand thuiskomt –
naar het weekprogramma (auto) of naar de comforttemperatuur. Aanwezigheid is een persoon, een groep,
`zone.home` (aantal personen thuis) of een binaire sensor; afwezig betekent `not_home`, `off` of
`0`. Standaard: afwezig na 30 minuten.

## Vakantie

[![Blauwdruk importeren](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fma-schmitz%2Feq3_max%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Feq3_max%2Furlaub.yaml)

Maak als helpers een `input_boolean` (vakantieschakelaar) en een `input_datetime` (einde) aan. Inschakelen
zet de thermostaten met [`eq3_max.set_away`](aktionen.md#eq3_maxset_away) tot het einde op een vaste
temperatuur. De thermostaten keren op de eindtijd **vanzelf** terug, ook als Home Assistant dan niet
draait. Uitschakelen beëindigt de vakantie eerder.

## Raam via een andere sensor

Geen blauwdruk nodig: een [virtueel raamcontact](virtuelle-geraete.md) spiegelt een willekeurige raamsensor
(Zigbee, Homematic IP …) en wordt met de thermostaten gekoppeld. De thermostaten verlagen dan
zelf de temperatuur, zonder dat er een automatisering hoeft te lopen.
