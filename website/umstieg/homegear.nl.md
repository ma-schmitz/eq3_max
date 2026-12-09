# Overstappen vanuit Homegear

Voor installaties met **Homegear** en de oude integratie **`homematic`** in Home
Assistant. Geen enkel apparaat hoeft opnieuw te worden ingeleerd, de entiteits-ID's blijven.
Overzicht en vereisten: [Overstappen](index.md).

## Wat wordt overgenomen

| Voorheen | In eq3_max |
|---|---|
| Radioadres van de centrale | hetzelfde afzenderadres, geen nieuw inleren |
| Serienummer, radioadres, type, firmware | apparaat in HA; naam uit de Homegear-metadata, anders van de oude entiteit |
| `climate.<name>` | `climate.<name>`, geschiedenis loopt door |
| `binary_sensor.<name>_state` (raamcontact) | `binary_sensor.<name>_state` |
| `binary_sensor.<name>_lowbat` | `binary_sensor.<name>_lowbat` |
| Templatesensor `sensor.<name>_ventil` | blijft onaangeroerd; verwijder hem eerst zelf, dan krijgt eq3_max de ID (stap 3) |
| Ruimte, weergavenaam, pictogram, aliassen, labels, ‘uitgeschakeld’, ‘verborgen’ | blijven behouden |
| Configuratie (comfort, eco, maximum, minimum, correctie, raam-open-temperatuur, boost, ontkalking) | `number.*`/`select.*` met attribuut `quelle: homegear` (bron) |
| Koppelingen | koppelingen per apparaat, `sensor.<name>_verknuepfungen` |
| `homematic.keypress` van de eco-schakelaars | `event.<name>` — **automatiseringen omzetten** (stap 7) |

**Niet overgenomen**, omdat Homegear ze niet uitvoert: raam-open-duur, maximale
klepopening, klepcorrectie. Daarna staan ze op de fabrieksinstelling (`quelle: werksvorgabe`).
Had je ze op het apparaat gewijzigd, stel ze dan opnieuw in eq3_max in.

**Nieuw** zijn `sensor.<name>_rssi`, bij thermostaten `binary_sensor.<name>_funkfehler` (radiofout),
`…_gesperrt` (vergrendeld) en `sensor.<name>_zuletzt_gemeldet` (laatst gezien), plus de entiteiten
van de radiomodule `*.eq3_max_*`.

## 1. Voorbereiden (bedrijf loopt door) { #vorbereiten }

1. **Het centrale-adres bepalen.** Het is de afzender in elk telegram dat Homegear
   zendt. Zoek in het Homegear-logboek naar `Sending (My-MAX-CUL` (interfacenaam uit
   `families/max.conf`):

   ```
   0B 4E 05 40 C0FFEE A1B004 01 66
   Length Counter Flags Type Source Dest  Group Payload
   ```

   Hier is het adres dus `C0FFEE`.

2. **De apparaten exporteren** terwijl Homegear draait:

   ```bash
   python3 tools/homegear_export.py --host <homegear-host> --port 2001 --out eq3_max_export.json
   ```

   Controleer: klopt het aantal apparaten? Hebben de wandthermostaat en gekoppelde thermostaten
   een `links`-item?

   Als alternatief bevraagt het instellingsdialoogvenster Homegear rechtstreeks (bron ‘Homegear’). Dat
   werkt alleen zolang Homegear draait. Het bestand is de veilige weg en blijft bewaard voor een tweede
   poging.

3. **Proefrun met het register.** Elk serienummer moet in het entiteitenregister voorkomen als
   homematic-item (`<SERIAL>` voor climate, `<SERIAL>_LOWBAT`, `<SERIAL>_STATE`).
   Ontbrekende items krijgen later nieuwe ID's.

4. **Namen controleren.** Levert Homegear geen namen, dan neemt eq3_max de weergavenamen van de
   oude entiteiten over. Andere namen worden als `name` in het exportbestand ingevuld.

5. Laat **groepen** in het exportbestand op `0` staan. eq3_max spreekt apparaten aan zonder groep; dat
   werkt ook voor apparaten die Homegear met een groep aansprak.

## 2. Back-up maken

- Volledige HA-back-up (Instellingen → Systeem → Back-ups).
- `/config/.storage/core.entity_registry` kopiëren.
- De Homegear-map op de host veiligstellen.

## 3. De HA-configuratie opruimen

Maak eerst van elk bestand een `.bak`-kopie.

- Verwijder het blok `homematic:` uit `configuration.yaml`.
- Verwijder hulpconstructies rond Homegear (REST-sensor ‘Homematic up’,
  automatiseringen voor opnieuw verbinden).
