# Overstappen vanuit FHEM

Voor FHEM-installaties met **CUL_MAX** (nanoCUL of CUL). Geen enkel apparaat hoeft opnieuw te worden ingeleerd.
Overzicht en vereisten: [Overstappen](index.md).

!!! note "Nieuw in 0.11.2"
    De converter is nieuw; hij heeft tot nu toe op één echte FHEM-installatie gedraaid (#21). Feedback is
    welkom.

## Wat wordt overgenomen

| Uit FHEM | In eq3_max |
|---|---|
| Adres van de CUL_MAX | hetzelfde centrale-adres, geen nieuw inleren |
| Radioadres, serienummer (reading `SerialNr`), type | apparaat in Home Assistant |
| Attribuut `alias` (anders de FHEM-naam) | apparaatnaam |
| Reading `groupid` | groep |
| Readings `peers`/`peerIDs` | koppelingen |
| Configuratie (comfort, eco, maximum, minimum, correctie, raam-open-temperatuur en -duur, boost, ontkalking, maximale klepopening, klepcorrectie) | `number.*`/`select.*` |
| Readings `weekprofile-<n>-<day>-time/-temp` van de thermostaten (vanaf 0.11.4) | weekprogramma op de pagina ‘eQ-3 MAX!’ en in de kaart |

Er zijn geen entiteits-ID's om uit FHEM over te nemen; automatiseringen uit FHEM worden in Home
Assistant opnieuw opgebouwd.

## 1. Het exportbestand aanmaken

[`tools/fhem_export.py`](https://github.com/ma-schmitz/eq3_max/blob/main/tools/fhem_export.py)
heeft alleen Python 3 nodig en draait op de FHEM-host. Twee manieren, één is genoeg:

- **Vanaf de FHEM-opdrachtregel** (werkt ook met configDB): voer
  `jsonlist2 TYPE=MAX,TYPE=CUL_MAX` uit, sla de uitvoer op als `jsonlist.json`, daarna

  ```bash
  python3 fhem_export.py --jsonlist jsonlist.json
  ```

- **Uit de bestanden:** voer eerst `save` uit in FHEM (de readings staan in `fhem.save`), daarna

  ```bash
  python3 fhem_export.py --cfg /opt/fhem/fhem.cfg --save /opt/fhem/log/fhem.save
  ```

Het script schrijft `eq3_max_export.json` en toont het **centrale-adres**.

Apparaten zonder `SerialNr` (in FHEM aangemaakt via autocreate in plaats van inleren) worden opgesomd.
Het serienummer staat op het typeplaatje van het apparaat; geef het door met `--serial MAX_0a1b2c=KEQ0123456` (herhaalbaar).

Het exportbestand bevat de adressen en serienummers van je apparaten – plaats het niet openbaar.

## 2. Overstappen

1. **Stop FHEM** of schakel daar de MAX!-apparaten uit. Nooit twee centrales tegelijk.
2. Kopieer `eq3_max_export.json` naar `/config/eq3_max_export.json`.
3. Stel eq3_max in ([Instellen](../loslegen/einrichtung.md)): voer hetzelfde centrale-adres in, kies
   **JSON** bij ‘Apparaten importeren’.
4. Controleer: thermostaten verschijnen met hun volgende statusmelding, raamcontacten de volgende keer
   dat ze opengaan. De pagina ‘eQ-3 MAX!’ toont de koppelingen per apparaat.

## Al overgestapt?

Wie vóór 0.11.4 is overgestapt, heeft de weekprogramma's nog niet in eq3_max. Ze kunnen
achteraf worden overgenomen zonder opnieuw in te stellen: maak het exportbestand opnieuw aan met de actuele
`fhem_export.py` (FHEM hoeft niet te draaien, `--cfg`/`--save` of een opgeslagen `jsonlist2`-uitvoer
volstaat), zet het op `/config/eq3_max_export.json` en voer de actie
[`eq3_max.import_week_profile`](../handbuch/aktionen.md#eq3_maximport_week_profile) uit. Er wordt niets
verzonden. Raam-open-duur, maximale klepopening en klepcorrectie (vóór 0.11.2 niet overgenomen) stel je
met de hand in eq3_max in.
