---
title: ESP32-radiomodule bouwen
description: Bouwhandleiding voor een eq3_max-radiomodule uit ESP32 en CC1101 – onderdelen, bedrading, ESPHome, toevoegen aan eq3_max.
---

# ESP32-radiomodule bouwen

Een ESP32 met een CC1101-radiomodule vervangt een stick of Cube: hij hangt via wifi aan het netwerk
en spreekt voor eq3_max hetzelfde als een geflashte Cube (poort 2323). Als **hoofdmodule** kan hij
meer: hij antwoordt zelf voor de [virtuele apparaten](../handbuch/virtuelle-geraete.md), zodat de
virtuele wandthermostaat ook zonder USB-stick werkt. De firmware is ESPHome met de component
`eq3_max_radio` uit deze repository.

**Werk:** ongeveer een uur. Hooguit soldeer je de pinheaders; met jumperkabels (Dupont) is er
helemaal geen soldeerbout nodig.

!!! note "Tot nu toe beproefd: de ESP32-CAM"
    Voor de test lag alleen een ESP32-CAM klaar; daarmee is de component in duurbedrijf beproefd.
    DevKit en S3 gebruiken de gebruikelijke SPI-pinnen van hun chip en dezelfde component, maar zijn
    nog niet op het apparaat getest – reacties graag in de
    [discussies](https://github.com/ma-schmitz/eq3_max/discussions).

## 1. Onderdelen

| Onderdeel | Waarop letten |
|---|---|
| ESP32 | klassieke DevKit (ESP32-WROOM), ESP32-S3 (DevKitC-1 en klonen, S3-Zero) of ESP32-CAM (AI-Thinker) |
| CC1101-module | de **868 MHz-uitvoering**. De vaker verkochte 433 MHz-uitvoering ziet er hetzelfde uit, maar ontvangt MAX! niet – let op de opdruk of de advertentie |
| Antenne | voor 868 MHz; meestal zit er een veer- of staafantenne bij |
| 8 jumperkabels | female–female, zo kort mogelijk |
| USB-voeding en -kabel | 5 V, een eenvoudige telefoonlader volstaat |
| alleen ESP32-CAM: USB-serieeladapter | voor het eerste flashen (de CAM heeft geen USB-aansluiting) |

## 2. Bedrading

![CC1101 aan ESP32](../assets/esp32/verkabelung.svg)

| CC1101 | ESP32 DevKit | ESP32-S3 | ESP32-CAM |
|---|---|---|---|
| VCC | 3V3 | 3V3 | 3V3 |
| GND | GND | GND | GND naast IO0 |
| SCK | GPIO18 | GPIO12 | IO14 |
| MOSI | GPIO23 | GPIO11 | IO13 |
| MISO | GPIO19 | GPIO13 | IO12 |
| CSN | GPIO5 | GPIO10 | IO15 |
| GDO0 | GPIO26 | GPIO4 | IO2 |
| GDO2 | vrij | vrij | vrij |

!!! danger "Alleen 3,3 V naar de CC1101"
    VCC van de CC1101 aan **3V3**, nooit aan 5V – 5 V maakt de module kapot.

- **ESP32-CAM:** op veel boards is de pin met opschrift **GND/R** geen massa. Neem de GND-pin naast
  IO0. Camera en SD-kaart niet plaatsen.
- **ESP32-S3:** gebruik de pinnen 0, 3, 45, 46 (opstartgedrag), 19/20 (USB), 26–37 (flash en PSRAM),
  43/44 (console) en de pin van de RGB-led niet. De tabel hierboven vermijdt ze.
- Houd de jumperkabels kort en leid de antenne niet vlak langs de ESP.

## 3. Firmware installeren

1. Installeer in Home Assistant de add-on **ESPHome Device Builder** (of ESPHome op een andere
   computer).
2. Maak een **nieuw apparaat** aan, naam bijvoorbeeld `eq3-max-radio`, type passend bij het board.
3. Neem de inhoud van het passende voorbeeld over:
   [`esp32.yaml`](https://github.com/ma-schmitz/eq3_max/blob/main/esphome/examples/esp32.yaml),
   [`esp32-s3.yaml`](https://github.com/ma-schmitz/eq3_max/blob/main/esphome/examples/esp32-s3.yaml) of
   [`esp32-cam.yaml`](https://github.com/ma-schmitz/eq3_max/blob/main/esphome/examples/esp32-cam.yaml).
   ESPHome haalt de component zelf uit deze repository (`external_components`, `ref: v0.13.1`).
4. Vul onder **Secrets** wifinaam en -wachtwoord en sleutels voor `api_key` en `ota_password` in
   (ESPHome stelt bij het aanmaken van een apparaat zelf een API-sleutel voor).
5. **Installeren.** De eerste keer via USB aan de computer ("Plug into this computer"), daarna gaat
   elke installatie via wifi.
   - **ESP32-CAM:** via de USB-serieeladapter (TX↔RX, RX↔TX, GND, **5 V aan de 5 V-pin van de CAM**
     – de 3,3 V-uitgang van de adapter is te zwak). Verbind voor het flashen IO0 met GND en druk kort
     op reset; haal de brug daarna weer weg.

Twee instellingen in de voorbeelden moeten blijven:

- `reboot_timeout: 0s` onder `api:` – anders herstart ESPHome de module elke 15 minuten zolang hij
  niet als ESPHome-apparaat in Home Assistant is opgenomen. eq3_max spreekt via poort 2323, niet via
  de ESPHome-API.
- `power_save_mode: none` bij wifi – houdt de bevestigingen snel (gemeten: 21 ms na het telegram).

## 4. Controleren

In het ESPHome-log (knop **Logs**) verschijnt na de start ongeveer:

```text
[C][eq3_max_radio]: eq3_max_radio 0.13.1:
[C][eq3_max_radio]:   CC1101-Version: 0x14
[I][eq3_max_radio]: wartet auf eq3_max an Port 2323
```

Staat er **"CC1101 antwortet nicht"** (CC1101 antwoordt niet), dan klopt de bedrading niet (meestal
MISO, CSN of 3,3 V) of is een soldeerpunt op de module slecht. Zodra een thermostaat zendt, toont het
log (niveau DEBUG) elk telegram met afzender, ontvanger, signaalsterkte en frequentieafwijking. De
meldingen van de component zijn voorlopig in het Duits.

De voorbeelden hebben ook de sensor **Uptime** (tijd sinds de laatste start). Valt die in Home
Assistant terug naar nul, dan is de module opnieuw gestart – bijvoorbeeld door een wankele voeding.

## 5. Toevoegen aan eq3_max

De apparaten blijven ingeleerd: ook de ESP zendt met het centrale adres van eq3_max.

- **Als extra radiomodule** (aanbevolen om uit te proberen): opties → **Radiomodules** →
  **"Netwerk-CUL toevoegen"**, host = IP van de ESP, poort 2323. Wijs daarna losse apparaten via hun
  keuze "Radiomodule" aan de ESP toe, zie [Meerdere radiomodules](../handbuch/funkmodule.md).
- **Als hoofdmodule:** opties → **"Verbinding wijzigen"**, host = IP van de ESP, poort 2323. Alleen
  dan antwoordt de ESP voor de virtuele apparaten. De thermostaten van een virtuele wandthermostaat
  moeten dan aan de hoofdmodule hangen.

"Netwerk doorzoeken" vindt de ESP ook. Geef de ESP in de router het liefst een vast IP-adres.

## Goed om te weten

- **Zendtijdbudget:** de ESP houdt zijn zendtegoed bij zoals een Cube (36 s voorraad, 18 s na een
  start) en weigert te zenden als het op is (`LOVF`). Laat de rem in eq3_max aan.
- **Eén verbinding:** de ESP accepteert maar één verbinding op poort 2323; een nieuwe verdringt de
  oude, eq3_max verbindt daarna vanzelf opnieuw.
- **Virtuele apparaten:** als hoofdmodule bevestigt de ESP uit een tabel die eq3_max na elke
  verbindingsopbouw stuurt. Die biedt plaats aan tot 32 virtuele apparaten. Als extra module
  bevestigt de ESP niet.
- **Veiligheid:** net als bij de Cube heeft poort 2323 geen wachtwoord. Gebruik de ESP alleen in je
  thuisnetwerk.
- **Licentie:** de component valt onder MIT, net als eq3_max. De gebouwde firmware bevat ESPHome
  (GPL-3.0); voor eigen gebruik verandert dat niets.
- **esphome-max** gebruikt dezelfde hardware, maar is een eigen systeem met een eigen integratie;
  ingeleerde apparaten moeten daar opnieuw worden ingeleerd. Zie [Vergelijking](../vergleich.md).
