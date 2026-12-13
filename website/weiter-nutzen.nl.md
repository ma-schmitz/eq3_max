---
title: eQ-3 MAX! blijven gebruiken
description: eQ-3 is met MAX! gestopt en heeft de cloud in juli 2023 uitgeschakeld. Wat dat betekent voor de Cube, thermostaten en raamcontacten, en hoe ze lokaal in Home Assistant blijven werken.
---

# eQ-3 MAX! blijven gebruiken

Radiatorthermostaten, wandthermostaten en raamcontacten van MAX! blijven werken, ook nu eQ-3 met de productlijn is gestopt. Ze hebben geen cloud nodig, alleen een centrale die hun radioprotocol spreekt. Deze pagina legt uit wat er is stopgezet en welke wegen er met Home Assistant zijn.

## Wat eQ-3 heeft stopgezet

Op 1 juli 2020 heeft eQ-3 MAX! officieel stopgezet en naar Homematic IP verwezen
([persbericht, Duits](https://www.presseportal.de/en/download/document/5efc52643e00002dec62ebef-pi-wechsel-max-hmip.pdf)). Daaruit:

- De **MAX!-cloud** draaide tot **1 juli 2023**. Sindsdien werken de app en toegang op afstand via eQ-3 niet meer.
- **Lokale bediening en programmeren via de pc** zouden volgens eQ-3 daarna mogelijk blijven.
- Nieuwe apparaten verkocht ELV alleen zolang de voorraad strekte. Tweedehands zijn ze goedkoop te vinden.

De apparaten zelf hebben dus geen houdbaarheidsdatum. Wat ontbreekt, is een centrale die nog wordt onderhouden.

## De wegen met Home Assistant

| Je hebt … | Weg | Opnieuw inleren? |
|---|---|---|
| een MAX! Cube met originele firmware en bent tevreden | ingebouwde integratie "MAX! Cube" (`maxcube`): alleen instellen via YAML, geen apparaatconfiguratie, geen inleren in HA, in HA als "legacy" ingedeeld | nee |
| een MAX! Cube en wilt alles in Home Assistant | [Vanaf de MAX! Cube](umstieg/cube.md): de Cube wordt uitgelezen, met a-culfw geflasht en dient daarna eq3_max als radiomodule | nee |
| Homegear of FHEM | [Vanaf Homegear](umstieg/homegear.md) of [vanaf FHEM](umstieg/fhem.md) | nee |
| alleen apparaten, geen centrale (of een defecte Cube) | een [CUL-stick](loslegen/hardware.md) aanschaffen of een [ESP32-radiomodule bouwen](loslegen/esp32-funkmodul.md) en de apparaten in eq3_max [inleren](handbuch/anlernen.md) | ja |

Welke functies elke weg biedt, staat in de [vergelijking](vergleich.md).

## Veelgestelde vragen

??? question "De MAX!-app toont niets meer. Is mijn Cube kapot?"
    Waarschijnlijk niet. De app liep via de cloud van eQ-3, en die is sinds juli 2023 uitgeschakeld. De Cube blijft lokaal regelen en Home Assistant kan hem aanspreken, met de originele firmware via de ingebouwde integratie of geflasht via eq3_max.

??? question "Mijn Cube is defect. Moet ik alles opnieuw inleren?"
    De apparaten onthouden het radioadres van hun centrale. Is de Cube nog uit te lezen, dan neemt de [overstap vanaf de Cube](umstieg/cube.md) dat adres mee en hoeft niets opnieuw ingeleerd te worden. Lukt uitlezen helemaal niet meer, dan is het adres verloren: zet de apparaten terug naar de fabrieksinstellingen en leer ze in eq3_max in. Een nanoCUL aan een USB-poort van de HA-box of een ESP32 met CC1101 vervangt de Cube.

??? question "Loont dat nog, of kan ik beter naar Homematic IP overstappen?"
    Werkende MAX!-apparaten weggooien is duur en onnodig. Met eq3_max draaien ze lokaal, zonder cloud en zonder extra dienst, met weekprogramma's, koppelingen en apparaatconfiguratie vanuit Home Assistant. Wie later toch naar Homematic IP gaat, kan beide naast elkaar in Home Assistant gebruiken en kamer voor kamer vervangen.

??? question "Kan ik tweedehands MAX!-apparaten bijkopen?"
    Ja. Na een fabrieksreset kunnen tweedehands thermostaten en raamcontacten in eq3_max [ingeleerd](handbuch/anlernen.md) worden, ook als ze eerder aan een andere centrale hingen.
