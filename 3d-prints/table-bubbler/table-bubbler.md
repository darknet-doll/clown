# Table Bubbler — v0 (not yet designed)

A tabletop bubble machine, theme **inferno**. The kit's blower head sits at the
front, pointing forwards; everything else slots into one open box behind it. Fired over
WiFi by a Pi (first pass: a Mac stands in), with the palm microswitch kept as a
manual fire button. Firmware: [firmware/table_bubbler/](../../firmware/table_bubbler/).

Reuses Arm 1's electronics as they are: the pod board in its sealed
[pod housing v9](../pod-housing/pod-housing.md) drops into the back of the box. The
themed shell is a box around proven parts, not a new electronics enclosure.

## Ground Truth

### Kit blower head (from [bubble-housing.md](../bubble-housing/bubble-housing.md), calipers 2026-10-05)

| ID | What | mm |
|---|---|---|
| B1 | Front ring OD (holds the wand wheel) | 37.50 |
| B2 | Overall length, ring face to back of motor bracket | 52.01 |

### Blower pocket that fits the head (MakerWorld "Bubble Gun Toy" REV1, measured from its mesh; see bubble-housing.md)

| What | mm |
|---|---|
| Front lip bore, 0 → 13.55 behind the ring face | Ø 37.8 (our printed fit: 37.6, clip coupon 1, 2026-10-08) |
| Main bore, 13.55 → 51.6 | Ø 39.4 |
| Feed-nipple groove | ~6 wide, +3.0 radial, 1.3 → 22 behind the ring face |
| Air intake slots | two rows of 6, 2 wide, 5 pitch, 8 → 35 behind the ring face |
| Feed nipple clocking in the gun | 44° off top, gun held upright |

The gun's own front housing (cut by `reference/bubble-gun-toy/cut_front_housing.py`
in bubble-housing) is gitignored: MakerWorld Standard license, no redistribution.

### Pod housing v9 (design values from `export_v9.py`, printed parts not re-measured)

| What | mm |
|---|---|
| Outside | 82.8 × 57.6 × 42.2 |
| Rocker (SW1) | out of the back end (−X), Ø 20.6 hole, bezel Ø ~23 (assumed in pod doc) |
| J2 (SM-3, strip) and J3 (SM-4, motor + trigger) leads | out of the front end (+X), through grommets |
| Velcro strap channels | two, 13.5 × 1.0, across the lid, 29.4 apart |
| XIAO USB-C | no opening; reflash means opening the pod |

### Feed (kit, from the bubble-gun designer's notes and PARTS.md — text, not measured)

- Hose: 3 mm ID × 5 mm OD silicone
- Outside the bottle, cap to blower head: 50–70 mm (kit). 150 mm is **untested**
  (the BUILD step 7 hose test)
- Inside the bottle: 50 mm to the gravity ball
- Bottle: 24T or 30T neck, not in the kit, **not chosen or measured**

### Reference designs (MakerWorld pages read 2026-12-11; text and photos only, no files downloaded)

Both are for the same kit (Electric Bubble Maker Kit 01, ZC006) and both carry the
**MakerWorld Standard Digital File License**: personal use, no redistribution. Any
downloaded files stay out of git, like the bubble gun's.

- **"Compact Bubble Maker (BambuLab Kit)"**, Stulli, model 1258259, profile 1282091
  - The same layout as this part: blower head in a round hole in the front face,
    pointing forwards and level; the body behind it is a wedge-topped box
  - **Printed tank built into the body**, refilled through a round screw lid on top.
    The hose goes through a silicone plug in the tank wall and down a channel into it
  - Kit battery in the space under the tank; slide switch in a holder on top
  - Lid held by one M3×6 into an M3 heat-set insert at the back; button parts M2×4
  - Profile: PLA, 0.2 layers, 2 walls, 15% infill, 158 g, 5.8 h, 3 plates
  - From reviews: threading the hose through the closed channel is the hard step
    (several cut the channel open); one printed the tank in TPU for AMS and found it
    watertight; one reports just under 15 min of bubbles per tank
- **"Unicorn Bubble Maker (ZC006 kit)"**, Modelicious Creations, model 1540324,
  profile 1625628
  - Character shell: blower head in the snout, pointing forwards; tank in the body
  - Designer recommends PETG for the body; TPU gasket, "any gasket with an inner
    diameter of 23mm" works; parts that need servicing are screwed (BT2×12), only
    decorative parts are glued
  - Profiles: no-AMS 8.3 h / 5 plates; AMS 9.7 h / 6 plates

