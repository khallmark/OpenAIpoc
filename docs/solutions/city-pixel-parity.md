# Check native city pixels against WebGL

Use **the private five-map viewer** and the corresponding native source. The
public viewer quantizes its textures. Its pixels are a different target.

On Linux x86-64 install the EGL and GLES3 development libraries. Configure with
`ENABLE_TESTS=ON`. CMake reads the GLSL ES strings from
`tools/city-explorer/renderer.js` and regenerates the shader header when that
file changes. For a separate viewer checkout, set `-DCITY_RENDERER_JS` to its
absolute `renderer.js` path. No JS runtime runs in the game.

Use Chrome for Testing **Headless Shell 139.0.7258.154** for Linux with its
adjacent ANGLE and SwiftShader libraries intact. Install the comparison driver
outside the source tree. From the repository root:

```sh
npm install --prefix build/pixel-check puppeteer-core@24.16.2
export NODE_PATH="$PWD/build/pixel-check/node_modules"
export CITY_CHROME_HEADLESS_SHELL=/absolute/path/to/chrome-headless-shell-linux64/chrome-headless-shell
cmake --build build --target test_city_explorer
node tools/check_city_explorer.mjs build/city-explorer/index.html build/bin/test_city_explorer
```

With that environment, the model checker also runs the pixel comparison after
each successful model check. On the prototype branch, `cmake --build build
--target city-prototype` assembles the latest private page and runs both checks.
For a faster iteration on the first map alone, run:

```sh
node tools/check_city_pixels.mjs build/city-explorer/index.html build/bin/test_city_explorer "$CITY_CHROME_HEADLESS_SHELL" 1
```

The checker reads the real WebGL drawing buffer at 1280 × 720 and passes only
the source data, camera and mode to C++. Both use the same ANGLE build. C++
constructs its own geometry and draws to RGBA8 with 24-bit depth and 8-bit
stencil. One differing channel fails the run. The first mismatch uses a
top-left origin. The test refuses software fallback.

The 21 frames cover all five maps, all five styles, dusk, both lighting states,
the full city, the ramp and the reverse twin-stack view. This measures settled
scene pixels before UI or CSS compositing. It does not test navigation, Metal,
other GPU drivers or the CPU fallback. Keep private pages, fixtures, binaries
and captures out of Git.
