# The seven steps before an edit

Goal: after the answers you can picture the whole video, and nothing has to be redone because of a guess.

## How to ask

1. **Look first, ask second.** Set up, transcribe, look at frames. Then the questions can name real things: real sentences as hook choices, the parts you would cut, the word people could comment.
2. **One step at a time**, seven steps, up to four questions in each. If a tool for asking with buttons is available, use it, one call per step with the step in the title ("ধাপ ৩/৭: স্টাইল আর রং"). Such tools usually take four choices: give the three that suit this video best and "আপনি ঠিক করুন", and write the remaining names in the question text so the user can type one. Without such a tool, send the step as a short numbered list and let him answer like "১ক ২গ".
3. **"আপনি ঠিক করুন" is always a choice**, in the user's language. It means you decide from the video. If he says it for a whole step or for everything, stop asking about that.
4. **Never ask what is already known.** Leave out questions that the request, an earlier answer or the video itself settles ("blue theme, glass effect" answers two). A step with nothing left is skipped. Keep the step numbers honest: say "ধাপ ৪/৭" even if step 3 was skipped.
5. **Skip all steps** when he says to make it directly ("সোজা বানাও", "খুব ফাস্ট", "সব আপনি ঠিক করুন"), for a change to a video that is already made, or when nobody can answer. Then use the defaults in the last column and say which you used.
6. A choice that cannot be done with this footage (close shots below 1080p, lens blur with a microphone in front) is not offered, or is offered with that limit in a few words.

## The steps

**ধাপ ১/৭: ভিডিওর উদ্দেশ্য**

| Question | Choices | Sets | Default |
|---|---|---|---|
| ভিডিওটা কীসের জন্য? | রিল, বিজ্ঞাপন, কোর্স বা শেখানো, পার্সোনাল ব্র্যান্ড | reel and ad: `"pace":"fast"`, hook; lesson: normal pace, no hook | from the talk |
| কারা দেখবে? | free text, or two or three guesses from the talk | choice of words, examples and pictures | from the talk |
| দেখার পর দর্শক কী করবে? | কমেন্ট, মেসেজ, কেনা বা বুকিং, ফলো | last scene (step 7) | what the speaker says |

**ধাপ ২/৭: সাইজ আর কাটছাঁট**

| Question | Choices | Sets | Default |
|---|---|---|---|
| কোন সাইজ? | খাড়া 9:16, আড়াআড়ি 16:9 | `width`, `height` | as filmed |
| কত লম্বা হবে? | পুরোটা, ৬০ সেকেন্ড, ৩০ সেকেন্ড | `drops`, `start`, `end`: keep the strongest complete sentences in their order | everything, silences cut |
| কোনো অংশ বাদ যাবে? | name the parts you noticed (retake, side remark) with a few of their words | `drops` | only retakes |
| শুরুতে ৩ সেকেন্ডের হুক? কোন কথা দিয়ে? | two real sentences from the talk, "হুক লাগবে না" | `hook` | yes for reel and ad |

**ধাপ ৩/৭: স্টাইল আর রং**

| Question | Choices | Sets | Default |
|---|---|---|---|
| কেমন স্টাইল? | see "Styles" below | see below | প্রিমিয়াম ও পরিষ্কার |
| কোন থিম? | ব্লু, লাইম, গ্রিন, ইয়েলো, অরেঞ্জ, পার্পল, ক্রিম | `theme` | `blue` |
| দ্বিতীয় রং? | two that suit the theme, "এক রঙেই" | `theme2` | yellow with blue |
| গ্লাস ইফেক্ট? | সব কার্ডে, কিছু জায়গায়, না | all: speaker scenes use `gtext`, graphic scenes `glass`; some: three or four scenes; no: plain text and cards | কিছু জায়গায় |

**ধাপ ৪/৭: ফন্ট আর লেখা**

