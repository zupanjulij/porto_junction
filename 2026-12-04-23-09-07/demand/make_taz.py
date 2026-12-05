# Writes demand/taz.xml: zones porto (east boundary), matosinhos (Avenida do Brasil, NW), foz (western interior).
# Only edges present in oneway_geo (a subset of base) and connected both ways to the other zones are used,
# so every zone-to-zone trip is drivable on both networks.
import os, sumolib
here = os.path.dirname(os.path.abspath(__file__))
net = sumolib.net.readNet(os.path.join(here, "..", "oneway_geo.net.xml"))
E = net.getEdge
PORTO_IN, PORTO_OUT = ["1013043320#0", "-12296423#3", "-1172489852#2"], ["-1016392201#1", "12296423#3", "1172489852#0"]  # Diogo Botelho, Condominhas, Rua do Ouro
MATO_IN, MATO_OUT = ["-13274855#10"], ["13274855#5"]  # Avenida do Brasil
FOZ_MAX_X = 1000  # western interior: Passeio Alegre, Molhe, Gondarem, ...

def reach(e, a, b): return net.getShortestPath(E(a), E(b), vClass="passenger")[0] is not None
boundary = set(PORTO_IN + PORTO_OUT + MATO_IN + MATO_OUT)
foz = []
for e in net.getEdges():
    if e.getID() in boundary or e.getFunction() == "internal" or not e.allows("passenger"): continue
    xs = [p[0] for p in e.getShape()]
    if sum(xs) / len(xs) >= FOZ_MAX_X or e.getLength() < 5: continue
    i = e.getID()
    if reach(e, PORTO_IN[0], i) and reach(e, i, PORTO_OUT[0]) and reach(e, MATO_IN[0], i) and reach(e, i, MATO_OUT[0]):
        foz.append(i)
for a in PORTO_IN + MATO_IN:
    for b in PORTO_OUT + MATO_OUT:
        assert reach(None, a, b), (a, b)

def taz(id, src, snk):
    s = "".join(f'        <tazSource id="{x}" weight="1"/>\n' for x in src) + "".join(f'        <tazSink id="{x}" weight="1"/>\n' for x in snk)
    return f'    <taz id="{id}">\n{s}    </taz>\n'
with open(os.path.join(here, "taz.xml"), "w") as f:
    f.write("<tazs>\n" + taz("porto", PORTO_IN, PORTO_OUT) + taz("matosinhos", MATO_IN, MATO_OUT) + taz("foz", foz, foz) + "</tazs>\n")
print(f"foz: {len(foz)} edges, {sum(E(i).getLength() for i in foz)/1000:.1f} km")
