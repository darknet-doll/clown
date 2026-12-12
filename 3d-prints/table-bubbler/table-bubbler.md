# Table Bubbler — v6 (the arm's gun housing on a stand, pod bin behind; not yet printed)

**v6, 2026-12-11:** after the v5 heart print "doesnt work" and time running short, the
blower sits in the bubble arm's two-half gun housing (the one that works on the arm), on a
plain stand with an open bin behind it for the pod. Earlier versions below.

A tabletop bubble machine. **v5: our dripping pixel heart in front, holding the blower with
the Unicorn Bubble Maker's mouth mount** (MakerWorld 1540324: its mouth face and tube, and its
lock ring); our box behind, its back open for the pod. v4 (the whole Unicorn, body 1.35x)
was superseded the same day: the heart is the front darknetdoll wants. Fired over WiFi by a Pi (first pass: a Mac stands
in), with the palm microswitch kept as a manual fire button. Firmware: [firmware/table_bubbler/](../../firmware/table_bubbler/).

Reuses Arm 1's electronics as they are: the pod board in its sealed
[pod housing v9](../pod-housing/pod-housing.md) drops into the back of the box. The
themed shell is a box around proven parts, not a new electronics enclosure.

## Ground Truth

### Unicorn Bubble Maker (measured from its STLs in `reference/unicorn/stl/`, 2026-12-11; gitignored)

Frame: the body as their plate lays it out (upright, floor at Z 0); the unicorn faces −Y.

