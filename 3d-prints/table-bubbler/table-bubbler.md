# Table Bubbler — v1 (test coupons)

A tabletop bubble machine, theme **inferno**, shaped as a dripping pixel heart. The
kit's blower head fires through the hole in the heart, pointing forwards; everything else
slots into one open box behind it. Fired over WiFi by a Pi (first pass: a Mac stands
in), with the palm microswitch kept as a manual fire button. Firmware: [firmware/table_bubbler/](../../firmware/table_bubbler/).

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
  hose is tested. The bottle sits as close to the head as it can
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
- Box: **one open cavity, no internal dividers**; the pod drops in from the top
  <- darknetdoll 2026-12-11: "slot it all in"
- **Bottle stays outside the box**   <- darknetdoll 2026-12-11. Was: inside the cavity,
  beside the blower. Keeps solution and refill spills away from the pod; the box
  shrinks to blower + pod
- Cavity: blower body + pod footprint plus slack all round. Slack: UNKNOWN (proposed 10)
- Pod held by Velcro through its own two lid strap channels to the floor, not by
  walls   <- uses what the pod already has
- Floor drains: a hole at the low point, so a drip that gets in runs out instead of
  pooling round the pod
- Drip tray stays: it's under the head, outside the cavity
- **Look: a dripping pixel heart, pixel-art shading.** r3 option 2   <- darknetdoll
  2026-12-11 ("let's go with recommended"), after the creepy doll (r1) and round
  hearts (r2). Renders: `concepts/show_r4.py`
- Heart: the house 7×6 HEART map, used exactly (hexcode-aesthetic), 20 cells =
  140 × 120, 18 thick   <- 20 is the smallest cell that fits the Ø 45 hole inside the
  heart with material above and below it
- Heart is a cosmetic facade on the box front; the **box front wall holds the
  blower**   <- keeps the heart thin (short hose) and swappable without touching the blower
- Hole: stepped 5 sub-pixels that together contain the full Ø 45 clearance, centred
  on row 2   <- a pixel circle, still clear of the ring's sweep
- Drips: 5 wide pixel columns with a 10 bead; on the face from the hole's lower rim,
  and hanging below the silhouette joined to it   <- nothing floats
- Print face-down, no supports   <- face is the plate side, every pixel wall vertical
- **All one red**   <- darknetdoll 2026-12-11 ("everything will just be in red"). Was: a
  colour skin in the first 0.8 (crimson, shade, highlight, lava). Detail is now
  **engraved** into the face instead: pixel grooves 1.2 wide × 0.6 deep on the cell
  edges, drips 1.0 deep   <- 1.2 is just over the house stroke floor (1.15); face-down
  recesses print as short bridges, no supports. Readability checked by the v1 heart coupon
- 0.4 chamfer on the hole's face edge   <- elephant's foot would tighten the hole at the face
- Hose leaves the box through a **generous open-topped slot** in the box wall nearest
  the bottle, deep enough for any bottle height   <- darknetdoll 2026-12-11: it all sits
  on the table, so the hose exit doesn't need sizing to the bottle; drop-in, no threading
- **Blower plate:** the blower sits in a separate flat plate, printed face-down so its
  bore is vertical, that slots into the box front   <- a bore through a box wall printed
  upright would be a horizontal Ø 39 hole needing support; bubble-housing v3 failed on
  this bore. Tested by the v1 bore coupon
- Blower bore (v1 coupon): lip Ø 37.6 × 13.55 from the face, main Ø 39.4 behind   <- 37.6:
  clip coupon 1 held the ring best (2026-10-08); 39.4 and 13.55: the gun's pocket, which
  fits this head. Nipple groove 6.5 wide to r 22.2, from 1.3 behind the face, open to the
  back   <- gun groove 6 / r 21.9 plus 0.5 / 0.3 margin; open so the head slides in from
  behind. Side relief slots 3.8 wide to r 22.7 at ~1:30 and ~7:30 from 14.25   <- the gun
  has them; purpose unknown, so they're cleared. 0.4 chamfer on the face edge
- **Print-easy geometry over sculpting:** square-ish mouth opening, lava cracks and
  openings as flat cuts, flat faces where a sculpt would curve   <- darknetdoll
  2026-12-11
- **Solution: the bottle darknetdoll already has**, not a printed tank   <- darknetdoll
  2026-12-11
- Own model, not a remix of either reference   <- both references are no-redistribution;
  own geometry can live in this repo
- Everything else: UNKNOWN (see Open)

## Print Settings

v1 (suggested, not yet printed): red, the same material the final parts will use (PETG
suggested for anything the solution reaches, as the pod), 0.4 nozzle, 0.2 layers,
3 walls, 15% infill. Files from `export_v1.py`; preview
`versions/table-bubbler-v1-coupons-preview.png`.

| File | Orientation | Supports |
|---|---|---|
| `versions/table-bubbler-v1-bore-coupon.stl` | As exported: face on the bed, arrow (12:00, the nipple) on top | None. 64 × 64 × 26 |
| `versions/table-bubbler-v1-heart-coupon.stl` | As exported: face on the bed | None. 50 × 50 × 4, a corner of the heart round the hole |

What to check: step-by-step card `versions/table-bubbler-v1-test-card.png`
(from `render_v1_test_card.py`), with a box for the numbers to send back.

- **Bore coupon:** the kit head goes in from the back (arrow side), nipple up into the
  groove, and the ring seats in the lip and holds without a tool. Nothing binds at the
  side slots. The hose still pushes onto the nipple with the head seated