- Verwijder templatesensoren die waarden uit homematic-attributen nabouwen (`sensor.<name>_ventil`),
  **inclusief hun item onder Instellingen → Entiteiten**. eq3_max levert de waarden zelf, maar
  raakt template-entiteiten nooit aan: als er nog een op de ID zit, krijgt de eq3_max-entiteit een `_2`.
- `check_config` moet zonder fouten doorlopen.

## 4. De integratie installeren

- Kopieer `custom_components/eq3_max` naar `/config/custom_components/`.
- Kopieer het exportbestand naar `/config/eq3_max_export.json`.

## 5. Omschakelen

1. **Homegear stoppen.** Alleen stoppen, niet verwijderen (terugweg), autostart uit.
2. **De radiomodule aansluiten** (zie [Hardware](../loslegen/hardware.md)):
   - **nanoCUL:** Verplaats de stick van Homegear naar de HA-box en bepaal het pad:
     `ls -l /dev/serial/by-path/`. Altijd `by-path` gebruiken, nooit `by-id`.
   - **MAX! Cube met a-culfw:** Cube aan het LAN, controleren met `nc <cube-ip> 2323` en `V`.
     Homegear kan de Cube niet gebruiken, dus hij vervangt de stick.
3. **HA herstarten.** `homematic` mag daarna niet meer geladen zijn.
4. **De integratie toevoegen:** Instellingen → Apparaten & diensten → ‘eQ-3 MAX!’
   - Verbinding: ‘USB-stick’ met het `by-path`-item, of netwerk met het IP van de Cube en
     poort 2323
   - Centrale-adres: het vorige (bijv. `C0FFEE`), ook bij de Cube
   - Bron: JSON, `/config/eq3_max_export.json`
   - De apparatenlijst bevestigen
5. **De overname van de entiteiten bevestigen** (vanaf 0.9.0). eq3_max raakt de oude
   homematic-items niet uit zichzelf aan: Instellingen → Systeem → **Reparaties** toont ‘Entiteiten van een
   voorganger kunnen worden overgenomen’ met de lijst van betrokken entiteiten. Controleer de lijst, druk op
   **Verzenden** – pas dan worden de oude items verwijderd en gaan entiteits-ID, ruimte, naam, pictogram, aliassen
   en labels over naar de eq3_max-entiteiten. Tot die tijd staan die er met `_2` naast.

## 6. Acceptatietest

Controleer in deze volgorde en maak aantekeningen:

1. Alle apparaten aanwezig, alle thermostaten met waarden, na de bevestigde overname **geen `_2`-ID's**.
2. Doeltemperatuur op een thermostaat wijzigen → `ausstehend` (in behandeling) is na een paar seconden leeg.
3. Een apparaat dat Homegear met een groep aansprak, gericht instellen → alleen dit apparaat verandert.
4. Een raamcontact openen/sluiten → de entiteit volgt.
5. Op een eco-schakelaar drukken → `event.<name>` toont `auto` of `eco`.
6. De wandthermostaat verstellen → hij en de gekoppelde thermostaten volgen.
7. De pagina **‘eQ-3 MAX!’** openen → koppelingen zoals onder Homegear, configuratie met
   bron `homegear`.

## 7. Automatiseringen van schakelaars omzetten

`homematic.keypress` wordt evententiteiten:

```yaml
triggers:
  - trigger: state
    entity_id: event.taster
    not_from: unavailable
    not_to: unavailable
```

`not_to: unavailable` voorkomt dat er wordt getriggerd als de integratie opnieuw wordt geladen. De knop
wordt onderscheiden via `trigger.to_state.attributes.event_type` (`auto` of `eco`).

## 8. Observeren en opruimen

- 48 uur observeren: `binary_sensor.*_funkfehler`, `sensor.eq3_max_sendezeit_1h`,
  waarschuwingen ‘no ack’ in het logboek.
- Daarna de Homegear-container of -dienst verwijderen.

De zendtijdrem (36 s per uur) staat aan bij nieuwe items; daarmee blijft het ook bij een culfw zonder eigen budgetcontrole bij 1 %.

## Terugweg

!!! tip "In minder dan 15 minuten terug"
    Zolang Homegear alleen gestopt en niet verwijderd is, is dit de terugweg:


    1. Verwijder de integratie ‘eQ-3 MAX!’.
    2. Stick terug naar de Homegear-host, Homegear starten (als je naar de Cube was overgestapt,
       heb je hiervoor de oude stick nodig). Bij Docker daarna één keer herstarten,
       zodat de container het apparaat weer oppakt.
    3. De `.bak`-bestanden terugzetten, HA herstarten.
    4. Als ruimtes of namen ontbreken: HA stoppen, de geback-upte `core.entity_registry` terugkopiëren.
