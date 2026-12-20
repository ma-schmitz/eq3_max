# Apparaten inleren


1. Druk op `button.eq3_max_anlernen` (of op **‘Inleren (60 s)’** op de pagina ‘eQ-3 MAX!’) — 60 s
   inleervenster.
2. Start het inleren op het apparaat (thermostaat: boostknop ingedrukt houden tot ‘Pair’ verschijnt;
   raamcontact/schakelaar: inleerknop zoals beschreven in de handleiding van het apparaat).
3. Het apparaat verschijnt automatisch; de integratie wordt daarvoor één keer opnieuw geladen.

**Met meerdere radiomodules** (vanaf 0.7.0) toont de pagina ‘eQ-3 MAX!’ naast de knop een keuzelijst
‘Radiomodule voor het inleren’. Met ‘alle radiomodules’ (standaard) krijgt het apparaat de module
die zijn inleerverzoek als eerste heeft gehoord. Kies je een module, dan antwoordt alleen die en
wordt het apparaat aan haar toegewezen; inleerverzoeken die alleen de andere modules horen, blijven
onbeantwoord. Handig als het apparaat naast de ene module ligt, maar later via een andere moet
werken – of omgekeerd. De knop `button.eq3_max_anlernen` leert altijd via alle modules in.

**Er gebeurt niets, hoewel het apparaat zijn inleerverzoek zendt?** Dan is het waarschijnlijk nog
aan een andere centrale ingeleerd (tweedehands gekocht, uit een ander MAX!-systeem) en richt het zijn
verzoek aan die centrale; de integratie beantwoordt het nooit. Zolang het inleervenster open is,
toont de pagina een hint onder de knop en het logboek een waarschuwing (in het Engels: ‘… wants to pair but is still
paired to the central …’). Zet het apparaat terug naar de fabrieksinstellingen
(thermostaat: batterijen eruit, alle knoppen ingedrukt houden, batterijen erin tot ‘rES’ verschijnt)
en leer het opnieuw in.

Na een **batterijwissel** meldt een bekend apparaat zich vanzelf weer aan en behoudt het zijn
waarden. Toont een thermostaat daarna ‘InS’, druk dan op de boostknop (zie [FAQ](../faq.md)).

**Tussenstekker (BC-TS-Sw-Pl, vanaf 0.8.0):** wordt ingeleerd en verschijnt, maar alleen met RSSI en
‘laatst gezien’; schakelen is nog niet mogelijk. Zijn telegrammen staan in het logboek (‘plug adapter,
not supported yet’). Heb je er een, dan helpt een opname in een issue.

## Apparaat vervangen

Is een thermostaat, raamcontact of eco-knop defect of wil je hem door een ander exemplaar vervangen,
leer dan eerst het nieuwe apparaat in. Open daarna op de pagina ‘eQ-3 MAX!’ het **oude** apparaat en
kies in het tabblad ‘Koppelingen’ onder **Apparaat vervangen** het nieuwe. Aangeboden worden
apparaten van hetzelfde type zonder koppelingen en zonder groep; radiatorthermostaat en
radiatorthermostaat+ gelden als één type. Wat in de afgelopen zeven dagen is ingeleerd, staat bovenaan
en is gemarkeerd met ‘nieuw’. Kies je een ouder apparaat, dan waarschuwt de bevestiging dat zijn eigen
entiteiten en geschiedenis worden verwijderd.

Na bevestiging neemt het nieuwe apparaat naam, ruimte, radiomodule, groep, koppelingen (ook met
virtuele apparaten), instellingen, temperatuuropvraging en de bekende dagen van het weekprogramma over.
Entiteiten, entiteits-ID’s en geschiedenis blijven, automatiseringen werken ongewijzigd door. Het
weekprogramma schrijft de integratie op de achtergrond; wat niet doorkomt, probeert ze opnieuw bij de
volgende melding van het apparaat en na elke herstart.

Het oude apparaat verdwijnt uit Home Assistant. Een thermostaat krijgt nog een fabrieksreset als hij
antwoordt; meldt de pagina dat die niet bevestigd is en hangt het apparaat nog ergens, zet het dan met
de hand terug. Partners die eraan gekoppeld waren, krijgen de opdracht het los te koppelen. Een net
ingeleerd apparaat toont een week lang de hint dat het misschien een oud apparaat vervangt.

Virtuele apparaten worden niet vervangen; bij hen wijzig je de bron.
