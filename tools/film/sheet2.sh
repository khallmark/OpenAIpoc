FF=/Users/khallmark/.cache/uv/archive-v0/hP7M2VuzJ4puJQnWy_o7r/lib/python3.13/site-packages/imageio_ffmpeg/binaries/ffmpeg-macos-aarch64-v9.0
cd .amp/in/reel; for f in "$@"; do n=$($FF -i $f.mov 2>&1 | sed -n 's/.*Duration: 00:00:\([0-9.]*\),.*/\1/p'); $FF -y -loglevel error -i $f.mov -vf "fps=4/$n,scale=512:-1,tile=4x1" -frames:v 1 -update 1 -q:v 3 p-chk-$f.jpg & done; wait
