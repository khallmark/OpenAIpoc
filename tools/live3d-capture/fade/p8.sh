#!/bin/bash
cd /home/user/workspace/repo; S="python3 -u .amp/in/orb-backup/see2.py"; rm -f /tmp/p8*.jpg /tmp/final* 
$S under.save p8 345 0,30,6 45,15,6; $S launch-1.save p8-fly 313 45,30,6 225,30,6; $S corner.save p8-corner 345 225,30,6 135,15,6; touch /tmp/p8.done
