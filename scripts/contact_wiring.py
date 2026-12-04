# Where the 10 kOhm ID resistor, the INT-GND bridge and the 4 wires (5V, GND, SDA, SCL) go on the contact board's
# wire pads, and how the wires enter the cover's 6.5 mm cable channel without crossing.
# View: the contact board's BACK side (wire pads), as seen from outside the cover (seen from behind the phone).
# Pad positions from ../../toh-devkit/pcb/contact/make_board.py; pocket and channel from make_wide_bump.py.
# Run from this folder: python3 contact_wiring.py -> ../renders/contact-wiring.png
import math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyBboxPatch
from matplotlib.transforms import Affine2D

WIRE = {"5V": (32.9, 11.75), "SCL": (30.6, 11.75), "ID": (28.3, 11.75), "VIN": (26.0, 11.75),
        "SDA": (27.15, 10.25), "INT": (29.45, 10.25), "GND": (31.75, 10.25)}
POWER = {"5V", "VIN", "GND"}
POCKET_U, POCKET_V, CHANNEL_U = (25.0, 34.0), (9.5, 14.5), (25.25, 31.75)
X = lambda u: -u          # seen from behind: u (from the phone's right edge) grows to the left
fig, ax = plt.subplots(figsize=(11, 9), dpi=150)
ax.set_aspect("equal"); ax.axis("off"); ax.set_xlim(-37.0, -21.5); ax.set_ylim(5.8, 25.0)

ax.add_patch(FancyBboxPatch((X(POCKET_U[1]), POCKET_V[0]), POCKET_U[1] - POCKET_U[0], POCKET_V[1] - POCKET_V[0],
                            boxstyle="round,pad=0,rounding_size=0.8", fc="#fde8ec", ec="#d0234a", lw=1.5, ls="--"))
ax.add_patch(Rectangle((X(CHANNEL_U[1]), 14.5), CHANNEL_U[1] - CHANNEL_U[0], 7.5, fc="#fde8ec", ec="#d0234a", lw=1.5, ls="--"))
ax.text(X(CHANNEL_U[1]) - 0.3, 19.5, "cable channel\n(6.5 wide, 1.0 deep)\nup to the bump", ha="right", va="center", fontsize=10, color="#d0234a")
ax.text(X(POCKET_U[1]) - 0.2, 11.0, "wire pocket\n(1.1 deep)", fontsize=9, color="#d0234a", ha="right", va="center")
ax.plot([X(36.4), X(21.6)], [14.3, 14.3], color="#2e7d32", lw=2)
ax.text(X(21.7), 14.45, "contact board edge", fontsize=9, color="#2e7d32", ha="right", va="bottom")

USED = {"ID", "INT", "GND", "5V", "SDA", "SCL"}
for n, (u, v) in WIRE.items():
    s = 1.2 if n in POWER else 1.0
    used = n in USED
    ax.add_patch(Rectangle((X(u) - s / 2, v - s / 2), s, s, fc="#e8b923" if used else "#ddd", ec="#8a6d00" if used else "#999", zorder=2))
    ax.text(X(u), v + (0.95 if v > 11 else -0.95), n, ha="center", va="center", fontsize=11, fontweight="bold",
            color="#222" if used else "#999", zorder=7,
            bbox=dict(fc="white", ec="none", alpha=0.75, pad=0.5))
ax.text(X(26.0) + 0.9, 11.75, "leave\nempty", ha="left", va="center", fontsize=9, color="#c62828")

# 10 kOhm 0805 diagonally from ID to INT (INT is bridged to GND, so this is ID -> GND)
(u1, v1), (u2, v2) = WIRE["ID"], WIRE["INT"]
cx, cy = (X(u1) + X(u2)) / 2, (v1 + v2) / 2
ang = math.degrees(math.atan2(v2 - v1, X(u2) - X(u1)))
r = Rectangle((cx - 1.0, cy - 0.625), 2.0, 1.25, fc="#222", ec="#000", zorder=5)
r.set_transform(Affine2D().rotate_deg_around(cx, cy, ang) + ax.transData); ax.add_patch(r)
ax.text(cx, cy, "10k", color="white", fontsize=8, ha="center", va="center", rotation=ang, zorder=6)
ax.annotate("0805 resistor 10 kΩ 1 %\nID → INT (diagonal)", xy=(cx + 0.5, cy - 0.5), xytext=(X(26.0), 6.4),
            fontsize=11, arrowprops=dict(arrowstyle="->"), ha="center")
# INT-GND bridge
(u3, v3) = WIRE["GND"]
ax.plot([X(u2) - 0.3, X(u3) + 0.4], [v2, v3], color="#9e9e9e", lw=7, solid_capstyle="round", zorder=4)
ax.annotate("solder bridge or wire offcut\nINT → GND", xy=((X(u2) + X(u3)) / 2, v2 - 0.2), xytext=(X(33.0), 6.4),
            fontsize=11, arrowprops=dict(arrowstyle="->"), ha="center")

# 4 wires (1.5 mm) into the channel, same left-right order as their pads, so nothing crosses
LANES = {"SDA": 26.1, "SCL": 27.7, "GND": 29.3, "5V": 30.9}
COL = {"SDA": "#ef6c00", "SCL": "#1565c0", "GND": "#111", "5V": "#d32f2f"}
for n, lane in LANES.items():
    u, v = WIRE[n]
    ax.plot([X(u), X(u), X(lane), X(lane)], [v, 12.9 if n != "5V" else 12.9, 14.0, 22.0], color=COL[n], lw=5, zorder=3,
            solid_capstyle="round", solid_joinstyle="round")
    ax.text(X(lane), 22.4, n, color=COL[n], fontsize=11, fontweight="bold", ha="center", va="bottom")
ax.text(-36.4, 24.9, "Contact board, wire-pad side (seen from outside the cover)", fontsize=14, fontweight="bold", va="top")
ax.text(-36.4, 24.0, "Resistor, bridge and solder joints sit in the wire pocket under the board", fontsize=11, va="top", color="#555")
plt.savefig("../renders/contact-wiring.png", bbox_inches="tight", facecolor="white")
