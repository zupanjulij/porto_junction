#!/bin/sh
# oneway_50 + junction geometry fixes:
#  - oneway_geo.edg.xml: one-way Diogo Botelho edges centred on the road axis
#  - remove 734260451#0: westbound stub between the two Fernao Lopes nodes (only allowed a U-turn)
#  - oneway_geo.con.xml: both Fernao Lopes lanes turn left onto Diogo Botelho
netconvert -s oneway_50.net.xml -e oneway_geo.edg.xml -x oneway_geo.con.xml --remove-edges.explicit 734260451#0 \
  -o oneway_geo.net.xml --no-turnarounds true --offset.disable-normalization true --output.street-names true
