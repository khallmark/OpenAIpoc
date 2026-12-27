# Run the reload save with a missing hull, missing equipment, an old pack and no pack.
cd /home/user/workspace/repo; M=~/private/ref/data/mods/live3d; A=~/private/runs; H="python3 tools/oa_harness.py"
mv $M/models.dat /tmp/good.dat; trap 'rm -f $M/models.dat; mv /tmp/good.dat $M/models.dat' EXIT
W=$(python3 - <<'P'
ks=[l.split()[1].decode() for l in iter(open('/tmp/good.dat','rb').readline,b'\n') if l.startswith(b'model ')]
print('|'.join(k for k in ks if 'AIRGUARD' in k or '40MM' in k))
P
)
echo "weapons $W"
for c in good hull gun old none; do
 rm -f $M/models.dat
 case $c in
  good) cp /tmp/good.dat $M/models.dat;;
  hull) sed 's/^model VEHICLETYPE_STORMDOG /model VEHICLETYPE_XTORMDOG /' /tmp/good.dat > $M/models.dat;;
  gun)  perl -pe 's/^model VEQUIPMENTTYPE_(?=AIRGUARD|40MM)/model XEQUIPMENTTYPE_/' /tmp/good.dat > $M/models.dat;;
  old)  sed '1s/OAL3/OAL2/' /tmp/good.dat > $M/models.dat;;
 esac
 bash .amp/in/orb-backup/look.sh $A/demo-6223218.save; sleep 9
 echo "== $c: $($H 'gs view3d' | cut -c1-120)"
 $H "screenshot $A/miss-$c.png" >/dev/null
 amp orb service logs oa-game 2>/dev/null | grep 'Live 3D' | tail -3
done
echo MISSDONE
