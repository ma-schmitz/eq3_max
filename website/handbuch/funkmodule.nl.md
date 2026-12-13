# Meerdere radiomodules


Dekt één radiomodule niet het hele huis, voeg er dan meer toe, bijv. één per verdieping.
USB-sticks, geflashte Cubes en ESP32-radiomodules (beide netwerk) kunnen worden gemengd.

!!! abstract "Hoe het werkt – zoals de interfaces in Homegear"

    - Alle modules werken met **hetzelfde centrale-adres**. Voor de apparaten is er nog steeds
      maar één centrale; geen van hen wordt opnieuw ingeleerd.
    - Elk apparaat heeft **één toegewezen module**. Alle opdrachten aan het apparaat gaan daarlangs:
      doeltemperaturen, configuratie, koppelingen, fabrieksreset, antwoorden op tijdverzoeken.
    - **Ontvangen gebeurt via alle modules.** Horen twee modules hetzelfde telegram, dan wordt het
      maar één keer verwerkt. De integratie onthoudt de signaalsterkte per module.
    - **Omschakelen is puur een instelling.** Er wordt niets naar het apparaat gezonden; opdrachten in de wachtrij
      gaan mee naar de nieuwe module.
    - Elke module heeft **een eigen radiobudget** (1 % = 36 s per uur). Wacht een module
      op zendtijd, dan staat dat op haar tegel.
    - **Er zendt steeds maar één module tegelijk** (vanaf 0.8.0), en die wacht op haar bevestiging
      voordat een andere zendt. Twee modules naast elkaar zouden elkaar anders overlappen – bij een
      wijziging voor de hele kamer (wandthermostaat op de ene module, radiator op de andere) bij elke poging.

**Een module toevoegen:** Configureren → ‘Radiomodules’ → ‘USB-stick toevoegen’, ‘Netwerk doorzoeken en
toevoegen (geflashte Cube, CUN, ESP32)’ (vanaf 0.7.0, toont de culfw-modules in je eigen netwerk) of ‘Netwerk-CUL toevoegen (CUN, geflashte Cube, ESP32)’, met
een naam (bijv. ‘boven’). Een geflashte Cube die Home Assistant zelf heeft ontdekt, kan ook
direct vanuit ‘Ontdekt’ als extra radiomodule worden toegevoegd. De module wordt met
`V` getest, daarna wordt de integratie opnieuw geladen. De eerste module heet ‘Hoofdmodule’; dat is de
verbinding uit de eerste installatie.

**Een module hernoemen** (vanaf 0.7.0): klik op de pagina ‘eQ-3 MAX!’ op het potlood op de tegel van de
module, voer de naam in en bevestig met Enter of het vinkje. Of Configureren → ‘Radiomodules’ →
‘Radiomodule hernoemen’, kies de module en voer de nieuwe naam in. Dat werkt ook voor de hoofdmodule, bijv. ‘Begane
grond’ in plaats van ‘Hoofdmodule’. Alleen de weergegeven naam verandert (apparaatpagina, keuzelijst
`select.*_funkmodul`, pagina ‘eQ-3 MAX!’); entiteit-ID's, de attributen `rssi_<modul>` en de
apparaattoewijzingen blijven.

**Een apparaat aan een module toewijzen**, op een van twee manieren:

- Pagina ‘eQ-3 MAX!’ → op het apparaat klikken → tabblad **Radiomodule**. Daar staat per module hoe
  goed ze het apparaat het laatst heeft gehoord; de beste is gemarkeerd. ‘Toewijzen’ schakelt om.
- Entiteit `select.<device>_funkmodul` (ook vanuit automatiseringen). De attributen
  `rssi_<modul>` tonen de signaalsterkte per module.

Nieuw ingeleerde apparaten blijven op de module die hun inleerverzoek als eerste heeft gehoord. Wil je
zelf beslissen, kies dan bij het inleren op de pagina ‘eQ-3 MAX!’ de module (zie
[Apparaten inleren](anlernen.md)).

**Een module verwijderen:** Configureren → ‘Radiomodules’ → ‘Radiomodule verwijderen’. De apparaten ervan
zenden dan weer via de hoofdmodule. Blijft alleen de hoofdmodule over, dan verdwijnen de
`select.*_funkmodul`-entiteiten.

**Wat je ziet:**

- In HA is elke extra module een eigen apparaat (‘eQ-3 MAX!-radiomodule boven’);
  de MAX!-apparaten hangen onder hun module.
- `binary_sensor.eq3_max_verbunden` staat alleen aan als **alle** modules verbonden zijn. Het
  attribuut `funkmodule` toont elke module apart. `sensor.eq3_max_sendezeit_1h` toont de
  zwaarst belaste module, het attribuut `funkmodule` alle.
- Valt een extra module uit, dan komt er een eigen reparatiemelding ‘CUL niet bereikbaar’
  met haar doel. Apparaten op andere modules blijven werken. Inleren werkt zolang er één
  module verbonden is.

!!! note "Bevestigingen aan de apparaten: precies één per melding"
    Raamcontacten, schakelaars en wandthermostaten verwachten een bevestiging voor hun melding
    aan de centrale. Tot en met 0.6.x gaf elke culfw die zelf (`Za`). Horen twee modules
    hetzelfde apparaat, dan zenden ze allebei op hetzelfde moment en storen ze elkaar: het apparaat krijgt geen
    bevestiging, herhaalt en meldt een radiofout (in bedrijf waargenomen bij een
    wandthermostaat). Vanaf 0.7.0 antwoordt maar één plek:

    - **Hoofdmodule via USB:** de integratie bevestigt zelf, via de module die de melding
      als eerste heeft afgeleverd; de automatische bevestiging van de firmware staat op alle modules uit
      (`Za000000`). Zo krijgt ook een apparaat dat alleen door een extra module wordt gehoord, zijn
      bevestiging. Het antwoord gaat de deur uit voordat Home Assistant de melding verder verwerkt.
    - **Hoofdmodule via het netwerk (Cube, CUN):** zijn firmware blijft zelf bevestigen,
      20 ms na de melding. De weg via het netwerk en Home Assistant duurt 80 tot
      160 ms, en een raamcontact luistert maar enkele tientallen milliseconden. Extra
      modules bevestigen niet; een apparaat dat alleen door een extra module wordt gehoord, krijgt dan geen
      bevestiging voor zijn eigen meldingen. De hoofdmodule moet dus de contacten,
      schakelaars en wandthermostaten bereiken.
    - **Hoofdmodule ESP32 met CC1101 (vanaf 0.13.0):** bevestigt net als Cube en CUN zelf, en
      daarnaast voor de virtuele apparaten. De tabel daarvoor stuurt eq3_max na elke
      verbindingsopbouw (tot 32 virtuele apparaten). Een ESP als extra module bevestigt niet.

    Software kan geen vaste latentie garanderen: is Home Assistant op dat moment met iets anders
    bezig (opstarten, trage hardware, een blokkerende integratie), dan komt de bevestiging
    later. Het apparaat herhaalt zijn melding dan na een paar seconden.
