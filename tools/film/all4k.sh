(python3 .amp/in/ui.py; python3 .amp/in/shots.py city) > .amp/in/4k-a.log 2>&1 &
(python3 .amp/in/shots.py open; python3 .amp/in/shots.py war) > .amp/in/4k-b.log 2>&1 &
(python3 .amp/in/fights.py; for d in 2 3 4 5; do python3 .amp/in/shots.py $d; done; python3 .amp/in/wipe.py) > .amp/in/4k-c.log 2>&1 &
wait; echo DONE > .amp/in/4k.done