| What | Value | From |
|---|---|---|
| Body (obj_13 `Cut008.0`) | 118.6 × 94.9 × 93.2, 190 cm³ printed; 435 cm³ filled outline | bounds, volume |
| Body inside: one tank, double-walled, with a keyhole passage column up the middle | Ø ~18 + a small lobe | Z sections |
| Inside at 1.0, 2.4 wall | Y 80, X 83 at Z 40; Y 74, X 80 at Z 50 (centre lines) | filled outline, eroded |
| Head seat: flat on the body's top over the passage | 29.3 × 32.7, normal (0, 0.106, 0.994), centre (496.4, 111.4, 85.3); 3 openings through it | largest facets |
| Head (obj_14 `Cut008.1`) | 69.7 × 85.6 × 75.9 | bounds |
| Head neck face | 28.8 × 31.2, normal (0, 0.279, −0.96) in their frame | facet |
| Head on the seat, snout forward | contact 0.12 cm³; snout points 20° up (0, −0.94, 0.34) | boolean, as placed |
| Mouth: 56 OD face; lock ring (obj_20) screws on with 3 screws | lock ring bore 37.6–37.8 = the kit ring (37.5) | sections |
| Back of the body: tank filler | Ø 24, Ø 30 counterbore (their gasket), screw lid obj_12 Ø 36.9 | sections |
| Other files | horn, 2 eyes, 2 pupils, mane (covers the head's top window), tail, 4 hooves, battery lid + buffer, switch + box, gasket | file names |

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

### v6: the arm's gun housing on a stand  <- darknetdoll 2026-12-11: "can we make that and then
have a bottom base behind it ... make it as simple as possible ... the box that we made for
circuits ... we can just dump into a bottom. all the opening needs to do is be able to sit on a
table"

- Script: `export_v6.py`. Input: the arm's housing halves, `../bubble-housing/reference/
  bubble-gun-toy/front-housing/front-housing-{bottom-01,top-02}.stl` (plain, no Velcro slots).
  Outputs gitignored (`versions/*gun*`: derived from the no-redistribution gun model)
- **Base = the housing's bottom half (cradle), split face up, fused to a stand**: filled from
  the table up to the cradle's underside. One print, no screws between stand and cradle
- **Blower axis (split face) 80 above the table**   <- clears the wand wheel; the bottle cap
  should sit at or below it (Constraints). Change `H` if the bottle needs it higher
- Intake-slot side (world −x) filled only 14 either side of the centre line, so its air slots
  stay open; the other side and the front 13 (the screw ears) are filled full width
- **Lid = the arm's lid, unchanged**, 2 × BT2×8 down through its ears into the cradle's ears
  <- the arm's fixing. Pilots re-drilled Ø 1.8 × 8.6 (the fill had closed their bottoms)
- **Pod bin behind**, open top: inside 61.0 × 86.2 (pod v9 57.6 × 82.8 + 1.7 a side), walls and
  floor 2.4, 46.6 tall. Pod dropped in long way, leads forward. 28-wide notch in the back wall
  from 10 up for the rocker; Ø 6 drain
- **Hose and motor leads leave through the housing's own back opening** (off-centre because the
  gun's motor end fills the other side behind 33.5; the rocker notch below is ours, centred on the pod) (the gun's oblong
  pass-through, ~10 × 21, centred ~9 right of the axis seen from the front, 70 → 91 up),
  then to the bottle on the table beside the bin, on that side   <- darknetdoll 2026-12-11: "the
  hose should just go through at the back and be next to it or on top of box, whatever it
  takes". No change to the print. Nipple to cap ~100–120 by this route: longer than the kit's
  50–70 (untested, BUILD step 7). Render: `versions/table-bubbler-v6-gun-hose.png`
- **Bin lid** (`export_v6_binlid.py` -> `versions/table-bubbler-v6-bin-lid.stl`, committed: own
  geometry): a 2.0 plate on the bin's wall tops (65.8 × 90, from just behind the stand) with two
  side skirts 1.2 × 5 that drop inside the long walls, 0.15 a side nominal   <- darknetdoll
  2026-12-12: "lightly press fit inside the top, it doesnt have to retain super well". Skirts
  stop 8 short of each end (the pod's leads and rocker) and sit in the pod's 1.7 side gap.
  Front notch 22 × 10 (x −2 → 20) for the wires from the housing's back opening. Checked:
  overlap with the base 0, with the pod 0. Print plate down, no supports. Print file is the
  fitted lid turned over about its long axis   <- the first export was built skirts-up and
  would have put the notch on the wrong side once turned over
- Base 65.8 × 151.5 × 80.2, 233 cm³. Checked: lid on base overlap 0; fill in the bore 3 mm³
  (the 0.6 fusing overlap)


### v5: heart front, Unicorn mouth mount  <- darknetdoll 2026-12-11: "is it the heart in the
front instead of the unicorn? its the same front design we want"; then picked "heart face,
Unicorn mount" and "our box, bigger back"

- Script: `export_v5.py` (renders: `render_v5.py`, gitignored). Heart, ribs, drips, grooves,
  tray and box layout are v3's (`export_v3.py`)
- **Blower held by their mouth, not our bore**: their head's mouth face (Ø 56, Ø 45 opening,
  lug notches, 3 screw holes) and the tube behind it (Ø 46 inside, intake slots), kept to
  30 behind the face, fused into a Ø 56.2 hole through the heart   <- the heart's own
  bore/cradle print "doesn't work"; theirs is the designer's fit for this kit
- **Their lock ring (obj_20, 1.0) screws onto the face**, 3 screws, standing 15 proud: its
  Ø 37.6 bore grips the kit ring   <- the same 37.6 as our v1 lip
- **Screws: 3 × BT2×8**, the arm's bubble-holder screws (Bambu AA019, M2, Ø 3.5 head;
  see bubble-housing.md)   <- darknetdoll 2026-12-11: "use the screws we used for the bubble
  holder". Their ring had 7.6 under each head (Ø 2.15 through, Ø 4.2 recess from 7.6), so
  an 8 mm screw reached 0.4 into the mouth's pilot; their notes say BT2×12
- **Lock ring recesses deepened to 2.4** above its flange face (Ø 4.2): a BT2×8 now bites
  5.6 into the mouth's Ø 1.9 × 8.4 pilot   <- the arm's holder: these screws in 8.6 pilots.
  File `versions/table-bubbler-v5-unicorn-lockring-bt2x8.stl` (their ring: gitignored)
- Mouth clocked as it sits on the unicorn: intake slots down, into the box   <- on the
  unicorn they face down under the chin
- 6.2 mm³ of their mouth stood in front of the face plane: trimmed, so the face prints flat
- **Cradle block gone; two side cheeks** (|x| 28.6 → 32, 60 high, to 32 behind the face)
  carry v3's ribs   <- a block round the tube would wall in its intake slots
- Pixel frame round the hole moved out to R 30   <- v3's R 22.5 would sit under the lock
  ring's Ø 58.8 flange. Grooves widened 0.02 a side where the frame touches cell grooves at
  points (they extruded as 4-face edges)
- Face grooves stop 1.0 short of the heart's outline   <- grid lines on the outline left a
  0.6 lip with nothing under it all round (349 mm², v3 had it too); Bambu flagged the v5
  heart "floating cantilever". Now 21 mm². What's left is the grooves' and drips' ceilings
  inside the face: short bridges (1.2 and 5 wide), no supports
- Mouth placed by its face plane fitted to the face's own vertices   <- the rounded facet
  normal tilted it 0.26°
- Bambu project with both plates laid out: `plates_v5.py` -> `versions/table-bubbler-v5-unicorn-plates.3mf`
- Heart: 140 × 151 × 32, 83 cm³
- **Box back opened for the pod**: the full inside width 64.4, floor to 45.2 (pod 42.2 + 3),
  top corners chamfered 12   <- "make the back bigger to slot everything through"; replaces
  v3's 44 × 44 rocker window. Top bridges 40.4
- **Hose slot on the viewer's left only** (world −x)   <- "bottle tube on the left". v3 had
  one in each wall
- Everything else in the box as v3 (walls 5 with the rib grooves, floor 3, low front, pod on
  the floor with its two Velcro strap slots, drain)

### v4: Unicorn remix (superseded by v5 the same day, never printed)  <- darknetdoll 2026-12-11: "make a changed version of the unicorn one",
"make sure we can make it big enough to slot everything we've built and then have the bottle
tube on the left"

- Script: `export_v4_unicorn.py` (renders: `render_v4_unicorn.py`). It reads their STLs and
  writes `versions/table-bubbler-v4-unicorn-*`, all gitignored
- **Head and its parts at 1.0** (head, lock ring, horn, eyes, pupils, mane)   <- the head's
  blower pocket and the lock ring are sized for this kit by the designer; scaling them would
  mean rebuilding a fit we haven't measured. The heart's own bore only held "mostly"
- **Body 1.35x**, scaled about its floor centre (496.5, 120, 0)   <- 1.34 is the smallest
  that takes the pod (with the back opening); 1.0 is 80 long inside, the pod 82.8
- Body outside: 160.2 × 121.8 × 119.6; 102.3 cm³
- Hooves, tail, back lid: 1.35x, to match the body
- **Tank, passage column and double walls cut out**: one cavity, wall 2.4   <- the bottle
  stays outside (v2 spec); the cavity is the electronics bay. Cut-out measured from the body's
  raw outline, not a closed one: closing bridged the seam between the front legs and the cut
  went through it
- **Seat kept at 1.0**: their seat flat, its 3 openings and 10 below it, in a Ø 39 disc; a
  2.4 plate carries it out to the bigger flat round it   <- so the 1.0 head's neck lands on
  the face it was made for
- **Head path carved**: the head's shape, dropped along the seat normal 0.15 → 16, plus 0.3
  each side, cut from the body (0.75 cm³ of lip)   <- the bigger body's lips in front of and
  behind the seat rose into the 1.0 head (0.77 cm³ overlap). After: 0.04 cm³ (contact)
- **Pod: flat, long axis front to back, rocker end at the back**   <- flat front-to-back
  needs the least scale (1.34) of the four ways round; the rocker faces the opening
- Pod on 3 rails 6 wide, floor to Z 14.9   <- lower down the belly is narrower than the pod
- Pod Y 84.0 → 167.8 (0.5 clearance a side); 12 in front of it for its leads
- **Back opening**: 62.6 wide × 47.2 high (pod section + 2 a side), sill Z 12.9, top
  corners chamfered 12 at 45°   <- the top bridges 38.6 instead of 62.6. Cut straight back
  from where the pod first meets the wall (Y 83)
- **Hose hole: Ø 10, on the viewer's left** (−X, facing the unicorn), Y 99.8, Z 60.8, beside
  the seat's passage   <- "bottle tube on the left"; read as the left of someone facing it.
  `HOSE_SIDE = 1` puts it on the other side. Ø 10 takes the 5 OD hose by hand
- Hose route: nipple → head's neck → seat passage → down inside → hose hole → bottle
- Motor and strip leads: down the seat passage to the pod's front end

### v1–v3: the pixel heart

- Blower points **forwards**, box behind it   <- darknetdoll 2026-12-11
- Pod: pod housing v9 as-is, inside the back of the box   <- reuses a sealed, tested
  layout; the shell is costume, not sealing
- Box: **one open cavity, no internal dividers**; the pod drops in from the top
  <- darknetdoll 2026-12-11: "slot it all in"
- **Bottle stays outside the box**   <- darknetdoll 2026-12-11. Was: inside the cavity,
  beside the blower. Keeps solution and refill spills away from the pod; the box
  shrinks to blower + pod
- Cavity (v2): inner 64.4 wide (the cradle + 0.2 a side; pod is 57.6) × 100 deep; walls
  5 (they carry the rib grooves), back 3, floor 3, open top. Outside 74.4 × 105.8 × 150
- Pod on the floor **under the blower**, long axis front to back, 15 clear in front of
  it for the leads to bend   <- the blower axis is 120 up, the pod is 42 tall
- Rocker: a 44 × 44 window in the back wall, floor up   <- not aligned to the rocker's
  exact spot; the pod's end shows through it
- Pod held by Velcro through its own two lid strap channels to the floor, not by
  walls   <- uses what the pod already has
- Floor drains: a hole at the low point, so a drip that gets in runs out instead of
  pooling round the pod
- Drip tray stays: it's under the head, outside the cavity. v2: 150 × 60 × 12, walls 2,
  loose, stops 2 short of the box
- **Look: a dripping pixel heart, pixel-art shading.** r3 option 2   <- darknetdoll
  2026-12-11 ("let's go with recommended"), after the creepy doll (r1) and round
  hearts (r2). Renders: `concepts/show_r4.py`
- Heart: the house 7×6 HEART map, used exactly (hexcode-aesthetic), 20 cells =
  140 × 120   <- 20 is the smallest cell that fits the Ø 45 hole inside the
  heart with material above and below it
- Heart slab: **6 thick** (v3)   <- darknetdoll 2026-12-11 asked why 18; no reason left.
  18 was the r3 facade depth, when the ring sat 18 back inside it. Since v2 the cradle
  (64 × 60, to 51.6) holds the head, so only it needs depth. 6 carries the 1.0 drip
  engraving and stays stiff at 140 wide. Heart 239 → 151 cm³
- Cradle open on top from **18** behind the face (fixed, not the slab thickness)   <- v2's
  value; opening it from 6 would cut the 13.55 lip over its top third
- **The heart holds the blower** (v2): the v1 bore runs through the heart, and a
  cradle block behind it (64 × 60, rows 1–3, to 51.6 behind the face) holds the whole
  head. One print, face-down   <- v2 2026-12-11. Was: heart as a facade on a separate
  blower plate in the box front. With the bottle outside, a thin heart no longer
  shortens the hose, and one part removes the heart-to-plate fixing (was Open)
- **Ring sits at the heart's face**, exactly as in the v1 bore coupon   <- v1: wheel
  turns without rubbing, hose pushes on, with the lip at the face. Was: ring 18 back
  behind a Ø 45 stepped hole, whose clearance was our guess
- Stepped pixel hole kept as an **engraved frame**: a 1.2 × 0.6 groove on the stepped
  5-sub-pixel outline round the bore, centred on row 2   <- keeps the pixel-circle look
  without a recess (a recessed annulus would print as a cantilever round the bore)
- Cradle: open over the top from 8:30 to 12:30 behind the heart, and a 22.7 recess there
  from 8 behind the face   <- the gun's air slots (rows ~9:20, ~11:40) and top recess
  sit here; keeps the blower's intake open, and the hose leaves straight up. Still
  wraps 240°, so the head can't lift out
- Cradle length 51.6 behind the face   <- the gun's pocket depth; head 52.01 stands 0.4
  proud. v1's 26 held the head "mostly"
- **Heart slots into the box:** two side ribs on the cradle (3 out, 24–30 behind the
  face, bottoms chamfered 45° for printing) drop into open-topped grooves in the box's
  side walls, 0.2 clearance, and rest on the groove bottoms and the low front wall
  <- darknetdoll's "slot it all in"; no screws
- Bore axis 120 above the table   <- hanging drips end at 19, clear of the 12 tray. Box
  top at 150, the cradle's top, hidden behind heart rows 0–1
- Drips: 5 wide pixel columns with a 10 bead; on the face from the hole's lower rim,
  and hanging below the silhouette joined to it   <- nothing floats
- Print face-down, no supports   <- face is the plate side, every pixel wall vertical
- **All one red**   <- darknetdoll 2026-12-11 ("everything will just be in red"). Was: a
  colour skin in the first 0.8 (crimson, shade, highlight, lava). Detail is now
  **engraved** into the face instead: pixel grooves 1.2 wide × 0.6 deep on the cell
  edges, drips 1.0 deep   <- 1.2 is just over the house stroke floor (1.15); face-down
  recesses print as short bridges, no supports. Readability checked by the v1 heart coupon
- 0.4 chamfer on the bore's face edge   <- elephant's foot would tighten the bore at the face
- Hose leaves the box through a **generous open-topped slot** in the box wall nearest
  the bottle, deep enough for any bottle height   <- darknetdoll 2026-12-11: it all sits
  on the table, so the hose exit doesn't need sizing to the bottle; drop-in, no threading.
  v2: 24 wide, from 110 up, in **both** side walls so the bottle can go either side
- Bore printed vertical (heart face-down)   <- a bore through a wall printed upright
  would be a horizontal Ø 39 hole needing support; bubble-housing v3 failed on this bore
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
- **Next: a remix of the Unicorn Bubble Maker** (MakerWorld 1540324), with a bigger back
  opening to slot everything through   <- darknetdoll 2026-12-11, after the heart print
  ("doesn't work"). Was: own model, not a remix. The Unicorn is MakerWorld Standard
  licence (personal use, no redistribution), so its files and every STL cut from them
  stay out of git (`reference/unicorn/`, `versions/*unicorn*` in .gitignore); only the
  cutting script and these notes are committed. The heart (v1–v3) stays as the own-model
  fallback
- Everything else: UNKNOWN (see Open)

## Print Settings

v6 (suggested, not yet printed): PLA or PETG, 0.4 nozzle, 0.2 layers, 3 walls, 15% infill.

| File | Orientation | Supports |
|---|---|---|
| `versions/table-bubbler-v6-gun-base.stl` (gitignored) | As exported: stand on the bed, cradle open upwards | Tree (auto), build plate only: 229 mm² steeper than 45°, under the cradle on the slot side |
| `versions/table-bubbler-v6-gun-lid.stl` (gitignored; the arm's lid) | As exported: split face on the bed | Tree, in the bore tunnel (as on the arm) |

Plus 2 × BT2×8. Render: `versions/table-bubbler-v6-gun-render.png`.


v5 (suggested, not yet printed): as v3 for the heart and box (PETG suggested, 0.4 nozzle,
0.2 layers, 3 walls, 15% infill). The heart file holds their geometry, so it is gitignored:
run `export_v5.py` first. Renders: `versions/table-bubbler-v5-unicorn-{assembled,cutaway}.png`.

| File | Orientation | Supports | Size |
|---|---|---|---|
| `versions/table-bubbler-v5-heart-unicorn-mouth.stl` (gitignored) | As exported: face on the bed | None expected: every wall vertical, the mouth's face on the bed | 140 × 151 × 32 |
| `versions/table-bubbler-v5-box.stl` | As exported: upright | None (back opening top bridges 40.4) | 74.4 × 105.8 × 150 |
| `versions/table-bubbler-v3-tray.stl` (unchanged) | As exported | None | 150 × 60 × 12 |
| `versions/table-bubbler-v5-unicorn-lockring-bt2x8.stl` (gitignored; their ring, recesses deepened) | As exported: flange face down | as theirs | 58.8 × 15 |

Plus 3 × BT2×8 self-tapping screws (Bambu AA019), the bubble holder's.

What to check: the lock ring sits on the heart's face with its holes on the mouth's and
screws down; the kit head goes in from behind and the lock ring grips its ring; **run the
motor**: bubbles at the usual rate; the heart's ribs drop into the box; the pod slides in
through the back; the hose leaves by the left slot.

v4 (superseded by v5, never printed): suggested, not yet printed): PETG (their designer's choice for the body; solution
reaches it), 0.4 nozzle, 0.2 layers. Run `export_v4_unicorn.py` first: the files are not in git.
Renders: `versions/table-bubbler-v4-unicorn-{assembled,cutaway}.png`.

| File | Scale | Orientation | Supports | Size |
|---|---|---|---|---|
| `versions/table-bubbler-v4-unicorn-body.stl` | 1.35 | As exported: upright, floor on the bed (their layout) | UNKNOWN what theirs needed; the back opening's top bridges 38.6 | 160 × 122 × 120 |
| `versions/table-bubbler-v4-unicorn-hoof-{back,front}-{1,2}.stl` | 1.35 | As exported | as theirs | |
| `versions/table-bubbler-v4-unicorn-tail.stl`, `-lid.stl` | 1.35 | As exported | as theirs | |
| From the download: head (obj_14), lock ring (obj_20), horn (obj_1), eyes (obj_3, obj_7), pupils (obj_4, obj_6), mane (obj_5) | 1.0 | Their layout | as theirs | |

Not printed: battery lid and buffer, switch and switch box, gasket (the pod has its own
cell and rocker; no tank).

What to check: the head sits on the seat without rocking and the mane closes it; the kit
head goes into the head and the lock ring screws on over its ring; **run the motor**: bubbles
at the usual rate; the pod slides in on the rails through the back and the rocker reaches;
the hose threads through the left hole and pushes onto the nipple.

v3 (suggested, not yet printed): as v2. Only the heart changed (slab 6, drips stop 1
above the point so the STL has no four-face edges; checked by reloading the STL). Box
and tray are v2's, re-exported with the box sitting 12 further forward against the
thinner heart. Files from `export_v3.py`; renders from `render_v3.py`:
`versions/table-bubbler-v3-{assembled,exploded,plates}.png`.

| File | Orientation | Supports | Size |
|---|---|---|---|
| `versions/table-bubbler-v3-heart.stl` | As exported: face on the bed, cradle up | None | 140 × 151 × 51.6 |
| `versions/table-bubbler-v3-box.stl` | As exported: upright, open top up | None (rocker window top bridges 44) | 74.4 × 105.8 × 150 |
| `versions/table-bubbler-v3-tray.stl` | As exported | None | 150 × 60 × 12 |

What to check: as v2 below, plus: the heart's lobes don't flex or warp at 6; the
hanging drips (5 × 6 section) survive handling.

v2 (superseded by v3, never printed): all one red, same material choice as below (PETG
suggested), 0.4 nozzle, 0.2 layers, 3 walls, 15% infill. Files from `export_v2.py`;
renders from `render_v2.py`: `versions/table-bubbler-v2-{assembled,exploded,plates}.png`.

| File | Orientation | Supports | Size |
|---|---|---|---|
| `versions/table-bubbler-v2-heart.stl` | As exported: face on the bed, cradle up | None | 140 × 151 × 51.6 |
| `versions/table-bubbler-v2-box.stl` | As exported: upright, open top up | None (rocker window top bridges 44) | 74.4 × 105.8 × 150 |
| `versions/table-bubbler-v2-tray.stl` | As exported | None | 150 × 60 × 12 |

What to check: the heart's ribs drop into the box's grooves and it sits level; the
head goes into the cradle from the back and the hose pushes on through the open top;
**run the motor**: bubbles at the usual rate with the cradle round the head; the pod
fits under the blower with its leads bent; the rocker reaches through the back.

v1 (printed in purple 2026-12-11, see Log): red, the same material the final parts will use (PETG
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

- 2026-12-12 | v6 gun base + lid | printed from `plates_v6.py`'s plate | darknetdoll: **"it
  works"** | pass

- 2026-12-11 | v5 heart (**the file before 2202e99**: 88466 triangles, 82522 mm³, grooves
  still running to the outline), lock ring, v3 tray, on one plate laid out by darknetdoll
  (the box on another plate, not printed) | printed; Bambu showed the "floating cantilever"
  warning, sliced OK | fit and function as 2202e99 (the later file changes only the face
  edge and a 0.26° mouth tilt); expect rough strands where grid lines meet the outline.
  Tests sent (kit head in from behind, ring grips the kit ring, 3 × BT2×8 into the mouth,
  tray water test) | darknetdoll: **"it doesnt work"**; what failed not said. Asked about
  using the bubble arm's screwed two-half gun housing instead | fail, cause unknown

- 2026-12-11 | heart with cradle (v2 or v3: which file not recorded) | printed in
  **purple**; settings not recorded | head seated in the cradle from the back, hose on
  the nipple, leads out the back (3 photos). The face shows a failed patch on the left
  lobe (loose strands, missing top skin) and a gouge on the lower-right cell.
  darknetdoll: **"doesn't work"**; which part didn't work was not said. At the same
  time the blower was off the network (no route to 10.0.0.172; its battery read 3.44 V,
  low, earlier that evening), so a flat battery may explain a dead motor | fail, cause unknown

- 2026-12-11 | v1 coupons (bore + heart) | printed in **purple**, not red; material and
  settings not recorded | **bore: the kit head goes in from the back by hand and sits**
  (darknetdoll: "fit I think", 3 photos). The 37.6 lip / 39.4 main bore takes the head
  that bubble-housing v3's single bore refused. Heart: pixel grooves and stepped edge
  show clearly in purple close up. Card checks (darknetdoll): **ring not quite flush**
  with the face (which way and how much: not yet known); **shake test: head mostly
  stays**; **hose pushes on with the head seated: yes**; **wand wheel turns without
  rubbing: yes**. Not yet: caliper numbers, detail at 1 m in red | partial pass

## Open

- **v6 axis height 80**: is the bottle cap at or below it? If not, raise `H` or lower the bottle

- **v5 lock ring proud 15 in front of the heart**: fine as a nozzle look, or recess it?
- **v5 "left"**: read as the viewer's left, as in v4. Confirm
- **Heart print "doesn't work"** (above): still not known what failed; v5 replaces the
  bore and cradle on the guess that the fit was it
- **v4 "left"**: read as the viewer's left, facing the unicorn (its own right). Confirm
- **v4 hoof sockets**: the cut-out opened their floors into the cavity; hooves need glue
- **v4 pod retention**: rails only. Velcro round the middle rail through the pod's strap
  channels? Untested
- **v4 back port** (their tank filler, Ø 32 at 1.35): closed with the scaled lid, or left
  open as a vent or a window for the strip?
- **v4 strip**: where the LEDs go on the unicorn, and how its leads leave the pod
- **v4 hose length**: nipple to bottle ~150 by this route; the kit pump fed their tank in the
  body, so a body-length run is theirs too, but 150 is still untested (BUILD step 7)

- **Unicorn remix: the files.** Not downloaded (needs a MakerWorld sign-in); darknetdoll
  to save the model's STL/3MF into `reference/unicorn/`. Nothing about its back opening,
  body cavity or head pocket is known until then
- **Unicorn remix: "bigger back".** What must pass through it: the kit head (Ø 37.5 ring,
  52.01 long, plus the gearbox and pump), pod housing v9 (82.8 × 57.6 × 42.2), or both?
  And does the Unicorn's own tank stay, or does the bottle stay outside as in v2?
- **Heart print "doesn't work":** which part — no bubbles, the motor didn't run, the
  head didn't fit or hold, or the look (the failed face patch)?

- **v1 bore coupon follow-ups:** is the ring proud of the face or sunk behind it, and by
  how much? When the head comes loose in the shake test, does it drop out the front or
  slide out the back? These decide whether v2 moves the 13.55 step, tightens the 37.6
  lip, or leaves the bore alone and holds the head from behind in the box
- **Head tilt:** darknetdoll chose **15° up** (2026-12-11), answering a question asked
  before v2 was seen. v2 is level (bore axis 120). Proposed: print v2 level first,
  then a 15° wedge under the box or a tilted v3 bore. Not decided
- **v2 heart STL, 2 non-manifold edges:** fixed in v3 (face drips stop 1 above the
  heart's point; the export now reloads each STL and asserts it is manifold)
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
- **Bottle height vs the head (v2):** the cap must sit at or below the blower head;
  v2 puts the axis 120 above the table. A taller bottle means a taller box (raise `H`
  in `export_v2.py`) or the bottle on a lower surface
- **Heart slab thinner than 18?** (darknetdoll 2026-12-11: "any reason we can't reduce the
  depth of the heart"). 18 was set in r3, when the heart was a facade on the box front; in v2
  the cradle behind it holds the head, so the slab only carries the face and its 1.0
  engraving. Proposed T 8 (the box follows: its front is at `Y0 = T`, and the ribs at 24–30
  behind the face stay inside the box). The cradle's 51.6 stays: the gun's pocket depth,
  and v1's 26 only held the head "mostly". Not decided
- **Head backing out of the cradle:** nothing stops it but friction (the lip stops it
  going forward). If it creeps back when running, add a screwed back stop
- **Intake under the cradle:** the open top sector follows the gun's air slots, but the
  motor hasn't run in a printed holder yet
