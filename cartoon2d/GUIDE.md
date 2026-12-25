# Cartoon2D: the English channel's daily Short

Since Dec 16, 2026, the English channel's daily video is a hand-made 2D cartoon. The reference
for quality is `episodes/2026-12-15-shadow-mind`. The owner called it "prime" and asked for this
quality every day, with a **new story each time**. Do not reuse or reskin that story. The
scheduled 3D run of `autopilot-en.yml` is switched off by the flag file `EN_DAILY_2D`; delete
that file to bring the 3D daily video back. The Spanish channel keeps the 3D pipeline for now,
and moves to 2D only if the owner says so.

## The quality bar (every episode)

- **Format:** a "What if…?" premise told as a **little story**, not an explainer. Use 2–3
  recurring characters (Max, Zoe, plus a grown-up) who talk to each other. Aim for 25–32 s,
  1080×1920 at 30 fps, and 8–10 shots of 2–5 s.
- **Hook:** the narrator asks the question in the first 0.3 s, and big Luckiest Guy hook words
  pop up word by word. Something strange is already moving in frame 1.
- **Physical comedy:** characters **grab, hold, throw and use objects** with their hands, using
  IK targets and `holdc`/`offer`/`grabcap`. There is one central visual gag that escalates two or
  three times (the shadow steals the cone → the cap → everyone's shadow leaves).
- **Acting:** use overlapping action (`poseLag`) with back-ease overshoot, and talk gestures while
  speaking. Add blinks, eye darts and look targets, and expressions changing over time
  (`faceAt`). The lip-sync comes from `amp.json`. Reactions go to the **listener** too.
- **Camera:** every shot moves. Use slow push-ins, tilts that reveal (up/down), a punch zoom on
  the punchline, and handheld drift. Add motion blur on fast moves, depth-of-field on close
  backgrounds, a vignette and a warm grade.
- **Captions:** in Luckiest Guy, 3 words at a time, with a pop on the current word in the
  speaker's colour. Keep them at the top (y≈330 since Dec 17; y≈1470 covered short or low
  faces), never over faces, and auto-fit to the width.
- **Sound:** voices from Kokoro (one voice per character, kids pitched up). Write an original
  score in `audio.py` that follows the mood of each shot: mystery, playful groove, record-stop
  silence, punchline hit, warm ending button. Put SFX **on the exact frame** of each action
  (poof, whoosh, thump, slurp, ting). Duck the music under the voices and master to -14 LUFS.
- **Ending:** a final twist or loop and a question for the comments. Never end on a fade to
  nothing.
- **Look:** a painted background plate (wide + blurred close version) behind flat-shaded
  stick-figure characters with outlines, contact shadows and a radial head volume.
