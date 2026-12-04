# Full circuit of the IR cover (compact build inside the bump): contact board -> 4 wires through the cable channel ->
# RP2040-Zero, IR LED driver (S8050 from 5 V) and IR receiver. Same circuit as the tested DevKit breadboard build
# (CHIP mode, firmware 0.6), without the breakout board.
# Usage (repo root): python3 scripts/full_wiring.py renders/ir-full-wiring.png
import sys
from PIL import Image, ImageDraw, ImageFont

out = sys.argv[1]
F = "/usr/share/fonts/TTF/DejaVuSans.ttf"; FB = "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf"
f22, f26, b26, b30, b34, b44 = (ImageFont.truetype(F, 22), ImageFont.truetype(F, 26), ImageFont.truetype(FB, 26),
                                ImageFont.truetype(FB, 30), ImageFont.truetype(FB, 34), ImageFont.truetype(FB, 44))
INK, GREY, RED, BLUE, IR, GREEN, ORANGE = (25, 25, 30), (110, 110, 120), (210, 40, 40), (30, 90, 200), (150, 40, 160), (20, 140, 70), (220, 120, 20)
W, H = 2300, 1480
cv = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(cv)
LW = 5

def line(*pts, col=INK, w=LW): d.line(pts, fill=col, width=w, joint="curve")
def dot(x, y, col=INK): d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=col)
def res_h(x0, x1, y, label, col=INK):          # horizontal resistor between x0 and x1
    m0, m1 = x0 + (x1 - x0) * 0.2, x1 - (x1 - x0) * 0.2
    line((x0, y), (m0, y), col=col); line((m1, y), (x1, y), col=col)
    d.rectangle([m0, y - 22, m1, y + 22], outline=INK, width=LW, fill="white")
    d.text(((x0 + x1) / 2, y - 32), label, fill=INK, font=b26, anchor="mb")
def res_v(x, y0, y1, label):
    m0, m1 = y0 + (y1 - y0) * 0.15, y1 - (y1 - y0) * 0.15
    line((x, y0), (x, m0)); line((x, m1), (x, y1))
    d.rectangle([x - 22, m0, x + 22, m1], outline=INK, width=LW, fill="white")
    d.text((x + 40, (y0 + y1) / 2), label, fill=INK, font=b30, anchor="lm")
def gnd(x, y, label=None):
    line((x, y), (x, y + 25))
    for i, w in enumerate((28, 18, 8)):
        line((x - w, y + 25 + i * 10), (x + w, y + 25 + i * 10), w=4)
    if label: d.text((x, y + 65), label, fill=GREY, font=f22, anchor="mt")
def pin(x, y, name, side, col=BLUE):          # labelled pin on a box edge
    dot(x, y, col)
    d.text((x + (16 if side == "l" else -16), y), name, fill=col, font=b30, anchor="lm" if side == "l" else "rm")

d.text((40, 20), "IR cover: full circuit (compact build in the bump)", fill=INK, font=b44)
d.text((40, 82), "Same circuit as the tested DevKit build (CHIP mode, firmware 0.6), without the breakout board. "
                 "Zero pin numbers = the labels printed on the Zero.", fill=GREY, font=f26)

# --- contact board ---
CB = (60, 230, 380, 900)
d.rounded_rectangle(CB, radius=14, outline=GREEN, width=LW, fill=(236, 248, 240))
d.text(((CB[0] + CB[2]) / 2, CB[1] + 30), "Contact board", fill=GREEN, font=b30, anchor="mm")
d.text(((CB[0] + CB[2]) / 2, CB[1] + 66), "wire pads (labelled)", fill=GREY, font=f22, anchor="mm")
T = {"VIN": 330, "5V": 400, "GND": 470, "SDA": 540, "SCL": 610, "INT": 690, "ID": 810}
for n, y in T.items(): pin(CB[2], y, n, "r", GREEN)
d.text((CB[2] + 30, T["VIN"]), "leave empty", fill=RED, font=b26, anchor="lm")
# INT: wire bridge to GND; ID: 10 kOhm to GND (both on the contact board)
line((CB[2], T["INT"]), (470, T["INT"])); gnd(470, T["INT"])
d.text((505, T["INT"] + 35), "wire bridge to the GND pad", fill=INK, font=f22, anchor="lm")
res_h(CB[2], 540, T["ID"], ""); line((540, T["ID"]), (620, T["ID"])); gnd(620, T["ID"])
d.text((460, T["ID"] + 34), "10 kΩ 1 %", fill=INK, font=b26, anchor="mt")
d.text((655, T["ID"] + 30), "to the GND pad", fill=INK, font=f22, anchor="lm")
d.text((CB[0], 940), "On the contact board: the 10 kΩ ID resistor (CHIP mode)\nand a wire bridge INT → GND. Nothing on VIN.",
       fill=GREY, font=f22)

