# Wat is er nieuw

De belangrijkste toevoegingen van de laatste versies – alle details in de [changelog](changelog.md).

## 0.14 – Huiskaart, apparaat vervangen en hydraulisch inregelen

| Nieuw | Waarvoor | Meer |
|---|---|---|
| **Huiskaart** | alle MAX!-ruimtes per gebied op één dashboardkaart, met huidige en doeltemperatuur, klep, open ramen en zwakke batterijen; zet het huis of losse gebieden op afwezig en toont wie de opdracht nog niet heeft bevestigd – ook zonder beheerdersrechten; wens van Black2Jack77 | [Thermostaatkaart](handbuch/karte.md#huiskaart) |
| **Beheerkaart** | de pagina „eQ-3 MAX!” als kaart in een eigen dashboard, voor beheerders | [Thermostaatkaart](handbuch/karte.md#beheerkaart) |
| **Apparaat vervangen** | een defecte thermostaat, raamcontact of eco-knop in één stap vervangen door een nieuw ingeleerd apparaat; naam, ruimte, instellingen, koppelingen en entiteits-ID's blijven; wens van lpaolini | [Apparaten inleren](handbuch/anlernen.md#apparaat-vervangen) |
| **Hydraulisch inregelen light** | vergelijkt hoe snel de ruimtes opwarmen en knijpt de snelle af via „klep maximaal”; uit, alleen voorstellen of automatisch; met een bewegende grafiek van het huis op de pagina en als kaart; idee van Hansjshx | [Hydraulisch inregelen](handbuch/abgleich.md) |
| **Stille radiatoren besparen zendtijd** | een radiatorthermostaat die de virtuele wandthermostaat niet meer antwoordt, krijgt de ruimtetemperatuur minder vaak | [Virtuele apparaten](handbuch/virtuelle-geraete.md) |

## 0.13 – ESP32 als radiomodule

| Nieuw | Waarvoor | Meer |
|---|---|---|
| **Instellingen uit het apparaat lezen** (0.13.1) | onbekende instellingen en ontbrekende weekprogramma's vraagt eq3_max bij het apparaat op in plaats van fabrieksinstellingen te raden; alleen als een apparaat niet antwoordt, helpt een reparatie | [Configuratie](handbuch/konfiguration.md) |
| **Weekvoorbeeld tijdens bewerken** (0.13.1) | de weekbalken tonen gestreept wat zo meteen wordt geschreven – bijdrage van Hansjshx | [Thermostaatkaart](handbuch/karte.md) |
| **Beter leesbare kaart** (0.13.1) | batterij- en radiostoring als melding met tekst in plaats van rode bediening, grotere knoppen | [Thermostaatkaart](handbuch/karte.md) |
| **ESP32 + CC1101 als radiomodule** | een zelfgebouwde radiomodule voor een paar euro, via wifi aangesloten zoals een geflashte Cube; ESPHome-component `eq3_max_radio` uit deze repository, voorbeelden voor DevKit, S3 en ESP32-CAM | [ESP32-radiomodule bouwen](loslegen/esp32-funkmodul.md) |
| **Virtuele wandthermostaat zonder USB** | als hoofdmodule antwoordt de ESP zelf voor de virtuele apparaten – de virtuele wandthermostaat werkt zo ook via wifi | [Virtuele apparaten](handbuch/virtuelle-geraete.md) |
| **Vergelijking met esphome-max** | welke ESP-weg bij wie past | [Vergelijking](vergleich.md) |

## 0.12 – Overstappen vanaf de MAX! Cube

| Nieuw | Waarvoor | Meer |
|---|---|---|
| **Overstappen vanaf de MAX! Cube** | `cube_export.py` leest apparaten, kamers, configuratie en weekprogramma's uit de Cube met originele firmware; daarna de Cube met a-culfw flashen, geen apparaat opnieuw ingeleerd; entiteits-ID's van de integratie ‘MAX! Cube’ blijven | [Vanaf de MAX! Cube](umstieg/cube.md) |
| **Cube-assistent** | `cube_flash.py` begeleidt in de browser bij export, flashen met a-culfw en controle | [MAX! Cube flashen](loslegen/cube-flashen.md) |
| **Warmtevraag en blauwdrukken** | `sensor.eq3_max_waermebedarf` toont hoeveel warmte het huis nodig heeft; kant-en-klare blauwdrukken schakelen daarmee de warmtebron, verlagen bij afwezigheid en regelen vakanties | [Blauwdrukken](handbuch/blaupausen.md) |
| **Ontvangstoverzicht** | welke apparaten slecht worden ontvangen en welke radiomodule ze beter hoort | [Pagina](handbuch/seite.md) |
| **Nederlands** | instellen, entiteiten, meldingen, de pagina ‘eQ-3 MAX!’, de thermostaatkaart en de hele documentatie in het Nederlands | [Startpagina](index.md) |
| **Overname van MassiPi/maxcube** (0.12.1) | ook klepsensor en verbindingsstoring van deze herwerkte ‘MAX! Cube’-integratie worden overgenomen, entiteits-ID en geschiedenis blijven | [Vanaf de MAX! Cube](umstieg/cube.md) |
| **Vergelijking** (0.12.1) | eq3_max naast de integratie ‘MAX! Cube’ en MAX-via-Cul | [Vergelijking](vergleich.md) |

## 0.11 – Thermostaatkaart meegeleverd

![Thermostaatkaart](assets/karte/card-kompakt-en-light.png#only-light)
![Thermostaatkaart](assets/karte/card-kompakt-en-dark.png#only-dark)

| Nieuw | Waarvoor | Meer |
|---|---|---|
| **De thermostaatkaart wordt met de integratie meegeleverd** | niets apart te installeren; de integratie zet de kaart zelf als dashboardbron in, altijd in de passende versie | [Thermostaatkaart](handbuch/karte.md) |
| **Pictogrammen uit Home Assistant** | een eigen pictogram (bijv. voor vloerverwarming) en ‘Weergeven als’ deur of garagedeur verschijnen op de pagina en in de kaart | [Pagina](handbuch/seite.md) |
| **Ruimtes inklappen en ordenen** | de pagina ‘eQ-3 MAX!’ sorteren zoals je huis is ingedeeld, op de telefoon alleen de kamers open houden die je nodig hebt | [Pagina](handbuch/seite.md) |
| **‘Radiomodule wacht op zendtijd’** | toont of de integratie inhoudt of de radiomodule zelf weigert | [Pagina](handbuch/seite.md) |
| **Overstappen vanuit FHEM** (0.11.2, 0.11.4) | `fhem_export.py` maakt het exportbestand aan, inclusief configuratie en weekprogramma's; wie al is overgestapt, haalt de programma's op met `eq3_max.import_week_profile` | [Vanuit FHEM](umstieg/fhem.md) |

!!! info "Kaart tot nu toe via HACS geïnstalleerd?"
    Verwijder hem daar en laad de integratie opnieuw – in de dashboards verandert niets. Tot
    die tijd blijft de oude kaart in gebruik, en Reparaties toont een hint.

## 0.10 – Virtuele apparaten en minder zendtijd

| Nieuw | Waarvoor | Meer |
|---|---|---|
| **Virtueel raamcontact** | elk contact in Home Assistant (bijv. Zigbee) meldt ‘open’ rechtstreeks aan de thermostaten | [Virtuele apparaten](handbuch/virtuelle-geraete.md) |
| **Virtuele wandthermostaat** | elke temperatuursensor regelt een kamer zoals een echte wandthermostaat | [Virtuele apparaten](handbuch/virtuelle-geraete.md) |
| **Auto en handmatig zoals op het apparaat** | een doeltemperatuur in de modus Auto geldt tot het volgende schakelpunt, in Handmatig blijvend | [Bediening](handbuch/bedienung.md) |
| **Minder zendtijd** (0.10.1) | ongewijzigde dagen van het weekprogramma worden niet opnieuw verzonden; de zendtijd overleeft een herstart | [Acties](handbuch/aktionen.md#eq3_maxset_week_profile) |
| **Installatie via de HACS-zoekfunctie** | eq3_max staat in de standaardcatalogus van HACS | [Installatie](loslegen/installation.md) |

## 0.9 – Meer overzicht op de pagina

| Nieuw | Waarvoor |
|---|---|
| **De wachtrij bekijken** | welke opdracht nu wordt uitgezonden en wat nog wacht |
| **Waarschuwing bij het inleren** | een apparaat dat nog aan een andere centrale is ingeleerd, wordt herkend |
| **Koppelingsopdrachten annuleren** | een vastgelopen opdracht kan worden ingetrokken |
| **‘Aan’/‘Uit’ in plaats van 30,5/4,5 °C** | optioneel zoals op het display van de apparaten |
| **Overname pas na bevestiging** | entiteiten van Homegear of max_cul worden pas overgenomen nadat een reparatie is bevestigd |

## 0.8 – Kamers zoals bij de Cube

| Nieuw | Waarvoor | Meer |
|---|---|---|
| **Presets Comfort en Eco** | met één klik naar de ingestelde comfort- of eco-temperatuur, zoals met de toetsen op het apparaat | [Bediening](handbuch/bedienung.md#presets) |
| **Groeps-ID** | een doeltemperatuur die naar de wandthermostaat wordt gestuurd, bereikt de hele kamer met één telegram | [Koppelingen](handbuch/verknuepfungen.md#groeps-id-vanaf-080) |
| **Kamerwaarden** | comfort, eco, raam en boost gelden voor alle thermostaten van een kamer | [Apparaatconfiguratie](handbuch/konfiguration.md) |
| **Display doel/huidig op de wandthermostaat** | het display toont de huidige temperatuur | [Apparaatconfiguratie](handbuch/konfiguration.md) |
| **Huidige temperatuur opvragen** | radiatoren melden hun temperatuur regelmatig – voor geschiedenisgrafieken | [Apparaatconfiguratie](handbuch/konfiguration.md#huidige-temperatuur-opvragen-vanaf-080) |
| **Rechten** | apparaatinstellingen en weekprogramma's te vergrendelen voor gebruikers zonder beheerdersrechten | [Wie mag wat](handbuch/dienste.md#wie-mag-wat-vanaf-080) |
| **Eigen thermostaatkaart** | klep, batterij, radio en raam in één oogopslag, instellingen en weekprogramma in een pop-up | [Thermostaatkaart](handbuch/karte.md) |