- **Heart coupon:** the stepped hole edge is crisp; the 0.6 grooves and 1.0 drip read
  in red from a metre away; the face side is flat (no elephant's foot at the hole)

## Log

- 2026-12-11 | v1 coupons (bore + heart) | printed in **purple**, not red; material and
  settings not recorded | **bore: the kit head goes in from the back by hand and sits**
  (darknetdoll: "fit I think", 3 photos). The 37.6 lip / 39.4 main bore takes the head
  that bubble-housing v3's single bore refused. Heart: pixel grooves and stepped edge
  show clearly in purple close up. Card checks (darknetdoll): **ring not quite flush**
  with the face (which way and how much: not yet known); **shake test: head mostly
  stays**; **hose pushes on with the head seated: yes**; **wand wheel turns without
  rubbing: yes**. Not yet: caliper numbers, detail at 1 m in red | partial pass

## Open

- **v1 bore coupon follow-ups:** is the ring proud of the face or sunk behind it, and by
  how much? When the head comes loose in the shake test, does it drop out the front or
  slide out the back? These decide whether v2 moves the 13.55 step, tightens the 37.6
  lip, or leaves the bore alone and holds the head from behind in the box
- **Head tilt:** fixed, or a pivot with detents at 0 / 15 / 30 / 45°? Recommended
  15–20° up (more time in the air, drips still fall forward), unconfirmed
- **Head holder:** reprint the gun's front housing in its **original** clocking
  (nipple 44° off top — the clocking the kit is known to run in), rather than the
  −90° hand re-clock? Or a new holder with the nipple at 12:00
- **Power:** keep the cell in the pod (charging = open the pod), or mains? Mains
  changes the board, not just the box. Never feed the motor from the Pi's 5V pin
- **Bottle (needed before any CAD):** Ø or W × D, height with the kit cap on, and
  where the hose leaves the cap. Outside the box it only sets the hose run and the
  cap-below-head check, not the cavity or the hose slot
- **Where outside the bottle stands:** proposed beside the box, tucked behind one of the
  heart's lobes so it's hidden from the front. Its cap must stay at or below the head
- **Hose run with the bottle outside:** the r3 ~72 assumed the bottle inside beside the
  blower. Outside, past the box wall, it grows by about the wall plus the gap: estimate
  ~90–110 mm, depending on the bottle and how narrow the box is. Over the kit's 50–70, so
  the **150 mm hose test (BUILD step 7) is now needed** before the box is drawn
- **Bottle locator outside:** a printed cup or a tab off the box base, so the bottle
  can't drift and pull the hose? UNKNOWN
- **Concept r1 renders** (`concepts/doll_r1.py`, blockouts, not CAD): 1 bob + compact
  box, 2 bob + toy chest, 3 bonnet + toy chest, 4 bonnet + dress, 5 layout cutaway;
  `concepts/doll-r1-sheet.png` shows 1–4
- **Concept r2: bubbles from a dripping heart** (darknetdoll 2026-12-11, "a heart that
  is dripping where the hole is instead"; `concepts/heart_r2.py`): 1 molten obsidian
  heart + compact box, 2 sacred heart with flames and thorns + toy chest, 3 anatomical
  heart with vessels (hose can enter through the aorta) + compact box, 4 the r1 doll
  holding the heart, mouth stitched; 5 layout cutaway. Hole sits 8 below the heart's
  centre so it clears the top cleft. Sculpted drips under the hole could double as
  channels that lead real dribble into the tray. darknetdoll to pick, r1 or r2.
- **Concept r3: pixel heart** (darknetdoll 2026-12-11, "make it a pixelated heart,
  what would be the easiest to print well?"; `concepts/pixel_r3.py`). The house 7×6
  HEART map (hexcode-aesthetic, used exactly) at 20 cells = 140 × 120, an 18 thick
  facade on the box front; hole centred on row 2 (Z 120 in the render), drips in
  5 sub-pixels. 1 flat + glow-through translucent drips, 2 pixel-art colour skin +
  stepped hole (recommended), 3 terraced tiers 5 smaller each; 4 plan view: blower body
  inside the box, bottle BESIDE it, hose ~72 (kit 50–70). Print advice on the review
  page: face-down, no supports; 0.4 chamfer on the hole's face edge against
  elephant's foot. Not settled until darknetdoll picks.
  Review page: claude.ai/artifact/K313oW8ZfdsaFafZaBinXN (source `concepts/review.html`)
- **Hose run with a head in front (r1 cutaway):** about 130 mm from a cap just behind
  the head to the nipple, against the kit's 50–70. With the heart (r2 cutaway, 72
  deep): about 100 mm. Pixel heart facade with the bottle beside the blower (r3): ~72. So the 150 mm hose test (BUILD
  step 7) now decides this layout too. If it fails: the bottle neck rises into the
  hollow back of the head, or the head shrinks
- **Head height vs hose:** the mouth sits low and close to the bottle so the
  cap-to-nipple run stays within the kit's 50–70 mm, unless the hose test proves 150
- **Doll details:** round O mouth (fits the round ring, simpler than square) or
  square-ish; cracks through the porcelain backed by lit translucent orange; hollow
  glowing eye sockets; harlequin diamond over one eye and a black bow, from the
  costume (DESIGN.md); hair as a bob shell or a bonnet
- **Head split:** face shell and back shell, each a dome printed dome-up without
  supports? Head size waits on the mouth: the ring is Ø 37.5, so a doll-proportioned
  mouth makes a big head; an exaggerated gape keeps it smaller
- **What the box is:** plain body, the doll's dress, or a toy chest / music box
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
- **Material:** red, which type (PLA or PETG) and which red? Translucent red would let
  the LEDs inside glow through the heart while staying all red
- **How the heart attaches to the blower plate / box front:** UNKNOWN (clips, magnets,
  or screws from behind)
