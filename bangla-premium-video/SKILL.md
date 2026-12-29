---
name: bangla-premium-video
description: Edits a raw talking-head video into a premium motion-graphics reel or video, for Bangla or English speech. Animated text timed to the speech, silence cutting, big words behind the head, b-roll clips, changing shot sizes, story scenes (cards, timeline, laptop, chat, charts, maps), objects that act out the sentence (shutter, stamp, lock, doors), floating words, comment ending, countdown lists, 17 text styles, 13 transitions, speaker glow, 3-second hook, offer card, 7 colour themes, 9 Bangla fonts, studio-clear voice, camera-style colour grading, blurred background, quiet music and sound effects matched to each action. Outputs MP4, vertical 9:16 or landscape 16:9. Use this whenever the user uploads a raw or talking video and asks to edit it, make a reel, ad or course video, add Bangla or English captions or animated text, or says things like "edit this video", "make this a premium reel", "এই ভিডিওটা এডিট করে দাও", "রিল বানিয়ে দাও", "প্রিমিয়াম এডিট", "ভিডিওতে লেখা বসাও", even if they do not name the skill.
license: MIT
compatibility: Needs code execution with Python 3.9+, ffmpeg, Chromium (Playwright) and internet access to PyPI and GitHub. About 4 GB RAM.
---

# Bangla Premium Video

Turn one raw talking video into a finished edit. The scripts do the mechanical work. Your job is the part that needs judgement: hearing out the script correctly, choosing the cuts, and directing the scenes.

Write to the user in their language (usually Bangla), in plain words, without file paths or tool names.

`SK` below is the folder that holds this file. Run commands from anywhere.

## The order of work

1. The user gives a raw video. Set up, transcribe and look at it (steps 1 and 2 below).
2. **Ask the seven steps** in `references/interview.md`: purpose, size and cuts, style and colour, fonts and text, scenes and b-roll, sound and picture, last scene. One step per message, with choices to tap, and always "আপনি ঠিক করুন" as one of them. People know what they want when they see the choices, and seldom write it by themselves. Do not ask what they already said.
3. Cut, direct and check the scenes (steps 3 to 5).
4. **Send a picture of every scene** and wait for "ঠিক আছে" (step 6).
5. After the yes, finish everything: sound, render, check, deliver (steps 7 and 8).

If the user says to make it directly ("সোজা বানাও", "খুব ফাস্ট") or nobody can answer, skip 2 and 4 and use the defaults:

- **Size**: the same orientation as the video. A reel from a landscape video is 1080x1920.
- **Theme**: `blue`, `lime`, `green`, `yellow`, `orange`, `purple` or `cream` (cream paper, near-black cards, yellow words). Default `blue`. `"theme2"` is the second colour for the style `alt` (default yellow, or blue with a yellow or orange theme).
- **Language**: the language the person in the video speaks, Bangla or English. It decides the speech model, the digits and the text on screen, and is separate from the language you write to the user in. If you cannot tell, ask, or run both.
- **Font**: Hind Siliguri for Bangla and Outfit for English.
- **SRT**: optional. If they have one, its wording wins over speech recognition.

## Workflow

### 1. Set up

```bash
bash $SK/scripts/setup.sh          # Bangla speech. English speech: setup.sh en   Both: setup.sh all
                                   # installs tools, downloads speech and cutout models once (400 to 900 MB)
mkdir -p proj
```

If the download is blocked, tell the user which addresses must be allowed (`github.com`, `release-assets.githubusercontent.com`, `objects.githubusercontent.com`, `pypi.org`, and `cdn.playwright.dev` if no Chromium is installed). With an SRT you can run `setup.sh --no-asr` and skip the speech models.

Write `proj/project.json`:

```json
{"video": "/full/path/raw.mp4", "width": 1080, "height": 1920, "theme": "blue"}
```

**English speech**: add `"lang": "en"`. Digits, commas (1,250,000), the $ sign on coins and cash, line spacing and the base font (Outfit, or `font_en`) then follow English. `"currency": "£"` changes the sign. Write the scenes in English in exactly the same way.

Fonts: `"font"` is one of hind-siliguri, baloo-da-2, anek-bangla, noto-sans-bengali, noto-serif-bengali, tiro-bangla, galada, mina, atma. `"font_en"` is outfit, poppins or montserrat. For a font the user owns (UN Bangla, Li Ador and so on), put the files in the project folder and write `"font_files": {"regular": "UNBangla-Regular.ttf", "bold": "UNBangla-Bold.ttf"}`. It must be a Unicode font: Bijoy/SutonnyMJ files show wrong letters.

