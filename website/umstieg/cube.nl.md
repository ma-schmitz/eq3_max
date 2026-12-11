# Overstappen vanaf de MAX! Cube

Voor installaties die nog op de **MAX! Cube met de originele firmware van eQ-3** draaien (MAX!-software,
app of de integratie ‘MAX! Cube’ van Home Assistant). Overzicht en vereisten:
[Overstappen](index.md).

!!! danger "Nieuw in 0.12.0 – getest op een echte Cube, meer reacties welkom"
    De export is gebouwd volgens het gedocumenteerde Cube-protocol en gecontroleerd met de
    voorbeeldgegevens van het project python-maxcube-api. De eerste overstap vanaf een echte Cube (10 apparaten,
    Windows 11) is gelukt: export, flashen en overname werkten
    ([verslag](https://github.com/ma-schmitz/eq3_max/discussions/25)). Dat is tot nu toe één Cube.

    **Het flashen van de Cube is praktisch niet terug te draaien.** Als het exportbestand niet klopt, zou
    daarna elk apparaat opnieuw moeten worden ingeleerd. Dus: maak de export aan, controleer het resultaat
    (stap 2) en laat het bij voorkeur zien in een
    [discussie](https://github.com/ma-schmitz/eq3_max/discussions) voordat je flasht.
    Elke reactie helpt alle anderen – dank je wel!

## Twee rollen van de Cube

De Cube komt bij de overstap twee keer voor, in twee verschillende rollen:

1. **Vooraf, met originele firmware: de bron.** Hij kent alle apparaten, kamers en weekprogramma's
   en zijn eigen radioadres. Het script leest ze uit.
2. **Daarna, geflasht met a-culfw: de radiomodule.** Dan is hij alleen nog het radiodeel van
   eq3_max, net als een nanoCUL ([Hardware](../loslegen/hardware.md)). In plaats van hem te flashen kun je
   hem ook in een la leggen en een nanoCUL gebruiken.

Geen enkel apparaat hoeft opnieuw te worden ingeleerd, omdat eq3_max daarna met **hetzelfde radioadres**
zendt als de Cube.

## Wat wordt overgenomen

| Van de Cube | In eq3_max |
|---|---|
| radioadres van de Cube | hetzelfde centrale-adres, geen nieuw inleren |
| radioadres, serienummer, type, naam van elk apparaat | apparaat in Home Assistant |
| kamer | groep; de kamernamen staan in het exportbestand (`room`) |
| apparaten van een kamer | koppelingen (afgeleid, zie hieronder) |
| configuratie van radiatorthermostaten (comfort, eco, maximum, minimum, correctie, raam-open-temperatuur en -duur, boost, ontkalking, maximale klepopening, klepcorrectie) | `number.*`/`select.*` |
| configuratie van wandthermostaten (comfort, eco, maximum, minimum, correctie, raam-open-temperatuur, boost) | `number.*`/`select.*` |
| weekprogramma's van de thermostaten | weekprogramma op de pagina ‘eQ-3 MAX!’ en in de kaart |

!!! warning "Koppelingen worden afgeleid"
    De Cube vertelt alleen welk apparaat in welke kamer staat, niet de koppelingen zelf. Het script
    gaat ervan uit dat de Cube binnen een kamer heeft gekoppeld: thermostaten met elkaar en met de
    wandthermostaat, raamcontacten met alle thermostaten en de wandthermostaat. Eco-schakelaars krijgen
    geen koppelingen. Of dat klopt, is het eerste wat je na de overstap controleert (stap 4).

Als je de integratie ‘MAX! Cube’ van Home Assistant (`maxcube:`) gebruikte, behoud je je **entiteits-ID's**:
na het instellen toont een reparatie de oude entiteiten (thermostaten, raamcontacten, batterij);
als je die bevestigt, nemen de entiteiten van eq3_max hun plaats in, met ruimte, naam, pictogram, aliassen en
labels. Automatiseringen, dashboards en geschiedenis blijven werken. Dat geldt ook voor
[MassiPi/maxcube](https://github.com/MassiPi/maxcube), dat de ingebouwde integratie onder dezelfde naam vervangt:
de ventielsensor (`…_valve_aperture`) en de verbindingsstoring (`…_link_error`) worden ook overgenomen.

## 1. Het exportbestand aanmaken

!!! tip "Alles in één: de Cube-assistent"
    [`tools/cube_flash.py`](../loslegen/cube-flashen.md) begeleidt in de browser bij export,
    flashen en controleren. Wie hem gebruikt, doet stap 1 en 3.1 daar.

[`tools/cube_export.py`](https://github.com/ma-schmitz/eq3_max/blob/main/tools/cube_export.py)
heeft alleen Python 3 nodig en draait op elke computer in hetzelfde netwerk als de Cube.

1. Sluit alles wat met de Cube praat: de MAX!-software, de app en, in Home
   Assistant, de integratie ‘MAX! Cube’ (haal `maxcube:` uit `configuration.yaml` en
   herstart; de entiteiten blijven bestaan voor de overname). De Cube bedient één verbinding tegelijk.
2. Exporteren:

   ```bash
   python3 cube_export.py --host 192.0.2.50 --dump cube_dump.txt
   ```

Het script maakt verbinding met poort 62910 en leest alleen wat de Cube bij het verbinden aan elk programma
stuurt; het stuurt hem niets. Het schrijft `eq3_max_export.json`, toont het **centrale-adres**
en somt de kamers met hun apparaten op. `cube_dump.txt` bewaart de ruwe gegevens; met
`--from-dump cube_dump.txt` kan de export later zonder de Cube worden herhaald.

Het exportbestand en de dump bevatten adressen en serienummers van je apparaten – zet ze nergens
openbaar neer. Voor vragen is de uitvoer van het script genoeg.

## 2. Controleren voordat je flasht

- **Aantal apparaten:** evenveel als de MAX!-software toont?
- **Kamers:** staat elk apparaat in de juiste kamer?
- **Centrale-adres:** zes hexadecimale cijfers, noteer het.
- Bekijk in `eq3_max_export.json` de `week_profile` van een thermostaat: komt die overeen met het
  weekprogramma in de MAX!-software?

Klopt er iets niet, flash dan niet, maar meld het in een
[discussie](https://github.com/ma-schmitz/eq3_max/discussions).

## 3. Overstappen

1. **De radiomodule voorbereiden:** flash de Cube met a-culfw
   ([MAX! Cube flashen](../loslegen/cube-flashen.md), het eenvoudigst met de Cube-assistent) of sluit een nanoCUL aan.
   Vanaf nu mag geen Cube met originele firmware meer zenden – nooit twee centrales tegelijk.
2. Kopieer `eq3_max_export.json` naar `/config/eq3_max_export.json`.
3. Stel eq3_max in ([Instellen](../loslegen/einrichtung.md)): voer het **centrale-adres uit
   stap 1** in (niet de standaardwaarde `C0FFEE`), kies **JSON** bij ‘Apparaten importeren’. Zolang
   `maxcube:` nog geladen is, weigert eq3_max het instellen.
4. Open onder **Instellingen → Reparaties** ‘Entiteiten van een voorganger kunnen worden overgenomen’ en
   bevestig.

## 4. Controleren na de overstap

1. Thermostaten melden zich met hun volgende statusmelding, raamcontacten bij de volgende keer openen.
   Stel vanuit Home Assistant een temperatuur in: de thermostaat moet die bevestigen.
2. **Koppelingen:** open in een kamer met een raamcontact het raam. Gaan de thermostaten van de
   kamer naar de raam-open-temperatuur, dan klopt de aanname.
3. Bekijk het weekprogramma van een thermostaat op de pagina ‘eQ-3 MAX!’.

Laat ons in een [discussie](https://github.com/ma-schmitz/eq3_max/discussions) kort weten
of het gelukt is – ook als alles goed ging.