| Question | Choices | Sets | Default |
|---|---|---|---|
| বাংলা ফন্ট? | Hind Siliguri, Anek Bangla, Baloo Da 2 (more: Noto Sans, Noto Serif, Tiro Bangla, Galada, Mina, Atma, নিজের ফাইল) | `font`, `font_files` | Hind Siliguri |
| ইংরেজি ফন্ট? | Outfit, Poppins, Montserrat | `font_en` | Outfit |
| কতটা লেখা থাকবে? | শুধু মূল শব্দ, প্রায় সব কথা | key words: one line and one big word; nearly all: the whole sentence, split over the scene with `part` | মূল শব্দ |
| মাথার পেছনে বড় লেখা আর ভাসমান লেখা? | দুটোই, শুধু একটা, না | `behind` scenes, `wall` | দুটোই, অল্প |

**ধাপ ৫/৭: দৃশ্য আর B-roll**

| Question | Choices | Sets | Default |
|---|---|---|---|
| B-roll লাগবে? | আমি ক্লিপ দেব, লাগবে না | wait for the clips, then `clips.py`. Say which sentences need a clip and what it should show | না |
| অ্যানিমেশন কতটা? | বেশি, মাঝামাঝি, কম | graphic scenes about 65, 45 or 25 percent of the time | মাঝামাঝি |
| গল্প বলা বস্তু থাকবে? | হ্যাঁ, অল্প, না. Name two that fit this talk ("চ্যালেঞ্জের দরজা খোলা") | `references/story.md` | অল্প |
| লোগো, প্রোডাক্টের ছবি বা স্ক্রিনশট আছে? | এখন দিচ্ছি, নেই | `proj/images/` | নেই |

**ধাপ ৬/৭: শব্দ আর ছবির মান**

| Question | Choices | Sets | Default |
|---|---|---|---|
| সাউন্ড ইফেক্ট? | হালকা, মাঝারি, জোরালো, বন্ধ | `sfx`: light, medium, strong, off | মাঝারি |
| মিউজিক? | খুব হালকা, একটু বেশি, বন্ধ | default, `"music_db": -27`, `"music": "off"` | খুব হালকা |
| ভয়েস? | স্টুডিওর মতো, স্বাভাবিক, যেমন আছে | `voice`: studio, natural, off | স্টুডিওর মতো |
| ছবির লুক? | দামি ক্যামেরার মতো, পেছন ঝাপসাসহ, যেমন আছে | `look` pro; plus `"depth": true`; `"grade": "null"` | দামি ক্যামেরার মতো |

**ধাপ ৭/৭: শেষ দৃশ্য**

| Question | Choices | Sets | Default |
|---|---|---|---|
| শেষে কী থাকবে? | কমেন্ট করুন, বাটন, অফার কার্ড, কিছু না | `comment` or `endcard`, `button`, `offer` | what the speaker says |
| কোন শব্দ কমেন্ট করবে, ইনবক্সে কী যাবে? | only if "কমেন্ট করুন". Two words from the talk, or his own | `word`, `reward` | ask, never guess |
| নাম, দাম, তারিখ, ফোন নম্বর? | list what you heard and let him correct the spelling | text on screen | as heard, listed at the end |
| আর কোনো বিশেষ কথা বা রেফারেন্স ভিডিও? | free text | everything above | none |

"কমেন্ট করুন" adds words the speaker did not say, unless he says them. Mention that, and that he has to send the promised thing himself.

## Styles

| Name | How to build it |
|---|---|
| প্রিমিয়াম ও পরিষ্কার | normal pace, few words, `glass`, `wall`, transitions circle, left, blurzoom, one accent colour |
| দ্রুত ও এনার্জেটিক | `"pace":"fast"`, `"shots":"auto"`, `"camera":"strong"`, slam and skew entrances, whip and flash, more story objects |
| সিনেমাটিক | `look` cinematic, `depth` if the footage allows, wide and close shots, leak and burn once, long calm shots, little text |
| সিম্পল | speaker about 75 percent, key words only, cuts, `"camera":"soft"`, no moods or aura, `sfx` light |

## After step 7

1. Write the answers to `proj/brief.md`, one line each, with "(আমি ঠিক করেছি)" behind what you chose yourself. Read it again before directing, and after a long break.
2. Send that summary in a few lines. Do not wait for a second yes here: the storyboard is the place to say yes or no.
3. Direct the scenes, check them, send the storyboard pictures of **every** scene and wait.
4. "ঠিক আছে" means: finish everything without another question. Sound, full render, last check, deliver. "৩: ..." means: change that scene, send that page again, wait again.
