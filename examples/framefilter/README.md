# Frame filters

OpenApoc draws Classic as usual. An optional native library can replace the finished
window image just before presentation. The [CRT example](crt.c) adds scanlines,
RGB phosphor stripes, horizontal light spread and darker edges. It never changes
pixel positions, so pointing at a tile or a button works as before.

## Try the example

Start with a [configured game build](../../DEVELOPMENT.md) and your own extracted
data. From the repository root on Linux:

```sh
cmake --build build --target OpenApoc crt
./build/bin/OpenApoc --Framework.FrameFilter="$PWD/build/crt.so" --Config.Save=false
```

Use the absolute path to the built `crt.dylib` on macOS or `crt.dll` on Windows.
The output directory can include the build configuration. Release the backtick
key (`` ` ``) to switch between CRT and Classic. The mod observes this key;
the game still receives it. Try it over a paused City, a battle or a menu.

**Only load code you trust.** The library runs in the game process with the same
permissions. No data mod automatically loads it. Omit the option and clear any
`Framework.FrameFilter` setting to avoid loading a library or reading back frames.
Toggling the effect off keeps the library loaded and still reads the window.

## Write a filter

The only dependency is [framefilter_api.h](../../framework/framefilter_api.h).
Build a shared library for the game's architecture. Export the C symbol
`int openapoc_frame_filter_v1(OAFrameFilter *filter)`. Initialize your own state,
set `instance`, `render` and `destroy`, and return nonzero. On failure, clean up
and return zero. Missing libraries, incompatible entry points and failed startup
leave Classic active.

OpenApoc calls `render(instance, frame, output)` synchronously on the rendering
thread. The input and everything it points to are read-only until the call returns.

| Input | Meaning |
| --- | --- |
| `pixels` | Window-sized RGBA8 after scaling, including forms, tooltips and cursor. Row zero is the top. Each row occupies `width * 4` bytes. |
| `displayWidth`, `displayHeight` | Logical dimensions before window scaling. For example, a mouse x of 384 on a 768-wide display corresponds to x 480 in a 960-wide frame. |
| `view` | Active City or Battlescape and absolute map center in tiles. Compare successive centers for movement. Other stages and hidden battle turns report `OA_OTHER` and a zero center. |
| `events`, `eventCount` | Ordered key, mouse button, motion and wheel observations since the last call. Mouse coordinates are logical. `code` is an SDL2 keycode or button mask. Events cannot be consumed. |
| `timeMs` | Monotonic milliseconds, independent of the simulation clock. |

Leave the zeroed output alone to keep Classic. Otherwise supply an opaque RGBA8
buffer of the same dimensions. The host ignores mismatched dimensions and uploads
accepted pixels directly from your buffer. Keep it valid until the next `render`
or `destroy` call. Release your allocations in `destroy` before the library unloads.
Never throw across the C interface.

The host reuses its readback buffer and output texture while the size stays the
same. Each frame still requires a GPU readback and, when replacing the frame, a
texture upload. The API exposes no scene graph, picking override, graphics handles
or game objects.
