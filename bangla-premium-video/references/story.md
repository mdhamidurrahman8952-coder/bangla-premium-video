# Story objects, comment ending, countdown, camera, floating words, matching sounds

## Story objects

A small drawn scene that acts out the sentence. Every one of them *does* something at the moment the word is spoken. Working code for all: `assets/examples/story-tour.js`. Times are source seconds, `x,y` is the top left corner.

| The sentence says | Object |
|---|---|
| closed, stopped, over, lost the business / opened again | `shop` |
| not found, rejected, fake, no reply / approved, done | `stamp`, or `paper` with a stamp |
| report, proposal, CV, rule, proof, "look closely" | `paper` (with `search`) |
| news, rumour, everyone is talking | `news` |
| hard work, step by step to the top, record, goal reached | `peak` |
| many people, customers, share of people / they leave | `people` |
| blocked, secret, do not know how / solved, access | `lock` |
| which matters more, this against that | `balance` |
| energy, time, money runs out / fills up | `battery` |
| chance, choice, new road, entry | `door` (two doors for a choice) |

```js
shop(p,x,y,w,{at:1.1, close:1.8, name:'আমার দোকান'});        // shutter falls, sign turns. open:4.0 instead of close lifts it. sign:['খোলা','বন্ধ']
stamp(p,x,y,w,'পাওয়া যায়নি',19,{color:'red'});                 // red | green | theme, rot
paper(p,x,y,w,h,{at:17.6, title:'রিপোর্ট', icon:'file-text', search:[18,18.9], stamp:'পাওয়া যায়নি', stampAt:19, color:'red'});
news(p,x,y,w,h,{at:5.2, head:'প্রথম লাইন|দ্বিতীয় লাইন', name:'আজকের খবর', icon:'megaphone', stamp:'গুজব', stampAt:5.8});
peak(p,{at:7, climb:7.4, flag:8.5, x:0, w:1080, h:1350, dur:1.5});       // the line reaches the top at the latest when the flag goes up
people(p,x,y,w,{n:40, cols:20, at:15.3, dur:1.1, lit:28, leave:18.2});   // lit = how many get the colour
lock(p,x,y,size,12.2,{open:12.8});                            // without open it stays shut
balance(p,x,y,w,{at:13.6, tip:14.4, left:['clock','সময়'], right:['banknote','টাকা'], heavy:'right'});
battery(p,x,y,w,{at:10.1, from:90, to:9, dur:1.2});           // red when it runs out, green when full
door(p,x,y,h,{at:19.9, open:20.5, label:'শুরু'});
```

- Three to six in a one-minute video, never the same one twice, and one per scene. The object must show what the sentence says; if nothing fits, use another layout.
- Words on a stamp, sign or front page come from what the speaker says. Never write a real newspaper, brand or person on them, and give `battery` and `people` only figures that he says or that are plainly symbolic.
- Put the action on its word: `close`, `flag`, `stampAt`, `tip`, `open` take the time of the verb.
- Leave room: the layout check sees text, not objects. Look at the preview for text that runs into an object.

## "Comment this word" ending

A comment is typed letter by letter, sent, and flies to the inbox as a paper plane, where the promised thing lights up. It needs about 4.5 seconds.

```js
// while he says it. Give the words their own times; send = the moment of "comment", "send" or the keyword
scene(43.3,'dark',{wall:'চ্যালেঞ্জ'},p=>{comment(p,{at:43.4, small:'লিংক@43.5 পেতে@43.8', big:'কমেন্ট@44.1 করুন@44.4', word:'চ্যালেঞ্জ', reward:'জয়েন লিংক', send:45.9})});
// after the last word, over music only: project.json needs "tail" of hold + 4.6 seconds, then run prepare.py
endcard({hold:.95, wall:'চ্যালেঞ্জ'}, {small:'সিট বুক করতে', big:'কমেন্ট করুন', word:'চ্যালেঞ্জ', reward:'জয়েন লিংক'});
endcard({hold:.5, type:'light'}, p=>{text(p,p.area,[['big',190,'ধন্যবাদ@0.3']])});       // your own end card: seconds count from its start
```