# --- cable channel ---
CH = (620, 370, 700, 640)
d.rectangle(CH, outline=GREY, width=3)
for y in range(CH[1], CH[3], 24): d.line((CH[0], y, CH[0], y + 12), fill="white", width=5); d.line((CH[2], y, CH[2], y + 12), fill="white", width=5)
d.text(((CH[0] + CH[2]) / 2, CH[3] + 12), "cable channel", fill=GREY, font=f22, anchor="mt")
d.text(((CH[0] + CH[2]) / 2, CH[3] + 40), "(4 wires)", fill=GREY, font=f22, anchor="mt")

# --- RP2040-Zero ---
Z = (1080, 300, 1380, 980)
d.rounded_rectangle(Z, radius=14, outline=BLUE, width=LW, fill=(234, 241, 255))
d.text(((Z[0] + Z[2]) / 2, 920), "RP2040-Zero", fill=BLUE, font=b30, anchor="mm")
d.text(((Z[0] + Z[2]) / 2, 952), "firmware 0.6", fill=GREY, font=f22, anchor="mm")
ZL = {"5V": 400, "GND": 470, "26": 540, "28": 590, "15": 660, "29": 710}
ZR = {"27": 540, "14": 610, "7": 870}
for n, y in ZL.items(): pin(Z[0], y, n, "l")
for n, y in ZR.items(): pin(Z[2], y, n, "r")

# 5V: contact board -> D1 -> Zero 5V; rail to the LED driver
Y5, YG = 190, 1190
line((CB[2], T["5V"]), (760, T["5V"]), col=RED)
DX = 850                                          # diode D1, anode left, cathode (band) right
d.polygon([(DX - 30, T["5V"] - 28), (DX - 30, T["5V"] + 28), (DX + 22, T["5V"])], outline=INK, fill="white", width=LW)
line((DX + 24, T["5V"] - 30), (DX + 24, T["5V"] + 30), w=7)
line((760, T["5V"]), (DX - 30, T["5V"]), col=RED); line((DX + 24, T["5V"]), (Z[0], T["5V"]), col=RED)
d.text((935, T["5V"] - 70), "D1  SS14 / 1N5817", fill=INK, font=b26, anchor="rb")
d.text((935, T["5V"] - 40), "band → Zero", fill=GREY, font=f22, anchor="rb")
dot(960, T["5V"], RED); line((960, T["5V"]), (960, Y5), (2160, Y5), col=RED, w=8)
d.text((1000, Y5 - 14), "5V (after D1)", fill=RED, font=b30, anchor="lb")
# GND
line((CB[2], T["GND"]), (Z[0], T["GND"])); dot(1000, T["GND"]); line((1000, T["GND"]), (1000, YG), (2160, YG), w=8)
d.text((1040, YG + 14), "GND", fill=INK, font=b30, anchor="lt")
# SDA -> 26 and 28, SCL -> 15 and 29 (CHIP mode: the second I2C block answers 0x50)
line((CB[2], T["SDA"]), (Z[0], T["SDA"]), col=ORANGE); dot(1030, T["SDA"], ORANGE); line((1030, T["SDA"]), (1030, ZL["28"]), (Z[0], ZL["28"]), col=ORANGE)
line((CB[2], T["SCL"]), (1050, T["SCL"]), (1050, ZL["29"]), (Z[0], ZL["29"]), col=ORANGE); dot(1050, ZL["15"], ORANGE); line((1050, ZL["15"]), (Z[0], ZL["15"]), col=ORANGE)
d.text((CB[0], 1010), "SDA → 26 and 28, SCL → 15 and 29 (CHIP mode).\nNo pull-ups on SDA/SCL: the phone has them.", fill=GREY, font=f22)

