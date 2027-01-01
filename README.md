# Foxwave – Tunisia

A 3D surfing, skating and gliding game for Android. A fox in a red chechia crosses Tunisia:
Aïn Draham → Medina of Tunis → Carthage → Sidi Bou Saïd → El Jem → Djerba → Sahara → Tozeur and Chebika, then round again.

**Install:** copy `dist/Foxwave.apk` to an Android 8+ phone and open it (allow "install unknown apps").
The game works offline and asks for no permission except vibration.

**Play:** drag left and right to steer (or tap one side), swipe up to jump, swipe down to duck, drag in any direction
to fly. The first ride teaches each gesture in turn. Choose a site with the pictures, a swipe, or the map.

- Lanterns, jumps, ducks and close passes raise a score multiplier up to ×5; a crash resets it. 50 lanterns give back a heart.
- Every site hides three treasures (a Punic coin in Carthage, a birdcage in Sidi Bou Saïd...). Reaching its portal stamps the passport.
- A khamsa absorbs one crash; a jasmine bouquet pulls in lanterns for ten seconds.
- Three missions and one daily challenge pay lanterns, which buy outfits or continue a run. Levels rise with the score.

French, English and Arabic follow the phone's language.

## Build

`ANDROID_HOME=<sdk> ./gradlew assembleRelease` with JDK 17+. Release signing reads `keystore.properties`
(`storeFile`, `storePassword`, `keyAlias`, `keyPassword`), which is never committed. Updates to an installed
game must be signed with the same key.

To try it in a browser: `cd app/src/main/assets/www && python3 -m http.server 8123`, then open `localhost:8123`.
Useful options: `?w=3` (site 0–7), `?q=0..3` (graphics), `?lang=fr`, `?bot` (autopilot).

## Where things are

| Path (`app/src/main/assets/www`) | Content |
| --- | --- |
| `js/tunisia.js` | the eight sites: scenery, colours, order of sections |
| `js/game.js` | rider physics, obstacles, camera |
| `js/ui.js`, `js/meta.js`, `js/text.js` | screens and map; missions, treasures, outfits and saving; wording |
| `img/` | site pictures, taken in the game with `tools/shot.js` |
| `js/gfx.js` | shaders: surfaces, water, sky, particles, post-processing |
| `js/world.js`, `js/hero.js`, `js/audio.js` | geometry toolbox, fox, music and sounds |
| `tex/`, `props.bin` | generated textures and models |

`tools/` regenerates the art (Python with `bpy`, numpy, scipy, Pillow): `textures.py`, `ashlar.py`, `cliff.py`, `plants.py`,
`facades_tn.py`, `murals.js`, `heritage.js`, `backdrops.py`, `props.py`, then `pack.py`. Tests need the local server above and
Playwright: `tools/soak.js` (autopilot runs), `tools/ui.js` (touch interface), `tools/shot.js` (screenshots).