**Camera look** (automatic): `"look": "pro"` is the default. `prepare.py` measures this footage (face light, colour cast, haze) and builds its own grade: brighter face, natural skin, real blacks, a sky with colour, light sharpening. Skin is never whitened. `"grade_strength": 0.6` softens it. Other looks: `natural`, `clean`, `cinematic`, `warm`, `accent` (greys everything except skin and the theme colour, for busy backgrounds such as a gym or a shop).

**Lens blur**: `"depth": true` (or 0.4 to 1.5) keeps the speaker sharp and puts the background softly out of focus. It does more than any colour for "looks like an expensive camera". Use it when the user wants a premium camera look and the speaker stands free of the background. Leave it out when a mic arm, laptop, table or product stands in front of him, when he holds something up, or when several people are in the picture: those things would blur too. It is a separate step after `prepare.py`.

**Shot sizes**: put `"shots": "auto"` in `project.json`. One camera then looks like several: speaker scenes change between `wide`, `medium` and `close`, measured from the real head size. Set it by hand where the meaning asks for it, `{size:'close'}` on the strongest line, `wide` on a calm one. Cut (`transition:'cut'`) between two sizes. Below 1080p footage stay with `wide` and `medium`, because `close` enlarges the picture almost twice.

**B-roll**: if the user gives clips, put them in `proj/clips/` and run `clips.py`. They play while the voice goes on, and their colours move towards the main footage. Look at a frame of every clip first and place it on the sentence that names what it shows. Two to four seconds each, 15 to 35 percent of the video, and come back to the face for the key line. Never invent footage of the user's clients, results or product, and do not download clips from the web on your own: ask the user for his own, or for stock he has the right to use. Without clips, skip b-roll and use the other layouts.

**Studio voice** (automatic): `audio.py` removes background noise first, puts soft s and sh sounds back, softens room echo, then shapes the tone like a close microphone, takes out ringing frequencies, evens out loud and soft sentences and compresses. `"voice": "natural"` keeps the original tone and only cleans, `"off"` leaves it alone. Always keep this order; adding treble or volume before noise removal makes the hiss louder. A voice recorded far away, in wind or clipped gets much better but not studio perfect: say so honestly.

Optional keys: `start`, `end` (seconds to keep), `drops` (`[[15.1,17.4]]`, bad takes to remove), `silence_db` (default -34; use -28 for noisy rooms), `min_silence` (0.33), `fps`, `tail` (seconds held at the end, 1.5), `grade` (an ffmpeg filter), `music`, `music_db`, `sfx`, `sfx_style`, `sfx_db`, `camera`, `voice`, `look`, `depth`, `hook`, `pace`, `shots`, `clips`, `bpm`.

### 2. Get the words

```bash
python3 $SK/scripts/transcribe.py proj              # or: --srt file.srt
```

For English it prints one reading with punctuation and `word@time`. It is usually accurate, but check names, brands, numbers and idioms against the sense of the talk, and leave out filler words. For Bangla it prints two independent machine readings, A and B, with a time after every word of B. Both contain mistakes, especially in English words said with a Bangla accent ("ইউরাল" is ইউআরএল, "হটসেপ" is হোয়াটসঅ্যাপ, "ক্লান্টার্টিং" is ক্লায়েন্ট হান্টিং). Work out what was really said from both readings and the meaning of the whole talk, then write the full corrected script with times. Rules:

- Show only what the speaker says. Do not add claims, prices, numbers or promises.
- Treat prices, percentages, names, phone numbers and links as high risk. Check that they agree with each other (5000 down to 299 is 94% off). List anything uncertain for the user at the end.
- You cannot hear the audio, so say so instead of claiming you listened.

### 3. Ask, then cut

Now that you know the talk, go through `references/interview.md` and write the answers to `proj/project.json` and `proj/brief.md`.

Look for retakes: repeated phrases, a sentence that restarts, laughter. Put them in `drops`, keeping the better take. Then:

```bash
python3 $SK/scripts/prepare.py proj
python3 $SK/scripts/clips.py proj                 # only with b-roll in proj/clips/
python3 $SK/scripts/depth.py proj 540             # only with "depth"; repeat until DEPTH DONE
```

It cuts silences, extracts frames, follows the speaker's head, and writes `build/contact.jpg`, one frame per second labelled with source time. **Look at that picture.** You need it to know who is on screen, where they point, where the camera shakes or drops, and how much space is above the head. If you find a bad stretch, add it to `drops` and run again.

