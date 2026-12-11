# One-page test card for the printed v1 coupons: what to do with each, in order, what
# counts as a pass, and the numbers to write down. Pictures are cropped from
# versions/table-bubbler-v1-coupons-preview.png (export_v1.py).
#
#   uv run --with matplotlib --with pillow python render_v1_test_card.py
#   ->  versions/table-bubbler-v1-test-card.png

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image
import textwrap

RED, INK, GREY, PASS = "#c0182a", "#1b1b1b", "#6b6b6b", "#1d6b43"

prev = Image.open("versions/table-bubbler-v1-coupons-preview.png")
w, h = prev.size
bore_img = prev.crop((0, 24, w // 2 - 4, h))
heart_img = prev.crop((w // 2 + 4, 24, w, h))

BORE = [
    ("Find the arrow", "Back face (top as printed) has a small arrow = 12:00. The head's feed nipple goes there."),
    ("Check the face edge", "Flip it: on the bed side, run a fingernail round the hole. A lip or flare = elephant's foot."),
    ("Caliper both bores", "Front lip from the face side (spec 37.6). Main hole from the back (spec 39.4). Write both down."),
    ("Slide the head in from the back", "Nipple up, into the notch under the arrow. Push by hand only: no tool, no force."),
    ("Check the seat", "Ring should end flush with the face. Flush / sticks out / sits back: measure how much."),
    ("Shake test", "Face down, shake gently. Head stays in = pass. Then pull it out by hand: possible without a tool?"),
    ("Hose on", "Head seated: does the hose still push onto the nipple and run out the back of the notch?"),
    ("Turn the wand wheel by hand", "Does it rub on the coupon face anywhere in a full turn?"),
]

HEART = [
    ("Face up", "The side that was on the bed is the front of the heart."),
    ("Stepped hole edge", "Corners square and crisp? Note any blobs, strings or rounded steps."),
    ("Elephant's foot", "Fingernail along the hole's face edge. The 0.4 chamfer should leave no flare."),
    ("Lay it flat", "Face down on the table: does it rock? Any warp at the corners?"),
    ("Read it from 1 m", "Room light, arm's length and then 1 m: pixel grid lines visible? Drip visible? Yes / faint / no."),
    ("Caliper a groove", "Width of one grid line (spec 1.2). Bridges over it on the face: clean or sagging?"),
]

ASK = [
    ("Front lip Ø", "spec 37.6"),
    ("Main hole Ø", "spec 39.4"),
    ("Head in / seats / holds?", "pass / tight / loose"),
    ("Ring vs face", "flush / ± mm"),
    ("Hose fits on seated?", "yes / no"),
    ("Grid line width", "spec 1.2"),
    ("Detail reads at 1 m?", "yes / faint / no"),
    ("Wand wheel, widest Ø", "must be < 45"),
    ("Body Ø just behind ring", "must be < 39.4"),
    ("Bottle: W × D × H with cap", "blocks the box CAD"),
]

fig = plt.figure(figsize=(12, 17), dpi=120)
fig.patch.set_facecolor("white")
fig.text(0.04, 0.975, "Table Bubbler v1: test the printed coupons", fontsize=24, weight="bold", color=INK, va="top")
fig.text(0.04, 0.952, "Do the steps in order. Write down the numbers in the box at the bottom and send them back.",
         fontsize=12.5, color=GREY, va="top")


def column(x0, title, sub, img, steps, mark=None, top=0.925):
    fig.text(x0, top, title, fontsize=17, weight="bold", color=RED, va="top")
    fig.text(x0, top - 0.02, sub, fontsize=11, color=GREY, va="top")
    ax = fig.add_axes([x0, top - 0.245, 0.43, 0.215])
    ax.imshow(img)
    ax.axis("off")
    if mark:
        ax.annotate(mark[2], xy=mark[:2], xytext=(mark[0] + 40, mark[1] - 50), fontsize=11, weight="bold",
                    color=INK, arrowprops=dict(arrowstyle="->", color=INK, lw=1.5))
    y = top - 0.265
    for i, (head, body) in enumerate(steps, 1):
        fig.text(x0, y, "☐", fontsize=17, color=INK, va="top")
        fig.text(x0 + 0.028, y - 0.001, f"{i}. {head}", fontsize=12.5, weight="bold", color=INK, va="top")
        fig.text(x0 + 0.028, y - 0.019, textwrap.fill(body, 58), fontsize=10.5, color=INK, va="top",
                 linespacing=1.3)
        y -= 0.052
    return y


column(0.04, "1  Bore coupon", "64 × 64 × 26. Holds the blower head", bore_img, BORE, mark=(487, 73, "arrow = 12:00"))
column(0.53, "2  Heart coupon", "50 × 50 × 4. A corner of the heart round the hole", heart_img, HEART)

# results box
top = 0.235
box = fig.add_axes([0.04, 0.035, 0.92, top - 0.035])
box.set_xlim(0, 1); box.set_ylim(0, 1); box.axis("off")
box.add_patch(plt.Rectangle((0, 0), 1, 1, fill=False, lw=2, ec=RED))
box.text(0.02, 0.95, "Write these down (calipers out: also measure the last three)", fontsize=14,
         weight="bold", color=RED, va="top")
rows = (len(ASK) + 1) // 2
for i, (what, hint) in enumerate(ASK):
    col, row = divmod(i, rows)
    x = 0.02 + col * 0.5
    y = 0.78 - row * 0.16
    box.text(x, y, what, fontsize=12, weight="bold", color=INK, va="center")
    box.text(x, y - 0.065, hint, fontsize=9.5, color=GREY, va="center")
    box.plot([x + 0.27, x + 0.46], [y - 0.04, y - 0.04], color=INK, lw=1)

fig.text(0.04, 0.022, "Pass = head goes in by hand, ring seats and holds; heart face flat and crisp, detail readable.\n"
         "Anything else: send the numbers and v2 gets sized from them.", fontsize=10.5, color=PASS, va="top")

fig.savefig("versions/table-bubbler-v1-test-card.png", facecolor="white")
print("wrote versions/table-bubbler-v1-test-card.png")
