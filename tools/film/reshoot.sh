#!/bin/bash
cd /Users/khallmark/Desktop/Code/OpenSource/OpenApoc/.amp/in/film4k
python3 .amp/in/deep.py craft $(python3 -c "print(*['v-'+n for n in 'ALIEN_PROBE ALIEN_SCOUT ALIEN_TRANSPORTER ALIEN_FAST_ATTACK_SHIP ALIEN_DESTROYER ALIEN_ASSAULT_SHIP ALIEN_BOMBER ALIEN_ESCORT ALIEN_BATTLESHIP ALIEN_MOTHERSHIP'.split()])") > .amp/in/f-craft2.log 2>&1 &
python3 .amp/in/deep.py guns > .amp/in/f-guns2.log 2>&1 &
python3 .amp/in/deep.py dog > .amp/in/f-dog2.log 2>&1 &
wait; echo RESHOT
