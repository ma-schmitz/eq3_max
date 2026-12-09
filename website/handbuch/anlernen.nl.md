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
