# Handboek

Dagelijks gebruik van de integratie ‘eQ-3 MAX!’.


eq3_max verbindt Home Assistant via de radio (868 MHz) rechtstreeks met eQ-3 MAX!-apparaten, via een
CUL-stick, een geflashte Cube of een ESP32 met CC1101 — zonder Homegear en zonder de Cube-software.

```
Thermostaten, raamcontacten, schakelaars  ⇄  radio 868 MHz  ⇄  radiomodule (USB/LAN/wifi)  ⇄  eq3_max in HA
```

Ondersteunde apparaten:

| Apparaat | Model (voorbeeld) | in HA |
|---|---|---|
| Radiatorthermostaat | BC-RT-TRX-CyN | Thermostaat (`climate`) + sensoren |
| Wandthermostaat | BC-TC-C-WM-2 | Thermostaat (`climate`) + sensoren |
| Raamcontact | BC-SC-Rd-WM-2 | Raamsensor (`binary_sensor`) |
| Eco-schakelaar | BC-PB-2-WM | Gebeurtenis (`event`) |

Elk apparaat verschijnt in HA als een eigen apparaat (met logo, serienummer, firmware en
radioadres als ‘Hardwareversie’) en hangt onder het apparaat **‘eQ-3 MAX!-radiomodule’**.

## Entiteiten

### Radiatorthermostaat (voorbeeld `ht_wohnzimmer`)

| Entiteit | Betekenis |
|---|---|
| `climate.ht_wohnzimmer` | Doeltemperatuur, huidige temperatuur, modus, preset |
| `sensor.ht_wohnzimmer_ventil` | Klepopening in % |
| `sensor.ht_wohnzimmer_temperatur` | Huidige temperatuur als eigen sensor, bijv. als kamertemperatuur van een ruimte (vanaf 0.11.6; **standaard uit**, omdat het apparaat haar alleen met zijn status meldt, zie [Huidige temperatuur opvragen](konfiguration.md#huidige-temperatuur-opvragen-vanaf-080)) |
| `binary_sensor.ht_wohnzimmer_lowbat` | Batterij zwak |
| `sensor.ht_wohnzimmer_rssi` | Signaalsterkte in dBm (diagnose) |
| `binary_sensor.ht_wohnzimmer_funkfehler` | Apparaat meldt een radiofout **of** een opdracht werd niet bevestigd (diagnose) |
| `binary_sensor.ht_wohnzimmer_gesperrt` | Bediening op het apparaat vergrendeld (diagnose) |
| `sensor.ht_wohnzimmer_zuletzt_gemeldet` | Tijdstip van de laatste melding (diagnose) |

**Attributen van de thermostaat:**

| Attribuut | Betekenis |
|---|---|
| `valve` | Klepopening (gelijk aan de kleppensensor) |
| `id` | Serienummer |
| `ausstehend` | (in behandeling) doeltemperatuur verzonden, maar nog niet bevestigd |
| `ausstehend_modus` | Modus van de openstaande opdracht |
| `bis` | (tot) eindtijd in de modus ‘Afwezig’ (door het apparaat gemeld) |
| `abwesend_temperatur` | (afwezigheidstemperatuur) uit de opties |

### Wandthermostaat

Zoals de radiatorthermostaat, maar zonder klep. `sensor.wt_…_temperatur` staat hier aan: de
wandthermostaat meldt zijn temperatuur om de paar minuten en is geschikt als kamertemperatuur
van de ruimte (ruimte bewerken → temperatuursensor).

### Raamcontact

`binary_sensor.fk_…_state` (aan = open), plus batterij en RSSI. Gekoppelde raamcontacten
zetten hun thermostaat **rechtstreeks via de radio** op de raam-open-temperatuur — dat
gebeurt ook als HA niet draait.

### Eco-schakelaar

`event.<button>` met de gebeurtenistypen `auto` en `eco`.
Elke druk op de schakelaar levert precies één gebeurtenis op; telegrammen die het apparaat
herhaalt, worden eruit gefilterd.

### Radiomodule

| Entiteit | Betekenis |
|---|---|
| `binary_sensor.eq3_max_verbunden` | Stick verbonden |
| `sensor.eq3_max_sendezeit_1h` | Zendtijd van het afgelopen uur in s (wettelijke grens: 36 s = 1 %) |
| `sensor.eq3_max_warteschlange` | Opdrachten in de wachtrij |
| `sensor.eq3_max_waermebedarf` | Warmtevraag: verst geopende klep in %, plus gemiddelde en per ruimte ([Blauwdrukken](blaupausen.md)), kleppen op het limiet en mediaan ([Inregelen](abgleich.md)) |
| `button.eq3_max_anlernen` | Opent het inleervenster voor 60 s |
