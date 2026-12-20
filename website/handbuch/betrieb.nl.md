# Werking en storingen


## Waar je op moet letten

- `binary_sensor.*_funkfehler` — losse korte ‘Probleem’-fasen zijn normaal (radiobotsing);
  blijvend aan wijst op een onbereikbaar apparaat (batterij, bereik).
- `sensor.eq3_max_sendezeit_1h` — normaal ruim onder 36 s.
- `binary_sensor.*_lowbat` — batterijen vervangen.

## Zelfherstel

| Situatie | Reactie van de integratie |
|---|---|
| Stick uitgetrokken / poort weg / netwerk-CUL niet bereikbaar | elke 30 s opnieuw verbinden; na 15 min reparatiemelding ‘CUL niet bereikbaar’ |
| Stick ontvangt na het zenden niets | poort wordt **direct** opnieuw geopend (hoogstens één keer per radiostilte); openstaande opdrachten gaan daarna opnieuw de deur uit |
| Eén apparaat antwoordt niet, maar de radio werkt (andere apparaten worden gehoord) | het apparaat geldt als **stil**: geen verdere heropening vanwege dit apparaat, waarschuwing in het logboek ‘does not answer … check the device’; zijn opdracht gaat bij zijn volgende melding opnieuw de deur uit |
| 10 min zenden maar niets ontvangen | een watchdog opent de poort opnieuw; de tweede keer reparatiemelding ‘CUL-stick ontvangt niets’ |
| HA-herstart | alle waarden direct terug; de zendtijd van het afgelopen uur telt door (vanaf 0.10.1); openstaande opdrachten worden opnieuw verzonden, verlopen ‘Afwezig’-opdrachten verworpen |

Bij een storing worden entiteiten **niet** ‘niet beschikbaar’, maar houden ze hun laatste waarde — zo
slaan automatiseringen niet om.

## Reparatiemeldingen

| Melding | Betekenis |
|---|---|
| CUL niet bereikbaar | 15 min geen verbinding met de CUL (pad of `host:port` staat in de melding) |
| CUL-stick ontvangt niets | ook na twee herstarts geen ontvangst → andere USB-poort; netwerk-CUL stroomloos maken |
| Homematic-integratie nog actief | `homematic:` uit de YAML verwijderen, herstarten |

## Diagnose { #diagnose }

Apparaten & diensten → eQ-3 MAX! → ⋮ → ‘Diagnostische gegevens downloaden’: verbindingstype en doel, stickversie, verbinding, zendtijd,
wachtrij, alle apparaatstatussen, de laatste ruwe telegrammen per apparaat, de tabel van het hydraulisch inregelen
(`balancing`) en stille radiatorthermostaten van virtuele wandthermostaten (`silent_room_mates`).

**Telegramtrace.** De logger `custom_components.eq3_max.trace` schrijft op niveau `info`
elke regel naar (`-> Zs…`) en van de radiomodule (`<- Z…`) en ook het zendvenster van
slapende apparaten naar `home-assistant.log`. Zet hem aan in `configuration.yaml`:

```yaml
logger:
  logs:
    custom_components.eq3_max: debug
```

of tijdens bedrijf met de dienst `logger.set_level`. Dit is het logboek dat helpt bij ‘apparaat
reageert niet’ (bijvoorbeeld een raamcontact dat zijn koppeling niet aanneemt). Bewust
`info` in plaats van `debug`: Home Assistant OS schrijft `debug`-regels niet naar het logbestand.

## Raamcontacten en tijdstempels (vanaf 0.8.3)

eq3_max onthoudt wanneer een raam echt werd geopend of gesloten en zet na opnieuw laden of een herstart
dat tijdstip als `last_changed`. Automatiseringen die met ‘raam X minuten dicht’ werken (bijv.
de blauwdruk Advanced Heating Control) zien daardoor geen ‘net gesloten’ alleen omdat de
integratie opnieuw werd geladen. Geldt vanaf de eerste echte wijziging na de update.

## Beperkingen

- Temperaturen, klepinstellingen en weekprogramma’s leest eq3_max van het apparaat als het ze niet
  kent (vanaf 0.13.1, zie [Apparaatconfiguratie](konfiguration.md)). Andere instellingen zoals groep
  en koppelingen kunnen niet worden gelezen; de wandthermostaat meldt wel of hij de doeltemperatuur
  of de huidige temperatuur toont.
- Na een batterijwissel vraagt een wandthermostaat op het apparaat om datum en tijd; tijdens deze
  invoer accepteert hij geen radioantwoord. Zijn radiofoutmelding gaat weer uit zodra hij
  met succes een melding heeft afgeleverd.
- Waargenomen, oorzaak onbekend: na een nieuwe klepconfiguratie (boost, ontkalking, klepgrenzen)
  bevestigden de radiatorthermostaten van een kamer ongeveer een kwartier lang de temperatuurmeldingen van
  hun wandthermostaat niet, en de wandthermostaat zette een radiofout. Bij de volgende wijziging van de
  doeltemperatuur op de wandthermostaat werkte het weer.
