# Apple releases

[Download the latest notarized Mac app](https://github.com/khallmark/OpenAIpoc/releases/latest/download/OpenApoc-macOS.zip). Unzip it and move OpenApoc to Applications. The Mac build runs on Apple silicon.

## TestFlight on iPhone and iPad

Install TestFlight and open the public invitation link when it appears in the [release notes](https://github.com/khallmark/OpenAIpoc/releases/latest). The app needs iOS or iPadOS 16 or later. Keep a copy of your own X-COM: Apocalypse disc image in Files. At first launch tap **Choose File** and select `cd.iso`, or select the CUE and BIN together. The game checks the files and imports a local copy. The next launch reuses it.

## Release automation

Each push to `develop` on this fork starts a separate Apple builds run. Manual dispatch on `develop` can also produce a release. Pull requests only build and test. The workflow writes the same UTC run creation time into both final Info.plists before signing. For example, 2027-01-01 22:20:42 UTC becomes build `20270101.2220.42`. The marketing version stays separate. Retries retain the build number and release tag.

The Mac job signs with Developer ID and checks the notarization ticket and Gatekeeper result after unzipping. Only the publishing job gets repository write access. It publishes a plain ZIP in a GitHub Release targeting the exact commit. An iOS failure does not block a verified Mac download.

Use the **apple-signing** environment with a branch rule allowing only `develop`. Signing runs automatically, so anyone able to push to that branch can change the signing workflow. Protect write access accordingly. The Mac job uses `MACOS_P12_BASE64`, `P12_PASSWORD`, `APPLE_ID` and `APPLE_APP_PASSWORD`.

## One-time TestFlight setup

1. Register the explicit iOS App ID `com.khallmark.openaipoc` in [Apple Developer](https://developer.apple.com/account/resources/identifiers/list). Create the corresponding iOS app record in [App Store Connect](https://appstoreconnect.apple.com/apps) with the name OpenAIpoc and SKU `openai-poc-ios`.
2. Use an Apple Distribution identity and create an App Store Connect provisioning profile for this exact App ID and certificate. Export the identity with its private key as a password-protected PKCS#12 file. Store the base64 export in `APPSTORE_P12_BASE64`, its password in `APPSTORE_P12_PASSWORD`, and the base64 profile in `APPSTORE_PROFILE_BASE64` in the signing environment. The uploader uses the existing Apple Account and app-specific password. That account needs permission to upload the app.
3. Run Apple builds on `develop`. Missing distribution credentials produce a setup warning. A partial configuration, wildcard, enterprise or device profile fails validation. The signed IPA goes directly to Apple. GitHub never publishes an IPA.
4. The iOS plist declares no non-exempt encryption. Reassess that declaration if encryption changes. After processing, complete the TestFlight beta information. Provide review instructions and an authorized way to test with the required disc data. Create an external tester group and add the build for Beta App Review. Enable a public link once Apple allows distribution. Set the GitHub Actions repository variable `TESTFLIGHT_URL` to the resulting https://testflight.apple.com/join/ link for future release notes.

Upload and external beta approval are separate. Check App Store Connect for build processing, review status and group access. TestFlight does not require registered device IDs or Developer Mode.

## Live3D

Both apps include the city, unit, equipment and debris packs from the same checkout. The Mac app signs its renderer separately. The iOS executable links it directly. Select **Mods → 3D view** after importing your own game disc.

### Preparing battles

Select your own `cd.iso` in Files on iPhone or iPad, or in the Mac file picker. On Mac, selecting an ISO copies it to `~/Library/Application Support/OpenApoc/cd.iso` if that location is free. You can also put it there before first launch. Existing custom disc paths, CUE files and extracted directories stay in place. The game checks an existing disc on startup after an update. The signed app includes the prop models and the generator. No extra downloads, computer, or developer tools are needed to play.

Leave the app open while the main menu shows **Preparing 3D battles**. Allow about 3 GB of additional free space for the generated data. You can play while it works. Battles that start before their terrain is ready use Classic. A later launch reuses completed maps and resumes interrupted work. If preparation fails, check the disc and available storage and restart the app.

The city builds its mesh from live city tiles, lots and layout. Battles also need reusable tactical tilesets. The app reads the original sprites, occupancy masks and animation data, fits the bundled props, and saves the results in the player's private settings folder under `live3d-battle/generated`. Keep this folder out of releases. Older manually installed packs remain supported.

### Cache lifetime

The battle cache follows the renderer's data format, generation code, input models and disc metadata. Ordinary build numbers do not invalidate it. The game replaces outdated generated data and leaves manual packs alone. On Mac the cache lives under `~/Library/Application Support/OpenApoc/OpenApoc/live3d-battle/generated`.

The city stores reusable surface patches in `city-patches.bin` beside `live3d-battle`. It checks the patch algorithm version and the solid masks from the current tile library. Each combination of tile, direction and neighbour is generated on first use. The first time a city uses a tile, the renderer fills in its unseen surfaces using the tile's own disc artwork and the storeys immediately above and below it. It stores the resulting palette indices in `city-patches.bin.paint`. The paint version and the three sprites identify each variant, so a changed neighbour can select different paint while the geometry remains reusable. The renderer applies the current palette, positions, damage and movement at runtime. Both caches can be deleted and rebuilt.
