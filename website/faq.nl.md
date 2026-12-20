# FAQ

??? question "De klep blijft op 0 % hoewel het koud is"
    Na een herstart (bijv. een los batterijcontact) blijft de thermostaat in de
    installatiemodus hangen en toont ‘InS’. Druk op de **boostknop** van de thermostaat.
    In HA herken je dit zo: klep 0 %, huidige temperatuur beweegt niet,
    geen radiofouten.

??? question "De stick ontvangt niets meer"
    De integratie opent de poort zelf opnieuw en maakt bij aanhoudende problemen een
    reparatiemelding aan. **Wissel eerst de USB-poort**: vaak zakt de spanning van de poort in tijdens het
    zenden (zie [Hardware](loslegen/hardware.md)). Kies daarna in de opties het nieuwe
    `by-path`-pad.

??? question "Wie bevestigt de berichten van de apparaten aan de centrale?"
    Wat apparaten naar de centrale sturen (raamcontact 0x30, instelopdracht van de
    wandthermostaat 0x40, schakelaar 0x50), heeft een bevestiging nodig. Tot en met 0.6.x gaf de culfw
    die zelf (`Za<address>`). Sinds 0.7.0 bevestigt bij een USB-hoofdmodule de integratie,
    precies één keer en via de module die het bericht als eerste afleverde;
    bij een netwerk-hoofdmodule doet de firmware dat nog steeds. Een ESP32 met CC1101 als
    hoofdmodule (vanaf 0.13.0) bevestigt daarnaast voor de virtuele apparaten. Waarom: zie
    [Meerdere radiomodules](handbuch/funkmodule.md). 0x60/0x70 zijn broadcasts en worden
    niet bevestigd.

??? question "De wandthermostaat toont alleen de doeltemperatuur, het menu-item ‘S-A’ ontbreekt"
    Zolang de wandthermostaat aan een centrale (hier de CUL) is ingeleerd, vergrendelt hij zijn
    configuratiemenu; ‘S-A’ (wisselen doel/huidig) verschijnt niet. De centrale stelt het
    display via de radio in: vanaf 0.8.0 via `select.…_anzeige` of op de pagina ‘eQ-3 MAX!’, tabblad
    Configuratie, **Display** instellen (zie [Apparaatconfiguratie](handbuch/konfiguration.md)).

??? question "Wordt de MAX!-tussenstekker ondersteund?"
    Vanaf 0.8.0 wordt hij ingeleerd en verschijnt hij met RSSI en ‘laatst gezien’; bedienen kan
    nog niet, omdat nergens is gedocumenteerd welke telegrammen hij zendt. Zijn telegrammen staan in het logboek (‘plug
    adapter, not supported yet’). Een opname in een issue helpt om hem toe te voegen.

??? question "Een thermostaat toont plotseling 12 °C"
    Meestal is het de **eigen raam-open-detectie van de thermostaat**: daalt de gemeten
    temperatuur snel, dan gaat hij uit van een open raam en schakelt hij voor de raam-open-duur naar de
    raam-open-temperatuur (fabrieksinstelling 12 °C, 15 min), ook zonder
    raamcontact. Uitschakelen kan met `fenster_dauer` (raam-open-duur) 0
    (zie [Apparaatconfiguratie](handbuch/konfiguration.md)).
    Blijft de 12 °C staan nadat een raam is gesloten, controleer dan je eigen
    automatiseringen: een verwarmingsregeling die bij het openen van een raam een momentopname maakt en die bij het
    sluiten terugzet, kan de raam-open-temperatuur terugzetten. Bij de
    blauwdruk ‘Advanced Heating Control’ helpt de optie *Legacy restore*.

??? question "Werkt dit ook met een geflashte MAX! Cube?"
    Ja. Geflasht met a-culfw is de Cube een van de mogelijke radiomodules (naast de nanoCUL en
    een ESP32 met CC1101),
    via het netwerk (poort 2323) of via USB; geflashte Cubes draaien in twee verdere
    installaties. Een Cube met originele firmware wordt eerst uitgelezen en geflasht, de
    apparaten blijven daarbij ingeleerd: [Vanaf de MAX! Cube](umstieg/cube.md). Details over de
    radiomodule: [Hardware](loslegen/hardware.md).

??? question "eQ-3 is met MAX! gestopt. Hoe lang werken mijn apparaten nog?"
    De apparaten hebben geen cloud nodig, alleen een centrale; in 2023 is alleen de cloud voor de
    app en toegang op afstand uitgeschakeld. Wat dat betekent en welke wegen er zijn:
    [MAX! blijven gebruiken](weiter-nutzen.md).

??? question "Een thermostaat is defect – moet ik alles opnieuw instellen?"
    Nee. Leer het nieuwe apparaat in en kies het bij het oude onder ‘Apparaat vervangen’; naam,
    instellingen, koppelingen en entiteits-ID's blijven. Zie [Apparaat vervangen](handbuch/anlernen.md#apparaat-vervangen).

??? question "Sommige ruimtes worden veel sneller warm dan andere"
    Vaak neemt het water de makkelijkste weg door de snelle ruimtes. eq3_max kan de ruimtes
    vergelijken en de snelle afknijpen: [Hydraulisch inregelen light](handbuch/abgleich.md).

??? question "Waarom duurt een instelopdracht soms tot ongeveer 13 seconden?"
    Elk telegram heeft een wekpreambule van 1 s nodig. Komt de bevestiging niet binnen 3 s,
    dan wordt het tot drie keer herhaald. Wordt het apparaat tegelijk bediend (wandthermostaat,
    schakelaar), dan kunnen radiotelegrammen elkaar overlappen.

??? question "Kan ik meerdere radiomodules tegelijk gebruiken?"
    Ja, allemaal met hetzelfde centrale-adres. Elk apparaat zendt via de module waaraan het is
    toegewezen; omschakelen werkt zonder opnieuw in te leren. Zie
    [Meerdere radiomodules](handbuch/funkmodule.md).
