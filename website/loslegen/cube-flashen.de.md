# MAX! Cube flashen

Aus einem MAX! Cube mit der Firmware von eQ-3 wird ein Funkmodul für eq3_max: mit **a-culfw**
spricht er dasselbe Protokoll wie ein nanoCUL, nur über das Netzwerk
([Hardware](hardware.md#max-cube-mit-a-culfw-netzwerk)).

!!! danger "Neu in 0.12.0 – an einem echten Cube erprobt"
    Der Cube-Assistent ist nach der
    [a-culfw-Anleitung für den Cube](https://github.com/heliflieger/a-culfw/blob/master/culfw/Devices/CUBe/README.md)
    gebaut und hat einen echten Cube geflasht (Windows 11,
    [Bericht](https://github.com/ma-schmitz/eq3_max/discussions/25)). Das Flashen **löscht die
    eQ-3-Firmware endgültig**; sie lässt sich nicht wiederherstellen. Bitte in einer
    [Diskussion](https://github.com/ma-schmitz/eq3_max/discussions) berichten, wie es lief – danke!

**Vorher die Geräte sichern.** Ohne Export müssen nach dem Flashen alle Geräte neu angelernt
werden. Der Assistent macht den Export als Schritt 2 mit; Einzelheiten unter
[Vom MAX! Cube](../umstieg/cube.md).

## Was gebraucht wird

- Ein Rechner mit **Python 3** (Linux, macOS oder Windows) und ein USB-Kabel (Micro-USB).
- Die Firmware **`a-culfw_1.26.08_build_324.zip`** aus dem
  [a-culfw-Downloadordner](https://www.mediafire.com/folder/iuf7lue8r578c/a-culfw) (vom
  [a-culfw-Projekt](https://github.com/heliflieger/a-culfw) verlinkt). Daraus werden
  `bootloader_CUBE.bin` (nur bei der Erstinstallation) und `CUBE_BL.bin` (die Firmware) aus dem
  Ordner `CUBe` gebraucht; `CUBEx4_BL.bin` ist für Cubes mit vier Funkmodulen.
- **bossac** aus [BOSSA](https://github.com/shumatech/BOSSA/releases) (Linux: Paket
  `bossa-cli`) – oder unter Windows SAM-BA von Microchip, wie in der a-culfw-Anleitung.
- Werkzeug, um den Cube zu öffnen, und eine Brücke für die Kontakte **J1** (Jumper oder Draht).

!!! warning "Nicht fensoft/a-culfw"
    [fensoft/a-culfw](https://github.com/fensoft/a-culfw) heißt ähnlich und läuft auch auf dem
    Cube, ist aber eine eigene Firmware für MQTT mit anderem Flash-Layout und eigenem
    Bootloader. Mit eq3_max ist sie nicht erprobt. Ihre `CUBE_BL.bin` nicht auf einen Cube mit
    dem üblichen a-culfw-Bootloader kopieren, auch wenn der Dateiname gleich ist.

## Mit dem Cube-Assistenten

[`tools/cube_flash.py`](https://github.com/ma-schmitz/eq3_max/blob/main/tools/cube_flash.py)
herunterladen, zusammen mit
[`tools/cube_export.py`](https://github.com/ma-schmitz/eq3_max/blob/main/tools/cube_export.py)
in denselben Ordner, und starten:

```bash
python3 cube_flash.py
```

Der Browser öffnet eine Seite, die Schritt für Schritt durchführt. Sie läuft nur auf dem
eigenen Rechner (`127.0.0.1`). Export, Rohdaten und entpackte Firmware landen im Ordner, in dem
das Skript gestartet wurde; darf es dort nicht schreiben (etwa unterhalb von `C:\Program Files`),
in `eq3_max-cube` im Benutzerordner. Seite und Konsole nennen den Ordner (anders: `--work <ordner>`;
bossac an ungewöhnlichem Ort: `--bossac <pfad>`).

1. **Vorab** – Hinweise lesen, bestätigen.
2. **Geräte sichern** – IP des Cubes eingeben, exportieren. Die **Zentralen-Adresse** notieren.
3. **Firmware wählen** – die ZIP-Datei; die Prüfsumme wird kontrolliert.
4. **eQ-3-Firmware löschen** – Cube von allem trennen, öffnen, J1 überbrücken, USB kurz
   anstecken und abziehen, Brücke entfernen, USB wieder anstecken. Der Assistent sucht das
   Gerät (USB `03eb:6124`).
5. **Bootloader schreiben** – bossac schreibt `bootloader_CUBE.bin` und stellt auf „von Flash
   starten“. Danach USB abziehen.
6. **a-culfw aufspielen** – „Laufwerke merken“, dann den Knopf an der Unterseite halten, USB
   anstecken, loslassen: LED D1 blinkt schnell, ein USB-Laufwerk erscheint. Der Assistent
   kopiert `CUBE_BL.bin` darauf; der Cube startet neu, D1 blinkt im Sekundentakt.
7. **Prüfen** – Cube ans Netzwerk; der Assistent sucht ihn (MAC `00:80:41…`) und fragt die
   Version auf Port 2323 ab.

Danach eq3_max einrichten wie unter [Vom MAX! Cube](../umstieg/cube.md#3-umziehen)
beschrieben.

## Von Hand

Dieselben Schritte ohne Assistent, nach der a-culfw-Anleitung:

1. Cube öffnen, **J1** überbrücken, USB kurz an- und abstecken (löscht den Flash), Brücke
   entfernen, USB wieder anstecken.
2. Bootloader schreiben, z. B.
   `bossac --port=/dev/ttyACM0 --erase --write --verify --boot=1 --reset bootloader_CUBE.bin`
   (Windows: `--port=COM5`). Mit SAM-BA: Board `at91sam7x256-ek` bzw. `at91sam7x512-ek`,
   Reiter Flash, `bootloader_CUBE.bin` senden, Sperren des Flash **verneinen**, Skript
   „Boot from Flash (GPNVM2)“ ausführen.
3. Knopf an der Unterseite halten, USB anstecken, loslassen; `CUBE_BL.bin` auf das erscheinende
   Laufwerk kopieren.
4. Ins Netzwerk, prüfen: `nc <cube-ip> 2323`, dann `V` – Antwort etwa
   `V 1.26.08 a-culfw … CUBe`.

## Update eines Cubes mit a-culfw

Nur Schritt 6 und 7 des Assistenten (bzw. 3 und 4 von Hand). Statt des Knopfs startet auch das
Kommando `B01` den Bootloader.
