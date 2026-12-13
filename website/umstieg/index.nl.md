# Overstappen op eq3_max

Zo verhuist een bestaande MAX!-installatie naar de integratie **eq3_max** (‘eQ-3 MAX!’).
De weg vanuit Homegear is beproefd op een installatie met 24 apparaten en die vanaf de MAX! Cube op een echte Cube
met 10 apparaten; de FHEM-converter is één keer op een echte installatie gedraaid.

## Welke handleiding past?

| Voorheen | Handleiding | Opnieuw inleren? | Entiteits-ID's |
|---|---|---|---|
| Homegear + oude `homematic`-integratie | [Vanuit Homegear](homegear.md) | nee | na bevestiging overgenomen (reparatie) |
| FHEM met CUL_MAX | [Vanuit FHEM](fhem.md) | nee | – (nieuw) |
| MAX! Cube met originele firmware (MAX!-software, integratie ‘MAX! Cube’) | [Vanaf de MAX! Cube](cube.md) – nieuw, getest op een echte Cube | nee | na bevestiging overgenomen van ‘MAX! Cube’ (reparatie) |
| niets, nieuwe installatie | [Instellen](../loslegen/einrichtung.md) | – | – |

Twijfel je welke weg past? De [vergelijking](../vergleich.md) zet eq3_max naast de integratie ‘MAX! Cube’ en MAX-via-Cul.

## Het principe

!!! abstract "Drie regels"

    - **MAX!-apparaten onthouden het radioadres van hun centrale.** Als eq3_max met
      hetzelfde adres zendt en de apparatenlijst kent, hoeft geen enkel apparaat opnieuw te worden ingeleerd.
    - **Entiteits-ID's blijven**, dus automatiseringen, dashboards en geschiedenis blijven werken.
    - **Nooit twee centrales tegelijk.** De oude oplossing wordt uitgeschakeld voordat
      eq3_max start. Zolang `homematic` in HA geladen is, weigert eq3_max het
      instellen.

## Vereisten

- Home Assistant **2026.8 of nieuwer** (logo in de gebruikersinterface vanaf 2026.9).
- Een radiomodule, een van deze (details onder [Hardware](../loslegen/hardware.md)):
  - **nanoCUL** via USB op de HA-box (beproefd),
  - **MAX! Cube met a-culfw** in het netwerk (poort 2323) of via USB (in gebruik in verdere
    installaties), of
  - **ESP32 met CC1101** via wifi (vanaf 0.13.0, zelf te bouwen:
    [ESP32-radiomodule bouwen](../loslegen/esp32-funkmodul.md)).

  Voor de overstap maakt het niet uit welke: het gaat om het centrale-adres, niet om
  de module.
- Toegang tot `/config` op de HA-box (SSH-add-on of Samba).
- Ongeveer een uur, liefst overdag als er weinig verwarmd hoeft te worden. De thermostaten
  blijven tijdens het omschakelen zelfstandig regelen, alleen opdrachten vanuit HA komen niet aan.

## Veelvoorkomende valkuilen

| Symptoom | Oorzaak en oplossing |
|---|---|
| Het instellen breekt af met ‘Homematic-integratie nog actief’ | `homematic:` staat nog in de YAML, of HA is niet herstart |
| Nieuwe entiteiten heten `…_2` | Het item van de voorganger hoort bij een andere integratie of ontbrak bij de proefrun |
| Apparaten heten naar hun serienummer | Export zonder namen en geen voorganger met namen → `name` in het exportbestand invullen |
| De configuratie toont overal `werksvorgabe` (fabrieksinstelling) | Export zonder waarden → export herhalen terwijl Homegear draait, of de waarden in eq3_max instellen |
| Koppelingen ontbreken | Export zonder `links` → ze toevoegen op de pagina ‘eQ-3 MAX!’ of met `eq3_max.link` |
| Opdrachten blijven ‘in behandeling’, radiofouten | Stick wordt doof na het zenden (USB-poort). De integratie opent de poort dan zelf opnieuw. Blijvende oplossing: een andere poort, een korte verlengkabel of een actieve hub |
| Opdrachten vertraagd, `LOVF` in het logboek, ‘radiomodule wacht op zendtijd’ bij de radiomodule | De zendtijdreserve van de firmware is op (nanoCUL/CUL 9 s, Cube 36 s in één keer, per seconde wordt 10 ms aangevuld). eq3_max wacht en zendt vanzelf verder; niets doen. Veel opdrachten achter elkaar (weekprogramma's, configuratie van veel apparaten) duren navenant lang |
| Geflashte Cube: radiomodule wordt steeds weer rood, opdrachten blijven onbevestigd | De Cube herstart omdat hij aan het LAN hangt en zijn stroom uit een USB-poort van een router/NAS/computer haalt (bug in a-culfw) → op een USB-voeding aansluiten |
| Nieuwe code heeft geen effect | Het opnieuw laden van de integratie laadt geen nieuwe Python-code → HA herstarten |
