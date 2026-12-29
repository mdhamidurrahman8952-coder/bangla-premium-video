# When something goes wrong

**Hair or cap edge looks rough, or there is a glow around the head.** Look at it with `render.py proj zoom <time>`. Cutouts are weakest with strong motion, hair the same colour as the background, or very dark footage. Ways out, in order: change that scene from `behind`/`hero` to `video`; move its start to a calmer moment; put the text at the side so it does not touch the hair. Do not darken the sky to near black behind real hair: it is the main reason a cutout looks fake.

**Text appears early or late.** The `@time` is wrong. Compare with the times in reading B. Words after a pause are the usual ones to be off. Move by 0.1 to 0.2s.

**A word's beginning or end is cut off.** The room is noisy or the voice soft. Use a lower `silence_db` (for example -40) or a higher `min_silence` (0.5).

**Hardly anything was cut.** Background noise is above the limit. Raise `silence_db` to -28.

**The speaker is off-centre, or two people are in the picture.** The camera follows the topmost head. For two people, use `side:'bottom'` in vertical, or `light`/`dark` scenes with an `inset` and a larger `sw`.

**Blurry picture.** A landscape video cropped to vertical is enlarged about 1.8 times. Use more graphic scenes with `inset`, or keep it landscape.

**`ERROR IN scenes.js`.** The message names the problem. Usual causes: an apostrophe inside a single-quoted string, a missing bracket, an unknown icon name.

**`missing f/000123.jpg`.** `prepare.py` did not finish or the cuts changed. Run it again, then `meta` and `matte.py`.

**Render or cutout stops halfway.** Run the same command again, it continues. Use `--max-seconds` below your shell's limit. If memory runs out, delete `proj/build/chunks/*.part.mp4` and set fps to 30.

**File too large to send.** `ffmpeg -i Final.mp4 -c:v libx264 -crf 23 -preset medium -c:a copy smaller.mp4`

**The recognition is useless** (noise, dialect, music in the raw file). Ask the user for an SRT or the script as text, then place the words by the times you do trust.

**English speech.** Set `"lang":"en"` and run `setup.sh en`. "English speech model missing" means that step was skipped.

**Another language (Hindi, Arabic and so on).** Give an SRT. Text styles work only for scripts that Hind Siliguri or Outfit covers.

**The glow fills a laptop or desk in front of the speaker with colour.** The cutout holds only the person. Use a `mood` instead of `aura` in that shot.

**A user's font shows boxes or wrong letters.** It is a Bijoy (ANSI) font. Ask for the Unicode version, or use a bundled font.

**Music sounds noisy or too loud.** Leave `music_db` at the default. If hiss remains, check that `"voice"` is not `off`. Strong wind on the microphone cannot be removed completely: ask the user to record it again or closer.

**Sound effects are hard to hear or too strong.** Set `"sfx"` to `strong` or `light`, then run `audio.py` and `join`. No rendering is needed. Phone speakers carry less of the low thud than headphones.

**`hook()` and `"hook"` must come together.** Either both or neither. After adding, moving or removing the hook run `prepare.py`, `meta`, `matte.py`; old cutouts are cleared automatically because frame numbers move.

**The voice rings, buzzes or sounds thin, sharp or processed.** Ringing peaks and limiter distortion are already handled, so what is left usually comes from the tone shaping. Set `"voice": "natural"`, run `audio.py` and `join`. If a word lost its s or t, compare with `"voice": "off"` at that second.

**Face too bright, sky too blue, colours too strong.** `"grade_strength": 0.6`, or `"look": "clean"`. A very mixed set (day and night takes) is measured as one average: edit those parts as separate projects.

**With `depth` the edge around hair or fingers shimmers, or an object in front is blurred.** Lower it to 0.5 or remove it, then run from `prepare.py`.

**"clip ... is not ready".** The file must be in `proj/clips/`, then run `clips.py`. Run it again after `prepare.py` only if the size or fps changed.

**B-roll looks like from another video.** Raise `match` to 0.9 for that clip, or play it inside a card or laptop instead of full screen.

**The close shot is soft.** The recording has too few pixels. Use `medium`, or record in 4K.

**The glowing outline is ragged.** The cutout is weak there. Start `auraAt` at a calm moment or drop the aura in that scene.

**Text is hard to read on bright footage.** `meta` prints the background brightness. Above about 150, keep the gradient (no `clean`), or set `shade:1`.

**Everything looks the same.** Count the layouts you used. Use the sentence table in scenes.md and change the ones that repeat.

## Licences

All bundled fonts: SIL Open Font License, texts in `assets/engine/fonts`. A font the user supplies stays under its own licence, do not pass it on. Lucide icons: ISC (bundled). Land map and Bangladesh outline: Natural Earth, public domain. Downloaded at setup and not bundled: Robust Video Matting (GPL-3.0), DPDFNet noise removal (Apache-2.0) and the sherpa-onnx speech models, see their own pages. The English one is NVIDIA Parakeet TDT 0.6B v2 (CC BY 4.0, credit NVIDIA if you redistribute it). Music and sound effects are generated in code and contain no recordings.

**The effects sound the same all the time.** Check that `"sfx_style"` is `smart` or left out, and read the list `audio.py` prints. Many equal sounds mean many equal scenes: use other layouts and story objects.
