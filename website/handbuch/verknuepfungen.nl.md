# Koppelingen


Raamcontacten en wandthermostaten werken **rechtstreeks via de radio** op gekoppelde thermostaten.

- Weergave: `sensor.<device>_verknuepfungen` — aantal volledige koppelingen, attribuut
  `partner` (namen), `ausstehend` (in behandeling: lopende opdrachten met hun status).
- Aanmaken/verwijderen: acties `eq3_max.link` / `eq3_max.unlink` met twee apparaten; beide
  richtingen worden apart verzonden en bevestigd. Velden, toegestane paren en voorbeelden:
  [Acties en automatiseringen](aktionen.md#koppelingen).
- **Raamcontacten en eco-schakelaars slapen.** Opdrachten aan hen wachten tot ze melden:
  status ‘wacht op raamcontact – druk kort op de inleerknop (of open en sluit het raam)’ (schakelaar:
  één keer indrukken; bij beide werkt ook de inleerknop, het apparaat blijft ingeleerd). Er wordt
  zonder wekpreambule gezonden, 80 ms na het laatste telegram van het apparaat – één poging
  per gelegenheid, omdat een contact maar een ogenblik luistert nadat het zelf heeft gezonden.
  Meerdere gelegenheden per gebeurtenis zijn normaal: het contact meldt aan de centrale, dan
  aan elke partner, en aan onbereikbare partners minutenlang steeds opnieuw. Blijft de opdracht
  over meerdere gebeurtenissen heen op ‘wacht op …’ staan, dan helpt de telegramtrace
  ([Bedrijf](betrieb.md#diagnose)). **Vanaf 0.8.3** geeft eq3_max het na **5 meldingen zonder
  bevestiging** op: de opdracht staat dan op ‘mislukt’ en wordt pas met **‘Opnieuw
  verzenden’** weer geprobeerd – anders zou elke melding van het contact blijvend zendtijd kosten. **Vanaf 0.8.4**
  telt één ronde per gebeurtenis (herhalingen en meldingen aan partners binnen een paar seconden tellen één keer).
- **Contact zonder partners (vanaf 0.8.4):** een raamcontact dat nog met geen enkele thermostaat gekoppeld is,
  meldt alleen aan de centrale en gaat na diens bevestiging weer slapen – het raam openen en
  sluiten krijgt de opdracht dus nooit door. **Druk kort op zijn inleerknop** (led
  knippert): het contact meldt opnieuw aan de centrale en luistert een paar seconden; eq3_max zendt
  direct daarna de volgende wachtende koppeling (ook een ‘mislukte’). **Eén per druk:** na de eerste
  luistert het contact niet meer (#6); omdat het nu een partner heeft, volgen de andere bij de volgende
  raamgebeurtenis of de volgende druk. Nieuwe batterijen zijn niet genoeg, een contact
  meldt zich na een herstart niet opnieuw.
- **Verloren bevestiging (vanaf 0.8.6):** een contact of schakelaar die zijn gebeurtenis aan de partner meldt,
  draagt de koppeling – dat doet alleen een gekoppeld apparaat. Een nog openstaande wijziging (‘wacht op …’ of
  ‘mislukt’) geldt dan als bevestigd, er wordt niets opnieuw verzonden (#6).
- Statussen in `ausstehend`: in behandeling · wacht op … · mislukt (wordt opnieuw geprobeerd) ·
  **mislukt (geweigerd)** (het apparaat weigerde, geen automatische herhaling) ·
  eenzijdig (maar één kant kent de andere).
- Bekend (09.10.2026): een radiatorthermostaat **weigert het verwijderen van een wandthermostaat**;
  toevoegen werkt.
- Een fabrieksreset verwijdert ook de koppelingen bij de voormalige partners.
- **Een opdracht annuleren.** Een openstaande of mislukte opdracht kan worden verworpen zonder iets
  te zenden: knop **‘Opdracht annuleren’** ernaast op de pagina ‘eQ-3 MAX!’, of de actie
  [`eq3_max.cancel_link`](aktionen.md#eq3_maxcancel_link).
  Handig voor opdrachten die nooit kunnen slagen, bijv. een verwijdering die het apparaat weigerde. Koppelingen en
  opdrachten aan apparaten die uit de integratie zijn verwijderd, worden bij de volgende start verworpen; alleen een verwijdering
  die nog wacht, blijft staan, die kan nog aankomen.
- **Restanten van koppelingen (vanaf 0.7.0).** Nadat thermostaten zijn verwisseld of verplaatst, heeft een apparaat
  soms nog een partner die de integratie niet kent en die het apparaat zelf ook niet meer
  kent. Die partner bevestigt nooit: een wandthermostaat meldt bij elke wijziging van de doeltemperatuur een **radiofout**,
  een raamcontact herhaalt zijn telegram minutenlang. In de telegramtrace
  herken je het aan telegrammen van het apparaat naar een adres dat geen antwoord krijgt.
  Verwijder de partner, alleen op dit ene apparaat: [`eq3_max.unlink`](aktionen.md#eq3_maxunlink) met
  `force: true`.
  Naar de oude partner wordt niets gezonden. Bij raamcontacten wacht ook deze opdracht op de
  volgende raamgebeurtenis.

## Groeps-ID (vanaf 0.8.0)

Thermostaten van één groep nemen stelopdrachten samen over: de integratie zendt ze dan met
de groeps-ID, en elk apparaat van de groep volgt. Op de pagina ‘eQ-3 MAX!’, tabblad
**Koppelingen**, onder **Groeps-ID**:

- **Instellen**: voer een ID 1–255 in; **Verwijderen** haalt hem weer weg.
- **Voor de kamer toewijzen**: deze thermostaat en alle thermostaten die ermee gekoppeld zijn, krijgen één
  gemeenschappelijke ID die geen ander apparaat heeft (hebben ze al een gemeenschappelijke, dan blijft die). Alle **andere**
  thermostaten krijgen één keer ‘groep verwijderen’: de apparaten melden hun groep niet, en een oude ID
  uit de tijd van Cube of Homegear zou anders een thermostaat laten meevolgen die er niets mee te maken heeft.

De nieuwe ID geldt zodra het apparaat hem heeft bevestigd; tot dan staat hij op ‘in behandeling’, en
zonder bevestiging gaat hij bij de volgende melding van het apparaat opnieuw de deur uit. Na een
fabrieksreset krijgt het apparaat zijn ID automatisch terug.

**Waarom?** Een doeltemperatuur die HA naar de wandthermostaat zendt, wordt pas bij zijn
volgende ronde aan de radiatoren doorgegeven (gemeten 2–5 min). Met een gemeenschappelijke groep nemen alle apparaten van de kamer haar uit één
telegram over (gemeten 1–2 min; radiatoren luisteren alleen met tussenpozen).
