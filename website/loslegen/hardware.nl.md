# Hardware

eq3_max heeft een **radiomodule** nodig (868 MHz, MAX!-ondersteuning). Twee mogelijkheden – en
vanaf 0.13.0 een derde om zelf te bouwen: [ESP32 + CC1101](#esp32-cc1101-zelfbouw-vanaf-0130).

| | nanoCUL | MAX! Cube met a-culfw |
|---|---|---|
| Aansluiting | USB op de HA-box | netwerk (LAN) of USB |
| Firmware | culfw (bijv. `1.66 nanoCUL868`) | a-culfw voor de Cube |
| Instellen | verbinding ‘USB-stick’, poort uit `/dev/serial/by-path/` | in het netwerk gevonden (‘Netwerk doorzoeken’ of door Home Assistant zelf ontdekt), anders host en poort 2323 |
| Zendbudget (1 %) | eq3_max remt af tot 36 s per uur (standaard); culfw met budgetcontrole weigert daarnaast zelf (`LOVF`) | a-culfw handhaaft het zelf (`LOVF`) |
| Status | beproefd in continu bedrijf | in gebruik in twee verdere installaties met geflashte Cubes |

!!! info "Alle zijn uitwisselbaar – en te combineren"
    De apparaten onthouden niet de radiomodule maar het **centrale-adres**, en
    eq3_max stelt dat bij het starten in (`Za<address>`). Wisselen nanoCUL ↔ Cube ↔ ESP32: opties →
    ‘Verbinding wijzigen’, niets hoeft opnieuw te worden ingeleerd. Meerdere tegelijk, bijv. één per verdieping:
    zie [Meerdere radiomodules](../handbuch/funkmodule.md).

## nanoCUL (USB)

- Veel nanoCUL's hebben een CH341-converter (USB-ID `1a86:7523`) **zonder serienummer**.
  Kies dus altijd `/dev/serial/by-path/…`, nooit `by-id`.
- 38400 baud, initialisatiereeks `V`, `X21`, `Zr`, `Za000000` (vanaf 0.7.0; de integratie
  stuurt de bevestigingen aan raamcontacten, schakelaars en wandthermostaten zelf met
  `Zf`; als de hoofdmodule een netwerkmodule is, blijft die bij `Za<address>` met de
  bevestiging door de firmware). Opdrachten gaan de deur uit met `Zs`.

!!! note "Zendbudget: hoogstens 1 % zendtijd"
    In de 868-MHz-band mag elke zender hoogstens 1 % van de tijd zenden, dus 36 s per uur.
    eq3_max meet dat (`sensor.eq3_max_sendezeit_1h`, ‘Zendtijd 1u’) en houdt zich eraan met
    de **rem**, die bij nieuwe items aan staat. Sommige culfw-builds controleren het
    budget niet zelf – dan zorgt de rem er alleen voor; hij moet aan blijven.

    De firmware houdt een eigen tegoed bij en vult per seconde 10 ms aan. Hoeveel ze in
    reserve houdt, hangt af van het apparaat (broncode van a-culfw): **nanoCUL en CUL 9 s**,
    **MAX! Cube en MapleCUN 36 s**; na een herstart van de module is het de helft daarvan.
    Is de reserve op, dan weigert ze te zenden (`LOVF`). eq3_max wacht dan en probeert het
    elke 10 s opnieuw; een telegram met wekpreambule (ongeveer 1,1 s) gaat na bijna twee
    minuten de deur uit. Er gaat niets verloren, het duurt alleen even: een heel
    [weekprogramma](../handbuch/aktionen.md#eq3_maxset_week_profile) (7 tot 14 telegrammen) past in de reserve
    van de Cube, op de nanoCUL duurt het een kwartier en meer. Intussen toont de
    pagina ‘eQ-3 MAX!’ ‘radiomodule wacht op zendtijd’ bij de radiomodule, en het logboek toont
    `culfw refused to send … (LOVF)` één keer per opdracht.

!!! warning "Na het zenden niets meer ontvangen? Eerst de USB-poort wisselen."
    Lijkt de stick doof – de firmware antwoordt, zenden werkt, maar de ontvangst valt na
    de eerste uitzending weg –, dan ligt de oorzaak vaak niet bij de stick maar bij de USB-poort: zijn
    spanning zakt in onder de zendstroom. Gebruik een andere poort, een korte verlengkabel of een
    actieve hub. Kies daarna in de opties het nieuwe `by-path`-pad.

## MAX! Cube met a-culfw (netwerk)

De MAX! Cube heeft dezelfde radiochip als een CUL. Geflasht met **a-culfw** spreekt hij hetzelfde
tekstprotocol als de nanoCUL, alleen via TCP. Voordeel: aangesloten met een netwerkkabel kan
hij staan waar de radio-ontvangst goed is.

1. **Flash** hem met de Cube-assistent of volgens de handleiding van het a-culfw-project:
   [MAX! Cube flashen](cube-flashen.md). De
   eQ-3-firmware gaat daarbij verloren; `maxcube` en de eQ-3-software werken daarna
   niet meer.
2. **Sluit hem aan op het LAN.** De Cube krijgt zijn adres via DHCP; wijs er bij voorkeur een vast
   adres aan toe in de router.

    !!! warning "Stroom alleen uit een voeding, niet uit een router of computer"
        Hangt de Cube aan het LAN en haalt hij tegelijk zijn stroom uit een USB-poort
        die hem als apparaat aanspreekt (FRITZ!Box, NAS, Raspberry Pi, pc), **dan herstart hij
        tijdens radiobedrijf steeds weer**: opdrachten blijven onbevestigd, de radiomodule
        wordt af en toe rood. Dit is een bekende, openstaande bug in a-culfw. Oplossing: een
        eenvoudige USB-voeding of een pure laadkabel zonder datalijnen.

3. **In eq3_max:** na korte tijd meldt Home Assistant de Cube zelf onder
   ‘Ontdekt’ (vanaf 0.7.0). Kies anders bij het instellen **‘Netwerk doorzoeken’**, of
   voer het adres handmatig in (host = IP, poort 2323).
4. **Handmatig controleren** als hij niet wordt gevonden: `nc <cube-ip> 2323`, typ dan `V` –
   het antwoord is iets als `V 1.26.08 a-culfw … CUBe`.

    !!! note "Hoe de Cube wordt gevonden"
        a-culfw maakt zich in het netwerk niet bekend. eq3_max bevraagt daarom de
        adressen in het netwerk van Home Assistant op poort 2323 met `V`. Home Assistant
        herkent de Cube zelf aan zijn netwerkadres: a-culfw kent bij de eerste start
        `00:80:41:xx:xx:xx` toe. Verandert het IP-adres van een zo gevonden Cube later,
        dan werkt eq3_max het zelf bij.
5. Laat de optie **‘Zendtijd begrenzen tot 36 s per uur’** aan staan (standaard
   bij nieuwe items). a-culfw controleert het budget daarnaast zelf (reserve van de Cube 36 s);
   is die op, dan weigert hij te zenden (`LOVF`), eq3_max wacht dan en zendt
   zodra er weer tijd vrij is (zie de opmerking hierboven).

Als de Cube herstart (stroomstoring, firmware), merkt eq3_max dat vanaf 0.7.0 na ongeveer
een halve minuut: een netwerkmodule waarvan 20 s niets is binnengekomen, wordt naar zijn
status gevraagd en zo nodig opnieuw ingesteld. Het logboek toont dan `lost its settings (it
restarted)` of `does not answer any more`.

Valt de verbinding weg, dan merkt eq3_max dat na ongeveer 90 s en maakt opnieuw verbinding; na 15
minuten verschijnt de reparatiemelding ‘CUL niet bereikbaar’. Ontvangt de Cube niets
meer, dan helpt alleen een herstart van de Cube – opnieuw verbinden reset zijn radiomodule niet.

Een Cube met **originele firmware** wordt eerst uitgelezen en daarna geflasht; de apparaten
blijven daarbij ingeleerd: [Vanaf de MAX! Cube](../umstieg/cube.md).

## ESP32 + CC1101 (zelfbouw, vanaf 0.13.0)

Een ESP32 met CC1101-radiomodule en de ESPHome-component `eq3_max_radio` is voor eq3_max een
**netwerkmodule zoals een geflashte Cube** (wifi, poort 2323). Als **hoofdmodule** antwoordt hij
bovendien zelf voor de [virtuele apparaten](../handbuch/virtuelle-geraete.md), zodat de virtuele
wandthermostaat ook zonder USB-stick werkt. Onderdelen, bedrading voor DevKit, S3 en ESP32-CAM,
firmware en toevoegen: [ESP32-radiomodule bouwen](esp32-funkmodul.md).
