# Installatie

## Vereisten

- **Home Assistant 2026.8** of nieuwer (het eigen logo van de integratie verschijnt vanaf 2026.9).
- Een **radiomodule** met MAX!-ondersteuning, zie [Hardware](hardware.md):
  een nanoCUL via USB, een met a-culfw geflashte MAX! Cube in het netwerk of een ESP32 met
  CC1101 via wifi ([ESP32-radiomodule bouwen](esp32-funkmodul.md)).
- Afkomstig van Homegear of een oudere installatie: lees eerst [Overstappen](../umstieg/index.md).

## Installeren

=== "Via HACS"

    1. Open HACS en zoek naar **eQ-3 MAX!**.
    2. Open de integratie en kies **Downloaden**.
    3. Herstart Home Assistant.

=== "Handmatig"

    1. Kopieer de map `custom_components/eq3_max` uit de repository naar
       `/config/custom_components/` op de HA-box (SSH-add-on of Samba).
    2. Herstart Home Assistant.

Ga daarna naar **Instellingen → Apparaten & diensten → Integratie toevoegen**, zoek naar
‘eQ-3 MAX!’ en volg het [instellen](einrichtung.md).

!!! tip "Updates"
    Het opnieuw laden van de integratie laadt geen nieuwe Python-code. **Herstart** Home Assistant
    na elke update.
