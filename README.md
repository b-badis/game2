# Foxwave – Tunisia

A 3D surfing, skating and gliding game for Android. A fox in a red chechia crosses Tunisia:
Aïn Draham → Medina of Tunis → Carthage → Sidi Bou Saïd → El Jem → Djerba → Sahara → Tozeur and Chebika, then round again.

**Install:** copy `dist/Foxwave.apk` to an Android 8+ phone and open it (allow "install unknown apps").
The game works offline and asks for no permission except vibration.

**Play:** drag left and right to steer (or tap one side), swipe up to jump, swipe down to duck, drag in any direction
to fly. The first ride teaches each gesture in turn. Choose a site with the pictures, a swipe, or the map.

**One ride per site.** Rapids on a cork raft, the medina rooftops, a race against a Punic warship, the blue rails of Sidi Bou Saïd,
chariots inside El Jem, blank walls to paint in Djerba, a camel and a sandstorm in the Sahara, waterfalls and rope swings in Chebika.
Each one won gives back a bead of Grandma's necklace, with a letter.

- Raised side routes near the end of most sites: harder, with more lanterns and a chest.
- Time of day follows the phone's clock and moves on as you travel. The button under the site name forces day, sunset, night, Ramadan or snow in Aïn Draham.
- **Race a friend:** after a run, "Challenge a friend" sends it as text through any chat app. Pasting that text in the Race page starts the same course with the friend's ghost. No account, no server.
- Lanterns, jumps, ducks and close passes raise a score multiplier up to ×5; a crash resets it. 50 lanterns give back a heart.
- Every site hides three treasures (a Punic coin in Carthage, a birdcage in Sidi Bou Saïd...). Reaching its portal stamps the passport.
- A khamsa absorbs one crash; a jasmine bouquet pulls in lanterns for ten seconds.
- Three missions and one daily challenge pay lanterns, which buy outfits or continue a run. Levels rise with the score.

French, English and Arabic follow the phone's language.

## Grand Prix

Three-lap races against seven rivals on nine closed circuits, from the switchbacks of Aïn Draham to the medina by night.

- **Drive:** hold the phone sideways, lean it like a steering wheel and hold the green pedal (right thumb). The left thumb attacks; the small button brakes, then reverses. Lean all the way in a bend to drift, straighten up for a turbo; the longer the drift, the stronger the turbo. Press the pedal at GO for a quick start, and in the air for a trick. The way the phone is held during the countdown counts as straight ahead.
- **Help at the wheel:** steering help follows the bends and eases the ride off the walls; it can be turned off, as can vibration, and acceleration can be automatic (Grand Prix → Driving). "Recentre" in the pause takes the new way of holding the phone as straight ahead. Chevrons announce the next bend: one white for a gentle one, three red for a hairpin.
- **Smoothness:** leaning sets how far the ride turns away from the road, so level means straight again. The scene is rebuilt at the sharpness of the screen itself. Automatic graphics gives up a little detail only when the phone is steadily too slow, never goes down to a coarse picture, and climbs back as soon as it can; and a 90 or 120 Hz screen falls back to a steady 60 Hz.
- **Finger steering** is still there (Controls, on the race screen or in the pause): the ride goes by itself, drag to steer, pull down to brake, swipe up in the air for a trick. It is also used when there is no motion sensor. Sensitivity is set in the pause. On a keyboard: arrows, space to attack, R to look behind.
- **Rides:** skateboard, yellow taxi, moped, camel, Roman chariot, louage, palm broom. They differ in speed, start, turning and weight. Lanterns unlock and upgrade them.
- **Looks:** the materials of the rides and of many things along the road are worked out in the shader, so they stay sharp up close. Steering wheels, handlebars and front wheels turn, rear lamps light up under braking, and the body dips and leans.
- **Attacks:** harissa, watermelon, olive oil, jasmine, khamsa, and a sandstorm for those who are far behind.
- **Pages:** Race (one tap starts the next circuit), Brooms, Cups, Garage, Attacks, Driving.
- **Cups:** North, Coast and Desert, at three speeds. Single races keep the best lap of each circuit.

