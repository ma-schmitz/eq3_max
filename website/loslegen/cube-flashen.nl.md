# MAX! Cube flashen

Een MAX! Cube met de firmware van eQ-3 wordt een radiomodule voor eq3_max: met **a-culfw**
spreekt hij hetzelfde protocol als een nanoCUL, alleen via het netwerk
([Hardware](hardware.md)).

!!! danger "Nieuw in 0.12.0 – getest op een echte Cube"
    De Cube-assistent is gebouwd volgens de
    [a-culfw-handleiding voor de Cube](https://github.com/heliflieger/a-culfw/blob/master/culfw/Devices/CUBe/README.md)
    en heeft een echte Cube geflasht (Windows 11,
    [verslag](https://github.com/ma-schmitz/eq3_max/discussions/25)). Flashen **wist de
    eQ-3-firmware definitief**; die is niet te herstellen. Laat in een
    [discussie](https://github.com/ma-schmitz/eq3_max/discussions) weten hoe het ging – dank je!

**Eerst de apparaten veiligstellen.** Zonder export moeten na het flashen alle apparaten
opnieuw worden ingeleerd. De assistent doet de export als stap 2; details in
[Vanaf de MAX! Cube](../umstieg/cube.md).

## Wat je nodig hebt

- Een computer met **Python 3** (Linux, macOS of Windows) en een USB-kabel (micro-USB).
- De firmware **`a-culfw_1.26.08_build_324.zip`** uit de
  [a-culfw-downloadmap](https://www.mediafire.com/folder/iuf7lue8r578c/a-culfw) (gelinkt door
  het [a-culfw-project](https://github.com/heliflieger/a-culfw)). Daaruit uit de map `CUBe`:
  `bootloader_CUBE.bin` (alleen bij de eerste installatie) en `CUBE_BL.bin` (de firmware);
  `CUBEx4_BL.bin` is voor Cubes met vier radiomodules.
- **bossac** van [BOSSA](https://github.com/shumatech/BOSSA/releases) (Linux: pakket
  `bossa-cli`) – of onder Windows SAM-BA van Microchip, zoals in de a-culfw-handleiding.
- Gereedschap om de Cube te openen en een brug voor de contacten **J1** (jumper of draadje).

!!! warning "Niet fensoft/a-culfw"
    [fensoft/a-culfw](https://github.com/fensoft/a-culfw) heeft een vergelijkbare naam en draait
    ook op de Cube, maar is een aparte firmware voor MQTT met een andere flash-indeling en een
    eigen bootloader. Met eq3_max is die niet getest. Kopieer de `CUBE_BL.bin` daarvan niet naar
    een Cube met de gebruikelijke a-culfw-bootloader, ook al is de bestandsnaam gelijk.

## Met de Cube-assistent

Download [`tools/cube_flash.py`](https://github.com/ma-schmitz/eq3_max/blob/main/tools/cube_flash.py)
samen met
[`tools/cube_export.py`](https://github.com/ma-schmitz/eq3_max/blob/main/tools/cube_export.py)
in dezelfde map en start:

```bash
python3 cube_flash.py
```

De browser opent een pagina die je stap voor stap begeleidt (de pagina zelf is Duits of
Engels). Ze draait alleen op je eigen computer (`127.0.0.1`). Export, ruwe gegevens en
uitgepakte firmware komen in de map waarin het script gestart is; mag het daar niet schrijven
(bijv. onder `C:\Program Files`), dan in `eq3_max-cube` in je gebruikersmap. Pagina en console noemen
de map (anders: `--work <map>`; bossac op een ongebruikelijke plek: `--bossac <pad>`).

1. **Vooraf** – aanwijzingen lezen, bevestigen.
2. **Apparaten veiligstellen** – IP van de Cube invoeren, exporteren. Het **centrale-adres**
   noteren.
3. **Firmware kiezen** – het ZIP-bestand; de controlesom wordt gecontroleerd.
4. **eQ-3-firmware wissen** – Cube overal van loskoppelen, openen, J1 overbruggen, USB kort
   aansluiten en weer los, brug verwijderen, USB weer aansluiten. De assistent zoekt het
   apparaat (USB `03eb:6124`).
5. **Bootloader schrijven** – bossac schrijft `bootloader_CUBE.bin` en zet „vanaf flash
   starten”. Daarna USB loskoppelen.
6. **a-culfw installeren** – „Schijven onthouden”, dan de knop aan de onderkant ingedrukt
   houden, USB aansluiten, loslaten: LED D1 knippert snel, er verschijnt een USB-schijf. De
   assistent kopieert `CUBE_BL.bin` erop; de Cube start opnieuw, D1 knippert elke seconde.
7. **Controleren** – Cube aan het netwerk; de assistent zoekt hem (MAC `00:80:41…`) en vraagt
   de versie op poort 2323 op.

Daarna eq3_max instellen zoals beschreven in [Vanaf de MAX! Cube](../umstieg/cube.md#3-overstappen).

## Met de hand

Dezelfde stappen zonder assistent, volgens de a-culfw-handleiding:

1. Cube openen, **J1** overbruggen, USB kort aansluiten en weer los (wist de flash), brug
   verwijderen, USB weer aansluiten.
2. Bootloader schrijven, bijv.
   `bossac --port=/dev/ttyACM0 --erase --write --verify --boot=1 --reset bootloader_CUBE.bin`
   (Windows: `--port=COM5`). Met SAM-BA: board `at91sam7x256-ek` of `at91sam7x512-ek`,
   tabblad Flash, `bootloader_CUBE.bin` versturen, vergrendelen van de flash **weigeren**,
   script „Boot from Flash (GPNVM2)” uitvoeren.
3. Knop aan de onderkant ingedrukt houden, USB aansluiten, loslaten; `CUBE_BL.bin` naar de
   verschenen schijf kopiëren.
4. Aan het netwerk, controleren: `nc <cube-ip> 2323`, dan `V` – antwoord ongeveer
   `V 1.26.08 a-culfw … CUBe`.

## Update van een Cube met a-culfw

Alleen stap 6 en 7 van de assistent (of 3 en 4 met de hand). In plaats van de knop start ook
het commando `B01` de bootloader.
