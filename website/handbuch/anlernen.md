# Pairing devices


1. Press `button.eq3_max_anlernen` (or **"Pair (60 s)"** on the "eQ-3 MAX!" panel) — 60 s
   pairing window.
2. Trigger pairing on the device (thermostat: hold the boost button until "Pair" appears;
   window contact/button: pairing button as described in the device manual).
3. The device appears automatically; the integration reloads once for it.

**With several radio modules** (from 0.7.0) the "eQ-3 MAX!" panel shows a selection
"Radio module for pairing" next to the button. With "all radio modules" (default) the device
gets the module that heard its pairing request first. If you choose a module, only that one
answers and the device is assigned to it; pairing requests heard only by the other modules
stay unanswered. Handy when the device lies next to one module but is meant to run through
another later – or the other way round. The button `button.eq3_max_anlernen` always pairs
through all modules.

**Nothing happens although the device sends its pairing request?** It is probably still paired
to another central (bought used, from another MAX! system) and addresses its request to that
one; the integration never answers it. While the pairing window is open the panel shows a hint
below the button and the log a warning ("… wants to pair but is still paired to the central
…"). Reset the device to factory settings (thermostat: batteries out, hold all buttons, insert
the batteries until "rES" appears) and pair it again.

After a **battery change** a known device re-registers by itself and keeps its values. If a
thermostat then shows "InS", press the boost button (see [FAQ](../faq.md)).

**Plug adapter (BC-TS-Sw-Pl, from 0.8.0):** is paired and appears, but only with RSSI and
"last seen"; it cannot be controlled yet. Its telegrams are in the log ("plug adapter, not
supported yet"). If you have one, a capture in an issue helps.

## Replacing a device

If a thermostat, window contact or eco button is broken or is to be swapped for another unit, pair the
new device first. Then open the **old** device on the "eQ-3 MAX!" page and pick the new one under
**Replace device** in the "Links" tab. Devices of the same type without links and without a group are
offered; radiator thermostat and radiator thermostat+ count as one type. Those paired within the last seven
days come first and are marked "new". If you pick an older one, the confirmation warns that its own
entities and history will be deleted.

After confirming, the new device takes over name, area, radio module, group, links (also to virtual
devices), settings, temperature polling and the known days of the week program. Entities, entity IDs
and history stay, automations keep working unchanged. The integration writes the week program in the
background; whatever does not get through is tried again with the device's next report and after every
restart.

The old device disappears from Home Assistant. A thermostat still gets a factory reset if it answers;
if the page reports that it was not acknowledged and the device is still mounted somewhere, reset it by
hand. Partners that had it linked are told to remove it. For a week, a freshly paired device shows a
hint that it might replace an old one.

Virtual devices are not replaced; change their source instead.
