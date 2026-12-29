# Bangla Premium Video

**An open-source agent skill that turns one raw talking video into a finished motion-graphics reel, in Bangla or English.**

[বাংলায় পড়ুন](README.bn.md) · MIT licence · Works with Claude and with other coding agents that can run code

![Story objects: a shop closes, a newspaper lands, a flag goes up, a lock opens, a scale tips, a door opens](docs/images/story-objects.png)

You give it a video of somebody talking. The agent works out what was said, asks how you want the video to look, shows you a picture of every scene, and after your OK renders the MP4: cuts, animated Bangla typography, graphics that act out the sentence, a cleaned voice, music and sound effects.

## Why this exists

Bangla is spoken by well over 200 million people, but tools for motion graphics are mostly made for Latin letters. Joined letters and vowel signs break when text is animated letter by letter, few templates offer Bangla fonts, and automatic subtitles mishear English words spoken with a Bangla accent. Teachers, freelancers and small shops who live from video either pay an editor for every reel or learn After Effects.

This project puts an editor's working method into a form that an AI agent can follow, with an engine that treats Bangla as a first-class script. It costs nothing, and everything on screen can be changed by writing a sentence.

## What it looks like

| The shutter falls on the word "closed" | A comment is typed and flies to the inbox | Countdown lists |
|---|---|---|
| ![Shop shutter](docs/images/shop.gif) | ![Comment ending](docs/images/comment-ending.gif) | ![Countdown](docs/images/countdown.gif) |

All pictures on this page are frames rendered by this repository.

## What it does

**Understands the talk**
- Bangla speech recognition with two independent models that are compared with each other; English with a third. An SRT file works too.
- Cuts silences and repeated takes. Every time in the project is a time of the original recording, so a new cut never breaks the animation.

**Asks before it works**
- Seven short steps: purpose, size, style and colour, fonts, scenes, sound, last scene. "You decide" is always one of the answers.
- A numbered storyboard with a real frame of every scene. A wrong name or price costs seconds there, and a full render later.

**Directs instead of decorating**
- Layouts are chosen from the meaning of the sentence: timeline, comparison, phone chat, laptop, charts, maps of Bangladesh and the world, countdown, offer card and more.
- Ten story objects act out what is said: shop shutter, stamp, document, newspaper, mountain and flag, people, lock, scale, battery, door.
- Text behind the speaker's head, glass cards, floating words, camera moves, b-roll.
- 17 text styles, 13 transitions, 7 colour themes, 9 Bangla fonts, vertical 9:16 and landscape 16:9.

**Sounds clean**
- Voice: noise removal, a guard for soft s and sh sounds, echo, tone, a look-ahead limiter, -14 LUFS.
- 66 sound effects and seven music moods, all synthesised in code. The action on screen chooses the sound, and the same one does not keep coming back. No recordings, so no licence questions.

## Start

### In the Claude app

1. Download this repository (Code, then Download ZIP) and unpack it. Pack the inner folder `bangla-premium-video` as a ZIP again.
2. Upload that ZIP as a skill in Claude and turn it on. Code execution and network access must be on.
3. Open a new chat, attach your video and write: `Edit this video` or `এই ভিডিওটা এডিট করে দাও`

### In Claude Code

```bash
git clone https://github.com/mdhamidurrahman8952-coder/bangla-premium-video.git
mkdir -p ~/.claude/skills
cp -r bangla-premium-video/bangla-premium-video ~/.claude/skills/
```

### With another agent, or by hand

The agent needs to run code, keep files and reach GitHub and PyPI. Tell it to read `bangla-premium-video/SKILL.md` and follow it. By hand:

```bash
SK=bangla-premium-video/scripts
bash $SK/setup.sh                          # ffmpeg, Chromium, speech and cutout models (400 to 900 MB, once)
mkdir proj && echo '{"video":"/path/raw.mp4","width":1080,"height":1920,"theme":"blue"}' > proj/project.json
python3 $SK/transcribe.py proj             # words with times
python3 $SK/prepare.py proj                # cuts, colour, head tracking
# write proj/scenes.js, see references/scenes.md
python3 $SK/render.py proj meta            # layout check
python3 $SK/matte.py proj                  # only for text behind the head
python3 $SK/render.py proj board           # storyboard
python3 $SK/audio.py proj
python3 $SK/render.py proj video
python3 $SK/render.py proj join Final.mp4
```

It needs Python 3.9 or newer, FFmpeg and about 4 GB of memory. No graphics card. On two processor cores a one-minute video takes roughly 6 to 10 minutes to render, plus the cutouts.

## A scene is one line

```js
scene(23.1, 'light', {wall:'দোকান'}, p => {
  text(p, {x:540,y:250,w:960,align:'center'}, [['sm',76,'দোকানটা@23.2'], ['big red',170,'বন্ধ@23.6 হলো@23.8']]);
  shop(p, 160,560,760, {at:23.2, close:23.8, name:'আমার দোকান'});
});
```

`word@time` puts each word on the moment it is spoken. The page is drawn by headless Chromium, one frame at a time, as a pure function of time. The same project always gives the same pictures, a stopped render continues where it was, and a correction redoes only the seconds it touches.

## How it is built

```
raw video ─ transcribe.py ─ words with times ─┐
          └ prepare.py ─ cuts, colour, tracking ┤
                                                ├ scenes.js (written by the agent) ─ render.py ─ frames ─┐
          matte.py ─ speaker cutout ────────────┘                                                        ├ MP4
          voice.py + audio.py + sounds.py ─ voice, music, effects ───────────────────────────────────────┘
```

| File | Work |
|---|---|
| [`SKILL.md`](bangla-premium-video/SKILL.md) | the working method for the agent |
| [`references/`](bangla-premium-video/references) | scene language, story objects, the seven questions, troubleshooting |
| [`assets/engine/`](bangla-premium-video/assets/engine) | the motion engine, plain JavaScript without a framework |
| [`assets/examples/`](bangla-premium-video/assets/examples) | every layout in working code |
| [`scripts/`](bangla-premium-video/scripts) | speech, cutting, colour, cutout, voice, sound, rendering |

## Honest limits

- Speech recognition makes mistakes with names, prices and dialect. Read the storyboard before you say yes.
- Cutouts are weakest with fast movement and with hair the same colour as the background.
- A voice recorded far away or in wind gets much better, but not studio perfect.
- The agent cannot hear. Sound is measured, so listen once before you publish.
- Only edit videos of people who agreed to it, and only show claims that were really made.

## Plans

- [ ] A one-command demo project with a synthetic speaker
- [ ] 4:5 size for feeds
- [ ] Videos from a voice recording alone, without a camera
- [ ] More Indic scripts, starting with Assamese, which shares the Bangla letters
- [ ] A permissively licensed replacement for the cutout model

Ideas and corrections are welcome, in Bangla or English: see [CONTRIBUTING.md](CONTRIBUTING.md).

## Licence

Code: [MIT](LICENSE). Fonts, icons and downloaded models keep their own licences, listed in [THIRD_PARTY.md](THIRD_PARTY.md). The cutout model that `setup.sh` downloads is GPL-3.0.

Made in Bangladesh by NextGen Skills, developed together with Claude. This is an independent community project, not an official product of Anthropic.
