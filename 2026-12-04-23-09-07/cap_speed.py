# Writes an edge patch capping every edge faster than 50 km/h to 50 km/h (OSM defaults assume rural limits).
import sys, xml.etree.ElementTree as ET
CAP = 13.89
net, out = sys.argv[1], sys.argv[2]
with open(out, "w") as f:
    f.write("<edges>\n")
    n = 0
    for e in ET.parse(net).getroot().iter("edge"):
        if e.get("function") != "internal" and float(e.find("lane").get("speed")) > CAP:
            f.write(f'  <edge id="{e.get("id")}" speed="{CAP}"/>\n'); n += 1
    f.write("</edges>\n")
print(net, "->", n, "edges capped")
