# Opties en rechten

Alle acties (vroeger ‘diensten’) met velden en voorbeelden staan nu onder
[Acties en automatiseringen](aktionen.md).

## Een apparaat verwijderen

‘Apparaat verwijderen’ op de apparaatpagina verwijdert een apparaat alleen uit HA (geen radio-opdracht). Handig
voor apparaten die fysiek niet meer bestaan. Wil je een defect apparaat door een nieuw vervangen,
verwijder het dan niet, maar gebruik [Apparaat vervangen](anlernen.md#apparaat-vervangen) – entiteiten en verloop blijven.

## Opties

Instellingen → Apparaten & diensten → eQ-3 MAX! → Configureren. Het menu biedt
‘Instellingen’ (tabel hieronder), ‘Verbinding wijzigen’: USB-stick of netwerk (CUN, geflashte Cube,
host en poort, standaard 2323), en ‘Radiomodules’ (extra modules, zie
[Meerdere radiomodules](funkmodule.md)). De nieuwe verbinding wordt met `V` getest; een gewijzigde
verbinding start de integratie opnieuw, de instellingen niet.

| Optie | Standaard | Betekenis |
|---|---|---|
| Zendtijd begrenzen tot 36 s per uur | aan (nieuwe items) | houdt zich aan de wettelijke grens van 36 s per uur (1 %); opdrachten moeten dan soms wachten |
| Afwezigheidstemperatuur | 18,0 °C | voor de preset ‘Afwezig’ |
| Afwezigheidsduur (uren) | 24 u | voor de preset ‘Afwezig’ |
| Gebruikers zonder beheerdersrechten mogen apparaatinstellingen wijzigen | aan | comfort/eco, correctie, raam, boost, klep, display (entiteiten, thermostaatkaart); vanaf 0.8.0 |
| Gebruikers zonder beheerdersrechten mogen weekprogramma's wijzigen | aan | `set_week_profile`, `copy_week_profile`, thermostaatkaart; vanaf 0.8.0 |
| Doeltemperaturen 4,5 en 30,5 °C tonen als “Uit” en “Aan” | uit | alleen op de pagina ‘eQ-3 MAX!’, zoals op het display van de apparaten; de thermostaatentiteiten melden nog steeds de temperatuur; vanaf 0.9.1 |
| Hydraulisch inregelen light | uit | uit, alleen voorstellen of automatisch, zie [Hydraulisch inregelen](abgleich.md) |
| Buitentemperatuur | leeg | vrijwillig; opwarmingen bij 15 °C of meer buiten tellen dan niet |

## Wie mag wat (vanaf 0.8.0)

Home Assistant kent geen rechten per entiteit: elke gebruiker mag elke dienst aanroepen. eq3_max
controleert de aanroeper daarom zelf:

- **Alleen beheerders:** `factory_reset`, `link`, `unlink`, de keuze van de radiomodule en de
  inleerknop (vanaf 0.8.2), de pagina ‘eQ-3 MAX!’ met alles erop (apparaat vervangen,
  hydraulisch inregelen) en de beheerkaart. De huiskaart werkt zonder beheerdersrechten, ze
  gebruikt alleen `set_away`.
- **Volgens optie** (zie hierboven, standaard open): apparaatinstellingen en weekprogramma's.
- **Altijd open:** temperatuur, modus, presets, `set_away`, `set_time`.

Automatiseringen die door hun triggers worden gestart, hebben geen gebruiker en mogen alles. Start een gebruiker een
script of automatisering met de hand (dashboardknop, ‘Uitvoeren’), dan geldt de aanroep als die gebruiker en wordt
hij net zo gecontroleerd. Een geweigerde aanroep meldt
‘Alleen beheerders mogen dit doen’ of verwijst naar de optie.
