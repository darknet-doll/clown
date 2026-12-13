# Build progress

Where each arm stands, newest first. Steps refer to [BUILD.md](BUILD.md) and the
[Pod PCB Build](https://claude.ai/artifact/EFubpZgKECGwYLr3vCSfxH) walkthrough.

## Table bubbler — updated 2026-12-11

- **`firmware/table_bubbler` written, not yet flashed.** The pod board as a tabletop
  machine fired over WiFi (`/fire?ms=N` on `bubbler.local`); the palm switch still
  fires it by hand; every run is capped at 10 s. Compiles for XIAO_ESP32C3
- `fire.py` in the same folder stands in for the photo-booth Pi from the Mac
- Before flashing: fit the XIAO's antenna, write `secrets.h`, check the MAC is
  `ac:27:6e:7c:d7:2c`. The XIAO is still on `motor_test` until then
- `clown_arm` unchanged

## Arm 1 — updated 2026-12-11

### Done

- **Pod PCB: all 40 walkthrough steps finished**
  - Resistors, C2, C3, CR2, F1, Q1, J1, SW1, U1, U2, C1, XIAO, J2, J3 fitted
  - First power, chip, rail and XIAO power checks done
- **Readings at the end**
  - U2 supply (pin 14 → 7): **5.10 V** — a touch over 5.05, safe; retrim pending
  - XIAO 5V pin: **4.85 V**, the expected drop across CR2
- **J1 cell lead** = the PH2.0 plug cut off the kit's motor lead
- **SW1** = DaierTek KCD1 rocker on two red leads
- **U1 (MT3608) on this module: clockwise lowers the voltage**, counter-clockwise raises it
- **J2** (strip, SM-3): socket half on the board
  - red = J2-1 +5V · white = J2-2 GND · green = J2-3 DATA
- **J3** (motor + trigger, SM-4): socket half on the board
  - blue = J3-1 M+ · red = J3-2 M− · green = J3-3 TRIG · black = J3-4 GND
- **XIAO is flashed with `firmware/motor_test`** — same pins as the board, so it
  runs the bench test as-is
  - **2026-10-21:** found running a sketch that isn't in the repo (serial printed
    `up … frames … reset_reason`), strip dark. Reflashed `motor_test`, upload verified
  - **2026-10-31:** reflashed `motor_test` with the blower **pulsed at 5 Hz, 50%**
    while the trigger is held (was steady). Same change in `clown_arm`. Not yet tested on the bench
  - **2026-10-31:** battery stopped powering the XIAO after U1 was moved (red LED
    flickered, then dark). Flashed `firmware/vsense_probe` to read the cell from VSENSE:
    **0.00 V** at the board. Cause: **J1 intermittent** — cell fine, U1 fine fed direct,
    SW1 bridge changed nothing; reseating the cell plug brought it back (**3.65 V**).
    Still to do: wiggle-test J1, reflow J1 + U1 joints, strain-relieve U1.
    Wiggle test after reseating: steady 3.64–3.65 V. **Reflashed `motor_test`**, upload verified
  - **2026-10-31 bench run on battery:** trigger logged 11 clean press/release pairs
    (0.1–5 s holds, no bounce); blower pulsing and strip reported working
  - **2026-12-09:** 60 s serial watch on `motor_test` saw **no trigger presses**
    (raw 0 throughout) — not yet known if the trigger was squeezed in that window.
    **Flashed `firmware/motor_poke`** (MAC checked, upload verified) to drive the
    blower over serial with no trigger: sent a 3 s pulsed run and a 2 s steady run,
    both started and timed out cleanly on the XIAO side. Blower spin not yet confirmed
    by eye. **XIAO is on `motor_poke` now** — reflash `motor_test` before trigger tests
  - **2026-12-09: blower did not run** on either poke, and **trigger doesn't work
    either**. Added a VBATT readout to `motor_poke`: cell at the board **3.51 V**,
    and it **does not sag at all** during pulsed or steady runs (min 3.504 V), so the
    motor draws nothing. Trigger input stayed released throughout. Board power is
    fine; both dead together points at the **J3 lead / bench joins** (J3 seating,
    taped motor and microswitch joins) rather than Q1. Cell is getting low — charge it
  - **2026-12-09: found it** — J3 pigtail at the board end: only **red (J3-2)** and
    **green (J3-3)** are attached. **Blue (J3-1, M+) and black (J3-4, GND) are not**,
    which explains both faults (no motor supply, no trigger return). J3 plug and crimps
    checked fine. Walkthrough step "J3" solders all four (each "now"), and the 10-31
    bench run needed both, so these most likely **came loose since 10-31**, not
    never-soldered — check the pads for old solder before redoing them. To do:
    resolder blue and black, strain-relieve the J3 pigtail, rerun `motor_poke`
    (expect VBATT sag), reflash `motor_test` for the trigger
  - **2026-12-09:** red (J3-2) has now come off too — blue, red and black all off the
    board, green still on. Resoldering all three per walkthrough steps 37–38, with strain relief
  - **2026-12-10: trigger works again** — USB only (no cell, SW1 out), still on
    `motor_poke`: presses and releases both register, so J3 green and black are good.
    `motor_poke` only samples once a second, so contact bounce / flicker isn't ruled out.
  - **2026-12-10: blower works again** — J3 fully reattached, cell + SW1 in, `motor_poke`:
    pulsed and steady runs both confirmed by eye. Cell **3.51 V** idle, about
    **3.43 V** on the steady run, lowest dip **3.04 V** — close to the
    3.0 V cutoff, so charge it. **Reflashed `motor_test`**, upload verified
  - **2026-12-10: trigger fires the blower** — 6 clean press/release pairs on
    `motor_test` (0.7–2.0 s holds), no bounce, no resets; confirmed by eye.
    **J3 fault closed.** XIAO is on `motor_test`
  - **2026-12-11: flashed `firmware/table_bubbler`** (MAC checked, upload verified).
    No `secrets.h`, so it runs its own WiFi **bubbler-setup** → `http://192.168.4.1/`
    (Fire 1 s / Fire 3 s / Stop); boot log confirmed the network up. **XIAO is on
    `table_bubbler` now** — reflash `motor_test` or `clown_arm` for costume use.
    First cable tried was charge-only (red LED, no USB device)
  - **2026-12-11: on home WiFi** — `secrets.h` (gitignored) set to The Haus. First try
    timed out: the router is at about −70 dBm and the sketch's 8.5 dBm transmit power
    was too weak to be heard. A scan saw The Haus on 2.4 GHz (ch 6/11, WPA2/WPA3), a
    full-power join test got an IP. Fix: low power only on the sketch's own network.
    Reflashed: **joined, `http://bubbler.local/` (10.0.0.172) answers from the Mac**.
    Weak signal for its distance, and only 3 networks seen — check the antenna is clicked on.
  - **2026-12-11: fires from the page** — rocker on → cell read **3.51 V** settled
    (the firmware's averaged reading ramps up from 0 for a few seconds after power-up,
    so early reads are low). Blower ran from `bubbler.local`, confirmed by eye. **USB
    unplugged: XIAO stayed up on the cell alone** (no reset, still on WiFi, 3.50 V)
  - **2026-12-11: `bubbler.local` lag fixed** — lookups took 2.7–5 s (Mac waits for an
    IPv6 answer the XIAO never gave); by IP it was 0.03 s. Enabled IPv6 in the sketch,
    **reflashed over WiFi** (espota, no USB): `bubbler.local` now ~0.03 s
  - **2026-12-11: strip** set to 300 px (length unknown) with a 0.8 A cap; whole strip
    flares on fire. Real pixel count still to count and set
  - **2026-12-11: fires from the photobooth** — Photobooth `software/booth/bubbler.py`
    fires 3 s at every shutter. **Mac simulator: 3-photo session = 3 runs, none missed**,
    cell 3.52 → 3.40 V across them. Not yet run on the Pi (Pi was off the network)
  - **2026-12-12: on the Pi's Inferno booth.** Bubbles lagged: WiFi modem sleep (ping
    avg 103 ms, timeouts at −74 dBm). `WiFi.setSleep(false)`, **reflashed over WiFi**:
    ping avg ~20 ms, a request ~0.05 s
  - **2026-12-12: full-power spin-up (0.7 s); strip mirrors the booth's lights, and on its
    own is steady red, flashing red while firing** (embers / comet removed); new `chase` fx. **Flashed over WiFi**
    (2nd try; the 1st timed out while it kept dropping off WiFi at −73 dBm). Booth side
    (Photobooth `bubbler.py`) pushed to the Pi, which now looks `bubbler.local` up once:
    the lookup took 5–19 s and held the blower's keep-alive back
  - Board MAC `ac:27:6e:7c:d7:2c` (ESP32-C3 rev v0.4) — check it with esptool before
    flashing, to be sure which XIAO is on the cable
- **Kit blower separated from its switch** for the bench test
  - motor red → blue, motor black → red
  - microswitch's two wires → green and black

### In progress

- **Bench test with `motor_test`** — fit CR1, tape joins, then power up
  - CR1 (1N5819) across the two motor joins, **band on the motor-red / blue join**

### Next

- Bench test passes → flash `firmware/clown_arm` with the real pixel counts (BUILD step 8)
- Full BUILD step 6 bench test with the strip lit
  - retrim U1 to **5.00 V under load**, then lock the trimpot with nail polish
- Long runs (BUILD step 3): splice reel wire between the pigtails
  - motor pair 22 AWG twisted, trigger pair 26 AWG
  - still to make: wrist SM-4, trigger JST-ZH 2-pin, blower JST-SM 2-pin
- Arm 2

### Open questions — check before going on

- **C2 / C3:** confirm both are printed **"104"**. A loose cap marked "33" turned up
  (33 pF); if either fitted cap isn't 104, swap it
- **Cell splice:** the cell's own pigtail was cut by mistake and spliced back.
  Meter the plug (+ on the expected pin) before it goes on the kit charger
- **J1 joints:** had stray strands; confirm they were reflowed and J1 + to − reads OL with the cell out
