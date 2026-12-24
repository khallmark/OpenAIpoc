export PATH="$HOME/.local/bin:$PATH"; cd /home/user/workspace/repo
for s in 1 4 9; do OA_HAZE=$s LIT=1 OA_EXE=$HOME/private/hook/OpenApoc OA_MODS=$HOME/private/ref/data/mods-timing timeout 300 python3 -u .amp/in/orb-backup/face.py stage$s w-34.save 103:13:6; done; echo done