**Hook (optional).** For a reel, ad or promo, or when the user asks for a strong opening, pick the 1.5 to 3 seconds that would stop a scroller: a question, a surprising number, the pain, the boldest claim. Use the transcript and the contact sheet, take a complete phrase, and choose a moment where the face is clear. Write it in `project.json` as `"hook": [2.8, 5.0]` (source seconds) and run `prepare.py` again. That moment plays first, then the video runs from its start, so nothing is lost. Tell the user which second you chose and why. Skip it for lessons and for videos whose first sentence is already strong.

### 4. Direct the scenes

Read `references/scenes.md` and `references/story.md` first. Then write `proj/scenes.js`. All times are seconds in the original recording, so they never change when cuts change.

Plan before writing. Go through the script line by line and give each idea one scene of about 1.5 to 5 seconds:

- **Alternate** the speaker with graphics. Roughly half the time on the speaker's face keeps it human. Avoid more than two graphic scenes in a row.
- **Choose the layout from the meaning**, using the table in `references/scenes.md` ("Which layout for which sentence"). Use at least six different layouts in a one-minute video. Repeating one layout is what makes an edit look like a template.
- **Act it out.** When a sentence describes something happening (closes, is rejected, reaches the top, must choose), use a story object from `references/story.md` instead of another card. Three to six in a minute, each a different one.
- **Depth**: give about a quarter of the graphic scenes a `wall` word. The camera moves by itself.
- **The signature text block** is `stack()`: a thin line, one huge word tight under it, a quiet tail at the right. Use it for most speaker scenes. One big idea per scene. If everything is big, nothing is.
- **One hand-drawn mark** (`circle`, `underline`, `strike`, `selectbox`, `viewfinder`) every three or four scenes, on the word that matters most.
- **Effects that need restraint.** Each one works because it is rare. In a one-minute video use `mood` one to three times (red or mono for the problem, back to normal for the solution), `aura` two to four times on the lines that matter, `silhouette` once at most, `d3` or `neon` on the key words only, `burn` once or twice at a turning point. Never stack more than two of them in one scene, and never use all of them in one video just because they exist.
- **Two colours**: keep the theme colour for most words and `alt` for the one word or number that must be remembered.
- **Pace**: with `"pace": "fast"` in `project.json` (reels, ads) `meta` flags every picture that stays longer than 3.4 seconds; aim for 2 to 3. Leave one or two shots without any text, `shot(12.05)`, at a moment where the face or the gesture says enough. Keep the normal pace for lessons and calm talks, where fast cutting makes people miss the point.
- **`offer`** is for the actual offer, once, near the end. Use only the offer, price and button words the user or the speaker gave. **`swing`** at most three times, and swap laptop and phone.
- **Red** only for problems and loss. Accent colour for solutions.
- **Transitions** are chosen for you. Set `flash`, `leak` or `diagonal` yourself only at a real turn in the story, two to four times a minute.
- **`hero`, `behind`, `offer()`, `cutout()`, `aura`, `silhouette` and `mood`** need the slow cutout step (about half a second a frame), so keep them under about a third of the video. Use `hero` for the two to four peak moments: the offer, the price, the final call.
- **Pictures**: if the user gives a product photo or logo, put it in `proj/images/` and use `image()` with `sun()`. If the product is only in the speaker's hand, use `cutout()` with a small `sw`. Never invent a product picture.
- If nothing in the library fits the main metaphor, draw one small SVG with `E()`. One custom drawing lifts the whole video.
- Start a new scene exactly at a camera change, which `prepare.py` lists.
- **A numbered list** ("৩টা ভুল", "top 5") is one `countdown()` scene, see `references/story.md`.
- Last scene: the call to action, with a `button` if the speaker names one. When viewers should comment a word to get a link, use `comment()` on that sentence, or `endcard()` after the speech if he does not say it. Ask for or confirm the comment word and what is sent, because the user has to deliver it.

`assets/examples/effects-tour.js` shows 3D and neon text, aura, moods, glass and the 3D panel in working code.

`assets/examples/pattern-tour-vertical.js` and `pattern-tour-landscape.js` show every layout in working code. Take the patterns, not the words.

### 5. Check, then look

```bash
python3 $SK/scripts/render.py proj meta            # scene lengths + automatic layout check
python3 $SK/scripts/matte.py proj                  # only if there are hero/behind scenes
python3 $SK/scripts/render.py proj preview         # contact sheet, end of every scene
```

