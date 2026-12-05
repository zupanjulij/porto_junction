# Overview map: removed edges (red), main detour (blue), GUI snapshot area (dashed box).
import os, sumolib, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
d = os.path.join(os.path.dirname(__file__), "..", "2026-12-04-23-09-07")
base = sumolib.net.readNet(os.path.join(d, "base_50.net.xml"))
one = sumolib.net.readNet(os.path.join(d, "oneway_geo.net.xml"))
fig, ax = plt.subplots(figsize=(10, 7.5))
for e in base.getEdges():
    xs, ys = zip(*e.getShape())
    if not one.hasEdge(e.getID()):
        ax.plot(xs, ys, color="#d62728", lw=3.5, zorder=3)
    elif e.getName() == "Rua de Bartolomeu Velho":
        ax.plot(xs, ys, color="#1f77b4", lw=2.5, zorder=2)
    else:
        ax.plot(xs, ys, color="#bbbbbb", lw=0.6, zorder=1)
ax.add_patch(Rectangle((645, 320), 1170, 680, fill=False, ls="--", lw=1, color="#444"))
ax.plot([], [], color="#d62728", lw=3.5, label="Rua de Diogo Botelho, removed westbound direction (~570 m)")
ax.plot([], [], color="#1f77b4", lw=2.5, label="Rua de Bartolomeu Velho (main detour)")
ax.plot([], [], color="#444", ls="--", lw=1, label="area of the screenshots below")
ax.legend(loc="lower left", frameon=False)
ax.set_aspect("equal"); ax.axis("off")
fig.savefig(os.path.join(os.path.dirname(__file__), "overview.png"), dpi=110, bbox_inches="tight")