# --- IR receiver ---
R = (1500, 470, 1660, 690)
d.rounded_rectangle(R, radius=10, outline=IR, width=LW, fill=(248, 238, 250))
d.text(((R[0] + R[2]) / 2, R[1] - 16), "IR receiver", fill=IR, font=b30, anchor="mb")
line((Z[2], ZR["27"]), (R[0], ZR["27"])); d.text((R[0] + 12, ZR["27"]), "VCC", fill=INK, font=b26, anchor="lm")
line((Z[2], ZR["14"]), (R[0], ZR["14"])); d.text((R[0] + 12, ZR["14"]), "OUT", fill=INK, font=b26, anchor="lm")
gnd((R[0] + R[2]) / 2, R[3])
d.text(((R[0] + R[2]) / 2, R[3] - 14), "GND", fill=INK, font=b26, anchor="mb")
d.text((R[0] - 40, R[3] + 90), "VCC from pin 27 (3.3 V), never 5V", fill=RED, font=f22, anchor="lt")

# --- LED driver ---
X = 1880
TX, TY = X - 25, 870                                # transistor: base left, C up, E down
dot(X, Y5, RED); res_v(X, Y5, 360, "22 Ω")
d.polygon([(X - 42, 380), (X + 42, 380), (X, 450)], outline=INK, fill="white", width=LW)
line((X, 360), (X, 380)); line((X - 42, 452), (X + 42, 452)); line((X, 452), (X, TY - 55))
d.text((X - 60, 392), "+", fill=INK, font=b30, anchor="rm"); d.text((X - 60, 462), "−", fill=INK, font=b30, anchor="rm")
for dy in (0, 34):
    line((X + 50, 410 + dy), (X + 95, 380 + dy), col=IR, w=4)
    d.polygon([(X + 95, 380 + dy), (X + 80, 383 + dy), (X + 89, 394 + dy)], fill=IR)
d.text((X + 110, 400), "IR LED", fill=INK, font=b30, anchor="lm")
d.ellipse([TX - 65, TY - 65, TX + 65, TY + 65], outline=INK, width=3)
line((TX - 25, TY - 38), (TX - 25, TY + 38), w=7)
line((TX - 25, TY - 14), (X, TY - 55))
line((TX - 25, TY + 14), (X, TY + 55)); line((X, TY + 55), (X, YG)); dot(X, YG)
d.polygon([(X, TY + 55), (X - 24, TY + 45), (X - 10, TY + 31)], fill=INK)
d.text((X + 20, TY - 60), "C", fill=BLUE, font=b30, anchor="lm"); d.text((X + 20, TY + 62), "E", fill=BLUE, font=b30, anchor="lm")
d.text((TX - 40, TY - 52), "B", fill=BLUE, font=b30, anchor="rm")
d.text((X + 70, TY), "S8050", fill=INK, font=b30, anchor="lm")
res_h(Z[2], 1680, ZR["7"], "470 Ω"); line((1680, ZR["7"]), (TX - 25, ZR["7"]))
# 100 uF across 5V/GND, next to the LED
CX = 2120
dot(CX, Y5, RED); line((CX, Y5), (CX, 560)); line((CX - 40, 560), (CX + 40, 560))
d.rectangle([CX - 40, 580, CX + 40, 594], fill=INK); line((CX, 594), (CX, YG)); dot(CX, YG)
d.text((CX + 50, 545), "+", fill=INK, font=b30, anchor="lm")
d.text((CX - 50, 640), "100 µF", fill=INK, font=b30, anchor="rm")
d.text((CX - 50, 676), "close to the LED", fill=GREY, font=f22, anchor="rm")

# --- notes ---
NY = 1250
d.text((40, NY), "Parts", fill=INK, font=b30)
d.text((40, NY + 44), "D1 SS14 or 1N5817 Schottky · 22 Ω · 470 Ω · 10 kΩ 1 % · S8050 NPN · 100 µF · 5 mm IR LED · 38 kHz IR receiver",
       fill=INK, font=f26)
d.text((40, NY + 90), "S8050 legs (flat printed side facing you, legs down): E B C.   IR LED: long leg / + pad = anode.   "
                      "Receiver: before desoldering it from its module,", fill=GREY, font=f22)
d.text((40, NY + 122), "note which leg runs to the module's VCC, GND and OUT pins.   "
                       "D1 keeps USB power out of the phone when you flash over the Zero's USB pads.", fill=GREY, font=f22)
cv.save(out)