Fix every line under LAYOUT PROBLEMS. `meta` also prints how bright the background is behind the text. Then open the preview images and check with your own eyes: is any text over a face, cut at the edge, or unreadable? Is Bangla joined correctly? Is every scene filled? Do neighbouring scenes look different? Zoom in on the hair in each hero and behind scene (`render.py proj zoom 12.4 40.1`), since a rough hair edge is the first thing people notice. Fix and preview again until it is clean. Previews take seconds and the full render takes minutes, so do all fixing here.

If you change where a hero or behind scene starts or ends, run `meta` and `matte.py` again.

### 6. Show the storyboard, wait for a yes

```bash
python3 $SK/scripts/render.py proj board           # board_1.jpg, board_2.jpg ... in build/
```

Each page shows six scenes: number, real frame, time, the words on screen and how the scene comes in. Look at the pages yourself, then send all of them and ask in one line: "ঠিক আছে" to go on, or the scene number with the change ("৩: লেখা বদলাও"). A wrong name, price or spelling costs seconds here and a whole render later. Change only the scenes the user names, send only the pages that changed, and go on after the yes.

Skip this step when the user said to make it directly, for a small change to a video he has already seen, or when nobody is there to answer. The storyboard shows pictures only: say that sound and movement come with the video.

### 7. Sound

```bash
python3 $SK/scripts/audio.py proj
```

This cleans the voice, writes original music that follows the story, ducks it under speech and places sound effects on the animations. Set the mood changes in `project.json` by source time:

```json
"music": [[0,"tension"],[14,"problem"],[37,"calm"],[52.6,"lift"],[67,"groove"],[92,"climax"]]
```

Moods: `tension`, `problem`, `calm`, `warm`, `lift`, `groove`, `climax`.

**Keep the music at its default level.** It is quiet on purpose: users found a louder bed noisy, and the voice must win. Change it only when the user asks. `"music_db"` steps: -33.6 default, -27 clearly audible, -21 strong. `"music": "off"` removes it.

**Sound effects** follow the action by themselves (`"sfx_style":"smart"`, default): a pencil for drawn marks, counting for counters, a thump for a stamp, paper, shutter, lock, coin, mouse click. Words and cards draw from a pool of more than 30 short sounds, mixed anew for every video; none comes back more than three times in a minute, and many words stay silent, because a sound on every word is what makes an edit boring. Whooshes sit on scene changes only, never on text, because airy sounds on words make an edit hissy. `audio.py` prints which sounds were used and how often; the table is in `references/story.md`. Other styles, only when the user asks: `boot` (one bubble pop for everything), `boot-only` (scene changes get a pop too), `classic` (whooshes on words as well). `"sfx"` sets the level: `light`, `medium` (default), `strong` or `off`. "The effects are too loud" means `light`, not lower music.

### 8. Render and deliver

```bash
python3 $SK/scripts/render.py proj video --max-seconds 540   # repeat until it prints RENDER DONE
python3 $SK/scripts/render.py proj join Final_Video.mp4
```

If your shell stops long commands, `--max-seconds` keeps finished parts, and `matte.py proj 540` does the same. Expect about 6 to 10 rendered frames a second on two cores, so a one-minute 60fps video takes 6 to 10 minutes plus the cutouts.

Before sending, make a contact sheet of the finished file and look at it once more:

```bash
ffmpeg -v error -y -i Final_Video.mp4 -vf "fps=1,scale=300:-2,tile=8x8" -frames:v 1 check.jpg
```

Send the MP4 with a short note: length, what was cut, theme, and the exact words, prices and names the user should confirm.

## When the user asks for changes

Edit `scenes.js` or `project.json`, preview that moment, then redo only that part and join again:

```bash
python3 $SK/scripts/render.py proj video --only 38-41      # source seconds
```

- Changed wording or position: `--only` for that scene, then `join`.
- Changed voice: run `audio.py` and `join`. Changed look or depth: from `prepare.py` again, then `depth.py`, `meta`, `matte.py`, `video`.
- Changed music or volume: run `audio.py` and `join`. No rendering.
- Changed theme: run `video` without `--only`.
- Changed cuts: run from `prepare.py` again, then `meta` and `matte.py`. Old cutouts are cleared by themselves.

The user may give times from the finished video. `render.py proj meta` prints both source and output times, so convert them.

If something fails or looks wrong, read `references/troubleshooting.md`.
