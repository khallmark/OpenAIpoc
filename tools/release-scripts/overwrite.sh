#!/bin/bash
# Does replacing tiles.so under a running game crash it? Usage: overwrite.sh inplace|rename|none PORT
# Runs a private copy of the Linux package in the Alien Dimension under gdb, replaces the module, then turns the view.
MODE=$1 PORT=$2 S=/home/user/workspace/repo/.amp/in/orb-backup P=/tmp/ovw-$1
rm -rf $P; cp -a /tmp/lin2/OpenApoc-Linux $P
SO=$P/data/mods/live3d/tiles.so; cp $SO $P/new.so
export HOME=$P/home LIBGL_ALWAYS_SOFTWARE=1 SDL_VIDEODRIVER=x11; mkdir -p $HOME
cd $P
gdb -q -batch -ex 'set pagination off' -ex "set environment LD_LIBRARY_PATH $P/lib" -ex 'set startup-with-shell off' -ex 'handle SIGPIPE nostop noprint' -ex run -ex 'p/x $rip' -ex 'bt 6' -ex 'info symbol $rip' --args \
  ./OpenApoc --Framework.Data=$P/data --Framework.CD=$P/data/cd.iso --Game.Mods=base:live3d --Game.TileRenderer=live3d \
  --Game.Load=$S/aliencrash/x/fly.save --Config.Save=0 --Config.Read=0 --Game.SkipIntro=1 --Framework.AudioBackends=null \
  --Framework.Screen.Mode=windowed --Framework.Screen.Width=1024 --Framework.Screen.Height=640 \
  --Framework.Harness.Enable=1 --Framework.Harness.Port=$PORT --Logger.dialogLevel=0 > $P/gdb.log 2>&1 &
G=$!
cat > $P/drive.py <<'PY'
import socket, sys, time
port = int(sys.argv[1])
def send(line, wait=60):
    with socket.create_connection(('127.0.0.1', port), wait) as s:
        s.settimeout(wait); s.sendall((line + '\n').encode()); return s.recv(65536).decode().strip()
def until(line, want, limit):
    end = time.time() + limit
    while time.time() < end:
        try:
            if want in send(line): return True
        except OSError: pass
        time.sleep(1)
    return False
if sys.argv[2] == 'ready':
    print('city', until('status', 'CityView', 240))
    print(send('control BUTTON_SPEED0 click'), send('control BUTTON_TAB_2 click'))
    print('3d', until('gs view3d', 'active=1', 240), send('gs view3d'))
else:
    alive = 0
    for i in range(20):
        try: a = send('gs view3d', 30)
        except OSError as e: a = repr(e)
        alive += 'active=1' in a; time.sleep(1)
    print('answered', alive, 'of 20, last:', a)
PY
python3 $P/drive.py $PORT ready
case $MODE in
  inplace) cp $P/new.so $SO;;
  rename) cp $P/new.so $SO.tmp; mv $SO.tmp $SO;;
esac
echo "replaced: $MODE"
python3 $P/drive.py $PORT after
grep -nE 'SIGSEGV|SIGBUS|^\$1|^#|No symbol|FATAL' $P/gdb.log | cut -c1-170
[ -n "$(pgrep -f "$P/data")" ] && echo STILL_RUNNING; pkill -f "Harness.Port=$PORT"; wait $G 2>/dev/null; echo DONE