## Constraints

- **Blower intake stays open:** the head's air slots and anything vented in its
  holder must not face the table or be covered by the shell
- **Nothing in front of or around the bubble ring** within its sweep
- **Drips must not reach the electronics:** the pod sits furthest back and above
  the drip path; drips fall off the front lip into a tray
- **Feed hose cap-to-nipple ≤ ~70 mm** (the kit's known-good length) until a longer
  hose is tested. The bottle sits right behind and close to the head
- **Bottle cap at or below the head:** a bottle above the head siphons and dribbles
  after the motor stops
- **Rocker (SW1) reachable from outside** without opening anything
- **Bottle removable for refill without tools**
- **WiFi antenna:** not against the cell or any metal; no metal in the shell over it
- **Pod's USB-C is sealed in:** first flash before boxing, OTA after that

## Spec

- Blower points **forwards**, box behind it   <- darknetdoll 2026-12-11
- Pod: pod housing v9 as-is, inside the back of the box   <- reuses a sealed, tested
  layout; the shell is costume, not sealing
- Box: **one open cavity, no internal dividers**; pod and bottle drop in from the
  top   <- darknetdoll 2026-12-11: "slot it all in". The pod is already sealed, so
  a wall between it and the bottle protects nothing
- Cavity: pod + bottle footprint plus slack all round. Slack: UNKNOWN (proposed 10)
- Pod held by Velcro through its own two lid strap channels to the floor, not by
  walls   <- uses what the pod already has
- Bottle located by a shallow ring on the floor (a cup, not a wall)   <- stops it
  sliding against the hose; size waits on the bottle
- Floor drains: a hole at the low point, so a refill spill runs out instead of
  pooling round the pod
- Drip tray stays: it's under the head, outside the cavity
- Everything else: UNKNOWN (see Open)

## Print Settings

None yet.

## Log

None yet.

## Open

- **Theme direction** (darknetdoll to pick, or mix):
  1. **Hellmouth:** the front is a demon face, the bubble ring in its throat. Most
     character; the sculpt is organic, so a mesh tool rather than Fusion
  2. **Nine circles:** stepped concentric terraces funnel in to the nozzle, Dante's
     pit seen from above. Geometric, Fusion-friendly, prints face-down without supports
  3. **Flame box:** the box walls rise into flame cut-outs in translucent PETG, lit
     from inside by the WS2812 strip; the comet runs up the flames as the bubbles fire
- **Head tilt:** fixed, or a pivot with detents at 0 / 15 / 30 / 45°? Recommended
  15–20° up (more time in the air, drips still fall forward), unconfirmed
- **Head holder:** reprint the gun's front housing in its **original** clocking
  (nipple 44° off top — the clocking the kit is known to run in), rather than the
  −90° hand re-clock? Or a new holder with the nipple at 12:00
- **Power:** keep the cell in the pod (charging = open the pod), or mains? Mains
  changes the board, not just the box. Never feed the motor from the Pi's 5V pin
- **Bottle or printed tank?** The compact reference builds the tank into the body
  with a screw lid on top. That drops the bottle question, but the tank must hold
  water (TPU or PETG, thick walls) and sits next to the pod. Bottle: which one, and
  its Ø, height and cap height
- **Remix or own model?** Remixing the compact is fastest, but the pod v9
  (82.8 × 57.6 × 42.2) is far bigger than the kit battery it was drawn round, and the
  files can't go in this public repo. Own model in Fusion, borrowing its layout,
  keeps everything committable
- **Hose route:** open-topped channel, not a closed tunnel   <- proposed, from the
  compact's reviews; confirm
- **Antenna:** is the XIAO's u.FL antenna fitted? Its size, and is there room for it
  inside the sealed pod (its lead can't leave the pod without a new seal)?
- **Drip tray:** removable, or a sloped floor draining to one spot?
- **Cavity slack:** 10 all round proposed, for hands and the leads' slack; confirm
- **Lid:** lift-off top over the whole cavity, or open-topped behind a taller front?
- **Manual fire button:** where on the shell, and does the lever microswitch sit
  under a printed button cap?
- **Footprint limit** on the table: UNKNOWN
- **Strip:** how many pixels, and where (flame panels, a ring round the nozzle)?
- **Material:** translucent PETG for lit parts; colour for the rest UNKNOWN