- **New person and new job every episode (owner's rule, Dec 16):** Max and Zoe stay as the
  recurring kids, but each episode adds a **new grown-up character with a different job**. Their
  look and props must say the job at a glance: uniform colours, a hat or helmet drawn on the
  head, a tool in hand and a voice from `cast.json`. Examples: firefighter, chef, astronaut,
  vet, mail carrier, pilot, scientist, lifeguard, farmer, magician, zookeeper, plumber,
  librarian, bus driver, dentist, pizza maker. Their job should drive the gag; it is not just a
  costume. Never repeat a person or a job; check the "guest" column in `IDEAS.md`.
  - Used so far: ice-cream vendor (Dec 15), Grandpa, who has no job (Dec 16), mail carrier (Dec 17),
    house painter (Dec 18), barber (Dec 19), PE coach (Dec 20), firefighter (Dec 21), lifeguard (Dec 22), magician (Dec 23),
    astronaut (Dec 24), baker (Dec 24, the 3D film).
- **Characters get better every episode (owner's rule, Dec 16):** each new episode must ship
  at least **one real improvement to the rig or acting**, visible on screen. Pick it from the
  backlog below (or something better you notice in the stills). Test it with a pose/expression
  sheet so Max and Zoe stay on-model and older episodes still render, then log it in the
  changelog.
  - **Backlog** (no fixed order; add to it whenever you see a weakness):
    - Bent elbows/knees with soft joints (no straight sticks), and real hand shapes: grip,
      pinch, thumbs-up, peace, open palm facing the camera.
    - A 3/4 head turn, a body turn and a profile walk, plus a proper run cycle with lean and
      squash-and-stretch on the foot plants.
    - Body types and heights per character (tall, short, round) and different shoes. (Hair
      styles done Dec 20; still to do: long straight hair, braids, a moustache.)
    - Richer faces: more mouth shapes per sound, eye highlights, squint, a wink, tears, puffed
      cheeks, tongue-out, sleepy lids, angry vein, a sparkle grin.
    - Secondary motion: hair, scarf, clothes and props follow through and settle; anticipation
      before every big action; smear frames on fast moves.
    - Shading: rim light matching the background light, soft cast shadows that follow the
      pose, and colour grading per scene.
    - Hands interacting with things: holding with both hands, passing objects, catching, and
      props that sit correctly in the fingers.
  - **Changelog:**
    - Dec 15: articulated rig, IK hands, visemes, living shadows.
    - Dec 16: throw/snow poses, scarves, hat/chest outfit hooks and 9 job outfits
      (`lib/outfits.js`).
    - Dec 17: wink (`st.wink` = 1 for the right eye) and puffed cheeks (`st.puff`), sword poses
      (guard, raise, slash, thrust, block, jump, bash, fistbump) and elbows (`lelbow`, `relbow`).
    - Dec 18: hand signs `hands: {r: 'thumb'}` (thumbs-up) and `'peace'` (two fingers), drawn upright
      in world space whatever the arm angle; painter outfit (`O.JOBS.painter`, overalls, cap, roller prop).
    - Dec 19: a sneeze face `sneeze: 0..1` (the build-up: squinting lids, wrinkled nose, an O mouth that grows)
      and above 1 (the CHOO: eyes squeezed into chevrons, scrunched brows, a wide-open mouth); pair it with
      `sneezePose` in the episode (head back, then a snap forward). New guest outfit `JOBS.barber` (slick hair
      drawn as a hat so `nocap` makes him bald, striped waistcoat, bow tie, comb; snipping scissors prop).
    - Dec 20: volume hair styles for guests `hair: 'afro' | 'bun' | 'curly' | 'bob'` (`style.hairc` colour,
      `style.band` for the bun band) and a beard (`style.beard` colour). The hair follows through: `hairBob`
      (-1..1) squashes and stretches it on jumps and landings, `hairLag` sways it, and it breathes a little.
      Also `nobow` (Zoe without her bow) and `bare: 0|1` (that foot in a sock, the shoe off). New guest outfit
      `JOBS.coach` (afro, red sweatband, blue tracksuit, whistle on a lanyard; clipboard and stopwatch props;
      `make({band, whistle})` leaves pieces off). Tested on a pose/face sheet: Max and Zoe on-model.
      New background `backgrounds/school_field_*` (school sports field).
    - Dec 21: eye emotions. `st.sparkle` (0..1+) gives big glossy pupils with two highlights and, above 0.3,
      twinkling star glints round the eyes (wonder, "Wow! Can I try?"); `st.tears` (0..1) draws tear streams
      under the eyes that grow with the value (the comic cry, stuck up the tree). Both live in `eye()`.
      Tested on a pose/face sheet (`episodes/2026-12-21-yoyo-rescue/posesheet.jpg`). First use of
      `JOBS.firefighter`. New background `backgrounds/firehouse_tree_*` (park, fire station, tall oak).
    - Dec 22: tongue out. `st.tongue` (0..1) pokes a pink tongue out of the mouth that wags side to side and
      grows with the value (a raspberry, a silly face); pair it with a 'laugh' or 'grin' mouth and keep the hands
      off the face (IK them beside the head). Tested on a pose/face sheet
      (`episodes/2026-12-22-copycat-gulls/posesheet.jpg`). First use of `JOBS.lifeguard`; new animal: the
      seagull (`gull()` in that episode, with wave/spin/whistle/stomp/point/tongue/dance/fly actions). New
      background `backgrounds/beach_tower_*` (beach, lifeguard tower, sea).
    - Dec 23: dizzy face `dizzy: 0..1` (above 0.5 the eyes become turning spirals; three stars circle the head, the
      back one dimmed), for a spin, a fall or a pop; pose sheet in `episodes/2026-12-23-magic-hat/posesheet.jpg`.
      New backgrounds `party_stage_wide/close.jpg` (garden party, puppet stage, bunting).
    - Dec 24: **characters touch the world.** The rig got leg IK (`legIk`), hands that close around an object
      (`grip`), things carried between body and arms (`mid`), an arm behind the body (`far`), rounded elbows and
      knees (`soft: 1`) and a shoe angle (`toe`). `lib/interact.js` has ready actions: walk and push (planted feet,
      no sliding), sit, swing, climb, bike, pull a rope, toss and catch, high five. Moving test:
      `episodes/2026-12-24-touch-test` (a test, not an episode; sheet in its `posesheet.jpg`). **Use at least two of
      these actions in every new episode**, with `soft: 1`, and run `node ../../lib/reach.js` to check that hands
      and feet really arrive.
      First episode that uses them: `episodes/2026-12-24-moon-rope` (pull, push, walk on a rolling ball, sit, swing).
      It also brings **light from an object**: a multiply layer (`#night`) that is clear around the moon and blue far
      from it, plus breath puffs, falling snow, `moon()` (squash, poke, five faces) and `star()` with faces. New
      background `snow_night_*`: the snow park repainted as a night (stars, lit windows, fairy lights).
    - Dec 25-31 (seven episodes in one night, each with one new trick):
      - **`lib/stage.js`** is the shared stage: every episode's `film.js` only describes its scenes (camera,
        actors, keys) and calls `stage(E)`; copy the newest episode, never an old one. `tilt`, `ghost` and
        `clipY` of an actor; `cloud()`, `sparkles()`, `lines()`, `confetti()` effects; `lib/make.sh` does voices,
        sound, render and sheet in one go.
      - `lib/pets.js`: dog (sit, walk, talk), cat, parrot, hamster in its ball, goldfish.
      - Echo people: the same rig in one colour (Dec 27). Pause: a colour filter with only the kids in colour (Dec 28).
      - Sticky shoes `style.shoe`; walls as floors: two frames of reference and a camera that rolls (Dec 29).
      - A drawing that becomes real: a wipe from the pencil version to the painted one, and a dinosaur made of
        boxes (Dec 30). Pictures made of sparks, fireworks and `lit` faces (Dec 31).
- **Original:** these are our own characters and story. Never copy another creator's characters,
  names or bits.
- **Audience:** the owner is a minor and the audience is general. Keep it kind and safe for kids.

## Daily procedure (about 1–2 h)

1. **Pick an idea.** Choose a new "What if…?" with a visual gag that can only be shown, not
   said. Check `IDEAS.md` and `app/content/planned_topics.json` so it is never repeated, then
   add it to `IDEAS.md`.
2. **Write the episode.** Create `episodes/<date>-<slug>/` with:
   - `lines.json`: `[speaker, text]` per shot. Shot 0 is the narrator's hook question. Keep lines
     short and rephrase if Kokoro drops repeated words.
   - `cast.json`: optional, only for new voices.
   - `film.js`: copy the reference episode's structure (maths, `poseAt`/`poseLag`/`faceAt`,
     camera, `caption`, `hook`, transitions) and write **new** shots, props and staging.
     `frame(T)` returns an SVG string. Export `{ frame, TOTAL, SH, VO }`, where
     `SH[i] = {start, vo, dur}`.
   - `audio.py`: score + SFX timed to `SH` using `lib/sound.py`.
