# Instellen

Instellingen → Apparaten & diensten → **Integratie toevoegen** → ‘eQ-3 MAX!’. Het dialoogvenster
vraagt achtereenvolgens:

## 1. Verbinding

=== "USB-stick"

    Kies de stick onder `/dev/serial/by-path/…`. **Nooit `by-id`**: veel CUL-sticks
    hebben geen serienummer, twee identieke sticks zouden zo niet uit elkaar te houden zijn.

=== "Netwerk doorzoeken (vanaf 0.7.0)"

    Bevraagt elk adres in het netwerk van Home Assistant op poort **2323** (hoogstens 254,
    een paar seconden) en toont alles wat als culfw antwoordt, met adres en firmware-ID,
    bijv. `192.0.2.60 – V 1.26.08 a-culfw … CUBe`. Selecteren, verder. Modules die al
    zijn ingesteld, staan er niet bij. Een module in een ander netwerk (VLAN) of met een gewijzigde poort
    wordt niet gevonden; daarvoor is er de handmatige invoer.

    Ook een **ESP32 met CC1101** (ESPHome-component `eq3_max_radio`, vanaf 0.13.0) wordt zo
    gevonden; hij antwoordt met `V 0.13.0 eq3_max_radio caps=zv`. Bouwhandleiding:
    [ESP32-radiomodule bouwen](esp32-funkmodul.md).

    **Home Assistant meldt een geflashte MAX! Cube ook zelf** onder
    Instellingen → Apparaten & diensten → ‘Ontdekt’ (hij wordt herkend aan zijn netwerkadres
    `00:80:41:…`). Als er al een eQ-3 MAX!-item is, kan de Cube daar
    meteen als extra radiomodule aan worden toegevoegd.

=== "Netwerk: adres invoeren"

    Host (alleen naam of IP, geen `http://`) en poort, standaard **2323**. Voordat het verdergaat,
    stuurt het dialoogvenster `V`; als er binnen 5 s geen culfw antwoordt, toont het
    ‘Er antwoordde geen culfw (geen antwoord op V).’

## 2. Centrale-adres

Zes hexadecimale cijfers, standaard `C0FFEE`. MAX!-apparaten onthouden het adres van hun centrale.

!!! important "Bij het overstappen het oude adres behouden"
    Kom je van Homegear, FHEM of de Cube, voer dan **hetzelfde adres** in als voorheen. Dan hoeft geen
    enkel apparaat opnieuw te worden ingeleerd. Hoe je het vindt, staat onder
    [Vanuit Homegear](../umstieg/homegear.md#vorbereiten), [Vanuit FHEM](../umstieg/fhem.md) of
    [Vanaf de MAX! Cube](../umstieg/cube.md).

## 3. Apparaten importeren

| Bron | Wanneer |
|---|---|
| **JSON** | Exportbestand uit Homegear, FHEM (`tools/fhem_export.py`), de MAX! Cube (`tools/cube_export.py`) of een eerdere installatie (aanbevolen bij het overstappen) |
| **Homegear** | Homegear rechtstreeks bevragen zolang het nog draait |
| **geen** (`keine`) | Nieuwe installatie, apparaten worden daarna [ingeleerd](../handbuch/anlernen.md) |

De entiteits-ID's van de vorige `homematic`-integratie blijven behouden.

## Opties

Later onder **Configureren**:

| Menu-item | Inhoud |
|---|---|
| ‘Instellingen’ | Zendtijdrem (36 s per uur en module, aan bij nieuwe items), afwezigheidstemperatuur (18,0 °C) en afwezigheidsduur (24 u), vanaf 0.8.0 de rechten voor gebruikers zonder beheerdersrechten, vanaf 0.9.1 het tonen van 4,5 en 30,5 °C als “Uit” en “Aan” |
| ‘Verbinding wijzigen’ | USB ↔ netwerk of een andere poort/host, zonder de integratie opnieuw aan te maken |
| ‘Radiomodules’ | extra radiomodules (stick, Cube, ESP32) toevoegen en verwijderen, zie [Meerdere radiomodules](../handbuch/funkmodule.md) |

Een gewijzigde verbinding wordt net als bij het instellen met `V` gecontroleerd en laadt de
integratie opnieuw; de instellingen werken zonder herstart.

!!! tip "Werkt alles?"
    Dan is het project blij met een [⭐ op GitHub](https://github.com/ma-schmitz/eq3_max).
    Zo vinden andere MAX!-bezitters eq3_max makkelijker.
