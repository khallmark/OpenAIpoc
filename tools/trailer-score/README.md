# Mega-Primus: score for the OpenApoc New Year trailer

`render.py` writes the score: a stereo master, four stems (drums, bass, music, effects) and a cue sheet. The audio is not in Git because these scripts rebuild it.

## Files

| File | What it is |
| --- | --- |
| `render.py` | The score itself, section by section, and the command line |
| `parts.py` | Mixer channels, drum patterns and the main theme |
| `engine.py` | Synthesis, reverb, tempo map, mixing and mastering |
| `sketches.py` | The three one-minute sketches; A (Dome) became the score |
| `mega-primus-cues.json` | Tempo map, every bar and beat, sections and hits, in seconds |

## Rendering

You need [uv](https://docs.astral.sh/uv/), which installs the Python libraries. A full render takes about three minutes and uses about 4.3 GB of memory.

```sh
cd tools/trailer-score
uv run render.py --out /tmp/score
mkdir -p /tmp/sketches
uv run --with numpy --with scipy --with numba --with soundfile sketches.py /tmp/sketches a b c
```

The stems are the same length as the master and add up to it at 0 dB.

## Stretching a section

```sh
uv run render.py --out /tmp/new --cues-only --set fly.bars=16   # timings only, instant
uv run render.py --out /tmp/new --set fly.bars=16               # more bars, same tempo
uv run render.py --out /tmp/new --fit breath=7.2                # exact seconds, tempo moves to fit
```

Sections are `static`, `reveal`, `fly`, `surge`, `city`, `battle`, `breath`, `finale` and `title`. `fly`, `battle` and `finale` need an even number of bars. Change bars first and use `--fit` for the last second or so; it warns beyond 15%. Everything after a stretched section moves, so use the new cue sheet that comes with each render.

## Licences

No samples, loops, presets or recordings are used. `engine.py` calculates every sound, including the drums, choir and piano. The music was written for this trailer.
