# table_bubbler

The pod board as a tabletop bubble machine, fired over WiFi. Same pins and blower
drive as `clown_arm` (pulsed 5 Hz, kickstarted, same battery cutoff), except each run
starts with 0.7 s steady at full (`MOTOR_SPINUP_MS`) so the first bubbles come sooner. The costume
firmware is untouched.

- Something on the network asks for a run → the blower runs that long, then stops
  by itself
- The palm microswitch still works as a manual fire button
- Every run is capped at **30 s** (`MAX_RUN_MS`), however it started
- Optional strip on J2: steady red on its own, flashing red while the blower runs; a booth
  sends its Govee lights' look to replace that (2026-12-12: the ember glow and fire comet are gone). Set for the
  full 300-LED roll (`NUM_LEDS`) with strip current capped at 0.8 A — trim to the real count.
  Battery status shows **blue** on pixel 0

## Before flashing

- **Antenna fitted.** The XIAO ESP32-C3 has no antenna on the board — the small
  stick-on antenna clicks onto its U.FL socket. Without it, range is a few cm
- **Right board on the cable.** Check the MAC first:
  `esptool.py --port <port> read_mac` → expect `ac:27:6e:7c:d7:2c`
- **WiFi credentials:** `cp secrets.h.example secrets.h` and fill in the network.
  `secrets.h` is gitignored. Skip it and the board runs its own network instead

## Flash (USB, first time)

```sh
arduino-cli compile -b esp32:esp32:XIAO_ESP32C3 firmware/table_bubbler
arduino-cli upload  -b esp32:esp32:XIAO_ESP32C3 -p <port> firmware/table_bubbler
```

Or the Arduino IDE: board **XIAO_ESP32C3**, USB CDC On Boot **Enabled**. Serial
Monitor at 115200 prints the address it ends up on.

The build uses ~93% of the default app partition. If a later change won't fit,
switch the partition scheme to **Minimal SPIFFS (1.9MB APP with OTA)**.

## Where to find it

| Case | Address |
|---|---|
| Joined your WiFi | `http://bubbler.local/` |
| Couldn't join in 15 s, or no `secrets.h` | join WiFi **bubbler-setup** (password in `secrets.h`, default `bubblesbubbles`), then `http://192.168.4.1/` |

## Test it

- **Phone:** open the address above — Fire 1 s / Fire 3 s / Stop buttons, live status
- **This Mac** (stand-in for the Pi):
  ```sh
  firmware/table_bubbler/fire.py            # 3 s
  firmware/table_bubbler/fire.py 1.5
  firmware/table_bubbler/fire.py --status
  firmware/table_bubbler/fire.py --stop
  firmware/table_bubbler/fire.py --host 192.168.4.1 --status
  ```
- **Raw:** `curl 'http://bubbler.local/fire?ms=3000'`

## HTTP

| Request | Does | Reply |
|---|---|---|
| `GET /fire?ms=N` | Run N ms (default 3000, capped 10000) | `{"ok":true,"ms":3000}` · 409 when the battery cutoff has latched |
| `GET /stop` | Blower off now | `{"ok":true}` |
| `GET /status` | — | `vbat_mv`, `cell_present`, `firing`, `remote_ms_left`, `low`, `dead`, `mode`, `ip`, `rssi`, `uptime_s`, `max_run_ms` |

## The Pi, later

**Hooked up (2026-12-11):** the Photobooth repo's `software/booth/bubbler.py` fires
the bubbler at every shutter, from a thread, in every booth (attached in
`PhotoboothApp.run`). `BOOTH_BUBBLER=off` disables it, `BOOTH_BUBBLER=<host>` points
it elsewhere, `BOOTH_BUBBLER_MS` sets the run (default 3000). Not yet run on the Pi.

Same call, same file: copy `fire.py` across (stdlib only) and run it from the photo
hook, or one line of Python:

```python
urllib.request.urlopen("http://bubbler.local/fire?ms=3000", timeout=2)
```

- Ask for a duration, never "on" then "off" — if the network drops mid-run, the
  bubbler still stops on time
- If the Pi hosts its own hotspot for the bubbler, put that network's name and
  password in `secrets.h`

## Reflash over WiFi

After the first USB flash, `arduino-cli upload` (or the IDE's network port) can
target `bubbler.local` via ArduinoOTA. Set `OTA_PASS` in `secrets.h` to require a
password. The blower is forced off during an update.

`arduino-cli upload --protocol network` stops to ask for that password even when
it's empty, so it fails when nobody can type (scripts, Claude). Push the binary
with `espota.py` instead:

```sh
arduino-cli compile -b esp32:esp32:XIAO_ESP32C3 --output-dir build firmware/table_bubbler
python3 ~/Library/Arduino15/packages/esp32/hardware/esp32/<version>/tools/espota.py \
  -i bubbler.local -p 3232 -f build/table_bubbler.ino.bin
```

## IPv6

Enabled on purpose. A Mac looks up `bubbler.local` for both IPv4 and IPv6; with
IPv4 only, the IPv6 half went unanswered and every lookup stalled 3–5 s. With it
on, the Mac connects over IPv6 link-local and a request takes ~0.03 s.

## WiFi sleep off

`WiFi.setSleep(false)` when joining a router. With the default modem sleep the
radio woke only at the router's beacons: ping from the Pi averaged 103 ms (7–163),
and at −74 dBm some booth requests ran past its 2 s timeout, so the bubbles came
late. Off, ping averages ~20 ms and a request ~0.05 s. Costs some idle current.

## LED effects from the booth

`GET /led?fx=…&c=RRGGBB,…` sets the strip's effect until the next `/led` or a reboot:
`pulse` (colours in turn, `beat` ms each), `blink` (`rate` ms per on+off), `siren`, `solid`,
`flash` (a siren for `ms`, then back), `chase` (blocks of the first two colours running along), or
`auto` (the default: steady red, flashing red while the blower runs). Every photobooth sends its Govee lights' look through it, so the strip
pulses, blinks and sirens with them, and when the booth quits it goes back to `auto`
(Photobooth `booth/bubbler.py`, `Look`).

The run cap is 30 s (was 10): the booth keeps one run going from the countdown to the last
photo and through a print by re-sending a 2.5 s `/fire` every second.