## Brooms

Two games in the air, on palm brooms (Grand Prix → Brooms). Lean to turn; the green ▲ button climbs and the blue ▼ button dives (or slide the finger up and down), hands off holds the height. A gauge beside them shows your height, with a gold mark at the height to aim for. The purple button does a looping, or a sideways roll while leaning: nothing can touch the rider meanwhile. With a finger: drag in any direction, double tap for the looping. Keyboard: arrows, space, L looping, E pass, R half-turn.

- **Broom race:** three laps above Carthage. Rings give speed, more so in a looping; columns of warm air throw the broom upwards; a golden dragonfly flies ahead, and catching it gives turbo and a shield.
- **Broom match:** four against four in the amphitheatre of El Jem, two halves of a minute, six hoops, keepers, kick-off after each goal. One button shoots, dashes or asks for the ball, another passes, a third turns round. A goal is worth 10. The golden dragonfly comes back several times: whoever catches it gives the team more speed, double goals or a mirage that confuses the others; the last one is worth 50 and ends the match. A draw goes to a golden goal. Flying prickly pears daze those who do not dodge. The match sheet lists goals, shots, possession, steals and saves.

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
| `js/relief.js` | house fronts in real depth: recessed doors and windows, grilles, lattice bays, shops |
| `js/game.js` | rider physics, obstacles, camera |
| `js/ui.js`, `js/meta.js`, `js/text.js` | screens and map; missions, treasures, outfits and saving; wording |
| `js/acts.js` | the signature rides and the side routes |
| `js/circuits.js`, `js/circuit3d.js` | shapes of the circuits; bending the scenery along them |
| `js/gp.js`, `js/gpui.js`, `js/gptext.js` | racing, rivals and attacks; race screens, cups and garage; wording |
| `js/rig.js` | skeletons, fur, faces and body language of the characters, camel and horses, and the crowd |
| `js/match.js` | the broom match: arena, teams, ball, dragonfly |
| `js/life.js`, `js/mood.js`, `js/ghost.js` | passers-by; time of day and seasons; ghost races |
| `img/` | site pictures, taken in the game with `tools/shot.js` |
| `js/gfx.js` | shaders: surfaces, water, sky, particles, post-processing |
| `js/world.js`, `js/hero.js`, `js/audio.js` | geometry toolbox, fox, music and sounds |
| `tex/`, `props.bin`, `life.bin`, `karts.bin`, `cast.bin`, `broom.bin` | generated textures and models |

`tools/` regenerates the art (Python with `bpy`, numpy, scipy, Pillow): `textures.py`, `ashlar.py`, `cliff.py`, `plants.py`,
`facades_tn.py`, `facades_n.py` (their relief maps), `murals.js`, `heritage.js`, `backdrops.py`, `props.py`, `people.py`, `karts.py`, `rivals.py` (the seven drivers, `cast.bin`), `rig.py` (bones, skin weights and hair; run it on fresh, not yet rigged output of the three scripts before it), `finish.py` (what each surface is made of: car paint, glass, chrome, rubber, wood, leather, weave, marble, clay; splits off what steers; run it last, on the raw output of `karts.py`), `brooms.py`, `icons.js`, then `pack.py`. Tests need the local server above and
Playwright: `tools/soak.js` (autopilot runs), `tools/ui.js` (touch interface), `tools/acts.js` (each signature ride), `tools/sound.js` (music levels),
`tools/circuits.js` (shape of the circuits), `tools/gpsoak.js` (whole races), `tools/match.js` (whole broom matches, or pictures of them), `tools/height.js` (climb and dive buttons), `tools/gpui.js` (race screens, leaning with a pretend sensor), `tools/wide.js` (every screen held sideways), `tools/quality.js` (all picture qualities show the same scene), `tools/pace.js` (the automatic quality rule against pretend phones), `tools/shot.js` and `tools/gp.js` (screenshots).