3. **Make voices:**
   ```bash
   PYTHON=$PWD/.venv/bin/python cartoon2d/lib/make.sh cartoon2d/episodes/<ep> voices
   ```
   This writes `vo/` and `amp.json`. Read the durations and set `DUR`/`OFF` so each line fits
   its shot.
4. **Check stills** before the full render:
   ```bash
   cd cartoon2d/episodes/<ep>
   node ../../lib/render.js 0.4,2,5,...
   ```
   Tile the stills into a sheet and look at it. Fix faces hidden by props, captions over faces,
   people cut off at the frame edge and props in the wrong hand. Repeat until it is clean.
5. **Build:**
   ```bash
   PYTHON=$PWD/.venv/bin/python cartoon2d/lib/make.sh cartoon2d/episodes/<ep> picture
   ```
   This writes `video.mp4` plus `sheet.jpg`. Watch the sheet. The loudness should be about
   -14 LUFS.
6. **Publish (private).**
   - Copy the video to `productions/<slug>/publish/video.mp4` and write `metadata.json`:
     English title with `#Shorts`, a short description, tags, `category_id` "1", `language` "en",
     `privacy` "private" and a comment question.
   - Commit, open a PR, wait for the tests, then merge.
   - Dispatch `autopilot-en.yml` with `command=publish-file` and
     `run_id=productions/<slug>/publish`.
   - Check the run log for `privacy: private` and the Studio link.