- `hold` is how long the last scene stays after the speech. `word`: one short word that is easy to type. `face:1` shows the speaker as the one who comments; leave it out, because viewers write the comment.
- An `endcard` adds words the speaker did not say. Use it only when the user asks for it or agreed, and tell him which words were added. `reward` is a promise: the user must really send it.
- No like, share or platform logos: the box is neutral on purpose, so it fits every platform.

## Countdown list

```js
scene(19.2,'dark',{transition:'circle'},p=>{countdown(p,[
  ['১','ডিজিটাল|মার্কেটিং','',19.25,19.55,'megaphone'],      // number, name (| = second line), small line or '', time of the number, time of the name, icon
  ['২','ওয়েব|ডেভেলপমেন্ট','',20.25,20.55,'code'],
  ['৩','গ্রাফিক|ডিজাইন','',21.2,21.5,'palette']])});
```

The number rolls like a reel, then steps back while the name comes forward on glass; bars at the bottom show how far the list is. Works up (১, ২, ৩) and down (৫, ৪, ৩). Each item needs at least 0.9 seconds. When the speaker explains an item for longer than about 4 seconds, put a speaker scene in between and give each part of the list its own `countdown` with the items it names. Only number things he presents as a list.

## Camera on graphic scenes

Every graphic scene moves slowly for its whole length, a different way each time. This is automatic. `camera:'in'` in the scene options chooses: `in out left right up tilt push still`. `push` suits a build-up, `still` a table people must read. `"camera"` in project.json: `soft`, `normal` (default), `strong`, `off`. A stamp, a falling shutter or a flag knocks the camera by itself; `shake(time, strength)` does it for your own drawing.

## Floating words behind the scene

```js
scene(13.7,'dark',{wall:'ফ্রিল্যান্সার'},p=>{...})                 // light, dark
scene(37.1,'behind',{side:'left', wall:'ভাবুন'},p=>{...})      // behind and hero: the words pass behind the speaker (needs matte.py)
wall:{text:'প্রমাণ', k:1.3, rows:7, speed:1}                    // k = strength 0.5 to 2
```

One short word, the subject of the sentence. In about a quarter of the graphic scenes, not in all. Leave it out behind a table, a map, a chart or small text.

## Sounds that match

`"sfx_style":"smart"` is the default. What happens on screen decides the sound:

| On screen | Sound |
|---|---|
| big word | one of 24 dry sounds: wood, knock, snap, cork, drop, key, switch, bubble, tabla and so on. At most one in 1.5 seconds, the other words stay silent |
| card or object arrives | one of 12: card, box, latch, magnet, book, marble, pop and so on. Quick rows keep one sound and climb in pitch |
| number appears, list row | a tiny tap, one of five |
| ring, underline, strike, arrow, climbing line | pencil, as long as the drawing takes |
| counter, gauge, people filling up | counting, as long as the count, then one of five "done" sounds |
| stamp / shutter / lock / door / balance | thump / metal shutter / lock click / door / weight |
| paper, notes, newspaper, calendar | paper |
| button, cursor / check / cross | one of six, mouse click / done / wrong tone |
| cash, bell, box, chat message | coin, bell, thud, message |
| scene change | one of thirteen whooshes, its peak exactly on the cut |
| `hero`, `flash` | whoosh + one of four heavy hits + low boom |

The order is mixed anew for each video, the last four sounds are never repeated, and no pool sound comes back more than three times in the first minute (one more for each further half minute). No whoosh ever sits on text. `audio.py` prints the count of every sound. For your own drawing call `sfx(time,'key',length)` with a key from `K` in `scripts/sounds.py`, for example `sfx(12.4,'paper')`.

All sounds are made in code in `scripts/soundbank.py`; `python3 soundbank.py folder` writes them as wav files to listen to. If the user dislikes one, take its name out of its pool (`TEXT`, `CARD`, `TINY`, `DONE`, `HEAVY`, `W`) in `sounds.py`; removing from `W` shifts the numbers in `FIT`, so replace it there instead of deleting. His own recordings go into `proj/sfx/` under the name of the sound they replace (`knock.wav`, `pop_a.mp3`, `whoosh_b.wav`, `writing.mp3` ...).
