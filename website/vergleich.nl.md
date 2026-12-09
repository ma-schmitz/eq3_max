---
title: Vergelijking
description: eq3_max vergeleken met de integratie "MAX! Cube", Homegear, FHEM en MAX-via-Cul – welke weg bij wie past.
---

# eq3_max vergeleken

Er zijn meerdere manieren om eQ-3 MAX!-apparaten met Home Assistant te gebruiken. Deze pagina
vergelijkt ze zo eerlijk mogelijk – stand december 2026. Klopt er iets niet of is het verouderd,
meld het dan in de [discussies](https://github.com/ma-schmitz/eq3_max/discussions).

## De mogelijkheden in één oogopslag

| | Radiohardware | Wat draait waar |
|---|---|---|
| **eq3_max** | CUL-stick (USB of netwerk) of een met a-culfw geflashte MAX! Cube | Eén integratie in Home Assistant die het MAX!-radioprotocol zelf spreekt |
| **"MAX! Cube" (HA-kern, `maxcube`)** | MAX! Cube met de originele eQ-3-firmware | De Cube is de centrale, Home Assistant vraagt hem via het netwerk uit |
| **Homegear + `homematic`** | CUL-stick | Homegear als aparte dienst, gekoppeld via de legacy-integratie `homematic` |
| **FHEM** | CUL-stick of geflashte Cube | FHEM als eigen domoticasysteem, Home Assistant hooguit ernaast |
| **[MAX-via-Cul](https://github.com/thnow/MAX-via-Cul)** | CUL/CUNO of een met a-culfw geflashte MAX! Cube | Eén integratie in Home Assistant, net als eq3_max – een zusterproject |

## Functies

Homegear en FHEM zijn aparte systemen met eigen gereedschap en ontbreken daarom hier.

| | eq3_max | MAX! Cube (kern) | MAX-via-Cul |
|---|:-:|:-:|:-:|
| Instellen in de interface | ✓ | – (YAML) | ✓ |
| Werkt met de originele Cube-firmware | – | ✓ | – |
| Nieuwe apparaten inleren in Home Assistant | ✓ | – (eQ-3-software) | ✓ |
| Apparaatconfiguratie (comfort, eco, offset, raam, boost …) | ✓ | – | ✓ |
| Weekprogramma's bewerken | ✓ | – | ✓ |
| Koppelingen tussen apparaten | ✓ | – | ✓ |
| Raamcontact / wandthermostaat uit een willekeurige HA-sensor | ✓ | – | ✓ |
| Meerdere radiomodules met **één** centrale-adres | ✓ | – | – (één item per CUL) |
| Zendtijdsensor en 1%-rem | ✓ | – | ✓ (zendbudget) |
| Eigen pagina en dashboardkaart | ✓ | – | ✓ (meerdere kaarten) |
| Vakantie | preset "Afwezig" + [blauwdruk](handbuch/blaupausen.md) | preset "Afwezig" | ✓ (eigen kaart) |
| Zomerstand (kleppen open of uit) | – | – | ✓ |
| Sensor warmtevraag | ✓ | – | – |
| Talen | NL, DE, EN | HA-talen | DE, EN |
| Licentie | MIT | Apache 2.0 (HA-kern) | GPL-3.0 |

## Overstappen zonder opnieuw inleren

MAX!-apparaten onthouden hun centrale. Wie opnieuw inleert, moet met de ladder langs elke
thermostaat en elke koppeling opnieuw instellen. Hier onderscheidt eq3_max zich:

| Afkomstig van | eq3_max | MAX-via-Cul |
|---|---|---|
| **Homegear** | neemt koppelingen, verbindingen en entiteits-ID's over ([handleiding](umstieg/homegear.md)) | opnieuw inleren |
| **FHEM** | neemt koppelingen, verbindingen en weekprogramma's over ([handleiding](umstieg/fhem.md)) | opnieuw inleren |
| **MAX! Cube (origineel)** | leest de Cube uit, flasht hem in de browser, behoudt de entiteits-ID's van de integratie "MAX! Cube" ([handleiding](umstieg/cube.md)) – *nieuw in 0.12.0, testers gezocht* | opnieuw inleren |

## Welke weg past bij wie?

- **Je gebruikt een originele Cube en bent tevreden:** de kernintegratie "MAX! Cube" blijft werken
  zolang de Cube werkt. eQ-3 ontwikkelt MAX! niet meer verder; valt de Cube of zijn software uit,
  dan is er geen weg terug – [overstappen naar eq3_max](umstieg/cube.md) neemt je installatie mee.
- **Je komt van Homegear, FHEM of een Cube en wilt je koppelingen houden:** eq3_max.
- **Je begint opnieuw met een CUL:** eq3_max en MAX-via-Cul passen allebei. MAX-via-Cul heeft kant-en-
  klare kaarten voor weekprogramma, vakantie en zomerstand; eq3_max heeft de eigen pagina, de
  thermostaatkaart, meerdere radiomodules onder één adres en de warmtevraag. Probeer degene waarvan
  je de schermafbeeldingen het mooist vindt – beide draaien lokaal en gratis.