**Setup in a fresh container:**
```bash
scripts/install_kokoro.sh
```
This puts the model in `models/kokoro`, or set `KOKORO_MODEL_DIR`. Playwright, Chromium and
ffmpeg are needed for rendering, and `.venv` must have `kokoro_onnx`, `soundfile` and `numpy`.

## Toolkit

- **`lib/rig2.js`** draws a jointed character: `draw(st)` → `{svg, lhand, rhand, head, hr, mouth, eyes}`.
  - Poses: stand talk point point_up hands_head shock explain think dream belly fists shout
    sheepish cool lean offer shrug wave holdc lick lickL point_down stomp grabcap cheer.
  - Faces: happy smug dreamy shock worry panic laugh stern angry sheepish grin curious.
  - Main state fields: `x y s sx pose face look blink talk vis hands{l,r: mitt|open|point|fist}`
    and `ik{l,r:[x,y]}` (world hand targets).
  - Optional state fields: `squash lift shadow`.
  - Style: `shirt hair cap glasses stache tie bow`.
  - Extras: `blush sweat drool shades browUp`.
  - Add new poses to `POSES` when a gesture is missing.
- **`lib/interact.js`** has physical actions as pure functions of time; spread the result over the actor. `swing`
  and `bike` return `{ st, back }`: draw `back` (the prop) first, then the character with `st`. `ladder` draws one.
- **`lib/reach.js`** lists the hands and feet that do not reach their target.
- **`lib/render.js`** renders frames with Playwright (6 pages in parallel) and embeds the fonts.
  It also writes `timeline.json` for the mixer.
- **`lib/voices.py`** runs Kokoro, then pitch and tempo per character, trim and loudnorm, and
  writes `amp.json` for lip-sync.
- **`lib/sound.py`** has the instruments (marimba, pizz, celesta, steel, pad, groove) and the SFX
  (whoosh, popfx, thump, slurp, spooky, shimmer, ting, hit, chalk, bell).
- **`lib/mix.py`** combines voices, ducked music and SFX at -14 LUFS.
- **`backgrounds/`** holds the painted plates (golden park wide and close, classroom).
  - For a new place, generate one with an image model: a 9:16 painted cartoon background, no
    people, plus a blurred close-up version.
  - If image generation is unavailable, ask the owner for images and give them the prompts.
