# Scene language

`scenes.js` is plain JavaScript that runs in a page. Coordinates are pixels of the output (1080x1920 or 1920x1080). **Every time is in source seconds**, the times that `transcribe.py` prints.

Contents: scenes, which layout for which sentence, text, areas, building blocks, props, custom drawing, sizes that work.

## Scenes

```js
scene(start, type, {side, transition, zoom}, p => { ...content... })
```

A scene lasts until the next one starts. Start it about 0.1s before its first word.

| type | what you see | text goes |
|---|---|---|
| `video` | the footage, with a dark gradient on the text side | in front |
| `behind` | footage, text between the background and the speaker | behind the head |
| `hero` | speaker cut out on a glowing theme background | behind the head |
| `light` | bright graphic scene | free |
| `dark` | dark graphic scene | free |

`side` is where the **text** sits. Landscape: `left` or `right` (the speaker moves to the other side by himself). Vertical: `top` or `bottom`. In vertical, use `top` with `behind` and `hero`, and `bottom` with `video`. Switch sides between neighbouring landscape scenes for rhythm. If the speaker points somewhere, put the text there.

More scene options: `transition`, `enter` (entrance for all big words of the scene), `bg` for graphic scenes (`grid`, `bokeh`), `clean:true` for footage without any dark gradient (text colour is then chosen from the measured brightness), `ink:'dark'|'light'` to decide yourself, `shade` 0 to 1.

Transitions: `cut circle left up sweep ripple leak flash diagonal ring blurzoom whip burn`. `whip` is a fast sideways motion blur, `burn` a warm film burn. Left out, they are chosen for variety, and the first speaker scene opens with a ripple.

### Hook, text-free shot, offer, swinging card

```js
hook({small:'ক্লায়েন্ট হান্টিং নিয়ে', big:'সমস্যা?'});      // first line of scenes.js when project.json has "hook":[from,to]. No times needed
// more: tail, type ('behind' in vertical, 'video' in landscape), side, zoom, size, box:0 (no selection box), and p=>{} for extras
shot(12.05, {transition:'cut', zoom:1.15});               // the speaker alone, no text
scene(6.95,'light',{},p=>{offer(p,{at:7, small:'তাহলে@7.05 আমাদের@7.42', big:'ওয়েবিনারে@7.75', detail:'ফ্রি@8.28', button:'এখনই জয়েন করুন', icon:'', buttonAt:8.75, click:9.3})});
scene(13.5,'light',{},p=>{swing(p,{at:13.55, small:'নিচে@13.88 দেওয়া@14.1', big:'ইউআরএলে@14.3', tail:'..@t', device:'laptop'})});   // device: laptop | phone | 0
```

- The hook words come from what is said in that moment. Two to four short words in `big`. Inside `p=>{}` use source seconds of the hook. To look at it, preview with `h`: `render.py proj preview h0.5 h1.8` (seconds of the finished video), and `--only h0-2` to redo it.
- `offer` cuts the speaker out, so it needs `matte.py`. Choose a moment where he stands fully inside the picture; `meta` warns when the footage cuts his head. A laptop or desk in front of him leaves a gap in the body: use `swing` there. Keep `big` to one short word per line, `|` starts a second line.
- `swing` in vertical leaves room for a `button` at y=1440.

### B-roll, shot sizes, cards with one lit up

```js
broll(12.4,'desk',{side:'left', from:1.5, transition:'whip'},p=>{stack(p,p.area,{small:'রাত@12.5 জেগে@12.8', big:'কাজ@13.1'})});   // full screen clip, voice goes on. Without p=>{} there is no text and no shade
laptop(p,1000,300,760,12.4,{clip:'dashboard'});  phonevideo(p,760,300,1150,12.4,{clip:'chat'});  clip(p,'desk',x,y,w,h,{from,r,at});   // a clip inside a device or any box
scene(3.2,'video',{size:'close', side:'right', transition:'cut'},p=>{...});      // wide | medium | close
bento(p,110,260,1700,640,[['megaphone','ডিজিটাল|মার্কেটিং@19.9','',19.4],['palette','ডিজাইন@21.7','',21.4],['graduation-cap','শিখলেন@22.1','',21.9,1]]);   // [icon or number, title, small line or '', time, 1 = the one that lights up]
bignum(p,810,250,1000,580,{at:15.4, num:75, suf:'%', label:'ছাড়@15.9', icon:'tag'});     // num can be a word: 'হাজার হাজার'. from, pre, dur, size
stairs(p,110,130,1700,790,[['২০২৪@3.1','শুরু@3.3',3.1],['','শেখা@4.2',4.2],['আজ@5.0','আয়@5.3',5.0]]);   // the last step lights up
rowlist(p,110,190,1010,660,[['স্কিল@34.4','আছে@35.1',33.9,0,'check'],['ক্লায়েন্ট@36.2','নেই@36.6',36.1,1,'x']],{head:'আপনার@33.6 অবস্থা@33.8'});
```

- The clip name is the file name without its ending; `clips.py` prints it. `speed:.6` slows a short clip, `meta` warns when one would freeze. `"clips":{"screen.mp4":{"match":0}}` in `project.json` keeps the exact colours of a screen recording; `start` and `len` pick a part.
- Put text on the empty side of the clip (`side`, or your own `{x,y,w}`), never over a bright screen or a face.
- Light up one card only. In vertical, `bento` makes two columns; give it about y=430, h=900.
- The last word needs at least 0.4s on screen. When silence was cut right after it, start the next scene a little later.

### Light and mood around the speaker

These go into the scene options of `video`, `behind` and `hero` scenes, and need `matte.py`:

```js
scene(9.7, 'video', {side:'left', aura:'alt', auraAt:10.2}, p => ...)   // glowing outline. true = theme colour, or 'alt' 'red' 'white'
scene(42, 'behind', {mood:'red', moodAt:42.6}, p => ...)                // background: red | mono | dark | theme | alt. The speaker keeps natural colour
scene(55, 'video', {silhouette:'alt', silAt:55.2, silEnd:56.8, aura:'alt'}, p => ...)  // solid colour figure that turns back into the person
```

## Which layout for which sentence

| The sentence... | Layout |
|---|---|
| makes a statement, hook | `behind` or `video` + `stack` |
| repeats or stresses one word | `stack` + `circle` / `underline` / `selectbox` |
| denies something ("মুখস্থ না") | `strike`, red |
| lists 2-3 things | `focus` (camera walks from card to card, then shows all) |
| A + B gives C | `focus` with `result` |
| lists steps or excuses | `timeline`, or `notes` on a grid |
| names categories, places, features | `orbit` + `tiles` |
| compares before/after, wrong/right | `versus`, or `focus` with x and check |
| grows, piles up, repeats daily | `pile` |
| gives a number, price, percent | `counter`, `gauge`, `flip`, `hero` |
| talks to "you", personal line | `split` with the arrow |
| offers online, webinar, course | `laptop`, `phonevideo` |
| message, reply, client answers | `phone` |
| shows a product | `card` + `sun` + `image` or `cutout` |
| names a place in Bangladesh / abroad | `bdmap` / `worldmap` |
| idea, launch, win, money, goal, wait | `prop` on a `band` |
| two choices | `road` |
| the offer itself, with a button | `offer` |
| a statement that needs a change of picture | `swing` with laptop or phone |
| a strong look, a gesture, a pause | `shot` |
| names a thing or action the user has footage of | `broll` |
| several things, one is the point | `bento` |
| one number or word is the whole message | `bignum` |
| time passing, stages, a road to today | `stairs` |
| facts about one person or offer, one is the catch | `rowlist` |
| numbered list, top 5, three mistakes | `countdown` |
| "comment this word", link in the inbox | `comment`, `endcard` |
| celebration | `confetti` |
| tells people to act | `hero` + `button` |
| problem, mistake, regret | `mood:'red'` or `'mono'`, `red neon` word |
| the speaker's key promise | `aura` |
| steps or points while he keeps talking | `panel3d` beside him |
| a short fact over footage | `glass` |
| offer, price, result | `sparkle` next to the word |

## Text

```js
text(p, p.area, [
  ['sm',  72, 'আপনি@2.86 কি@3.12'],
  ['big', 190, 'ক্লায়েন্ট@3.32 হান্টিং@3.62'],
]);
```

Each line is `[style, size, words]`. Each word appears at its `@time`. A word with no time follows 0.12s after the previous one.

- Base styles: `sm` (white, or dark on light scenes), `big` (theme gradient), `tail` (small, right aligned), `tag` (pill with a dot).
- Add to `big`: `red`, `solid` (plain white or dark), `outline`, `glow`, `mark` (highlighter block), `slant` (leaning), `d3` (thick 3D letters), `neon` (glowing sign), `alt` (second colour). Combine at most two or three: `'big alt d3'`, `'big red neon'`. `stack` takes `alt:1` and `style:'d3'`.
- Entrance with `~`: `pop rise blur drop slide flip skew zoom slam wipe letters`. Example `'big ~letters'`. Left out, it varies from scene to scene.
- Inside a word: `[Fiverr]` makes a pill, `{word}` is larger, `*word*` is red. `_` is a space that keeps two words together. English letters switch to the English font by themselves. In an English project (`"lang":"en"`) `~letters` brings Latin words in letter by letter; keep a big line to about 12 characters, because English words are long. `counter`, `gauge` and `road` show English digits and the maps accept English names (Dhaka, Sylhet, "Cox's Bazar", Bangladesh, India, Dubai, UK, USA).
- Lines wider than the area shrink to fit. `meta` reports strong shrinking: split the line instead.
- `text` and `stack` return the column. `.children[n]` is a line, for the marks below.

The signature block, sizes chosen for you:

```js
const c = stack(p, p.area, {tag:'আপনার@9.7', small:'তুমি@1 যদি@1.2', big:'ইউনিভার্সিটি@1.5', tail:'হয়ে@2 থাকো@2.2', red:0, style:'~letters'});
circle(c.children[1], 2.4);     // hand-drawn ring. Also underline(line, t), strike(line, t), selectbox(line, t)
```

`big` may hold two lines split by `|`. In `behind` scenes the camera lowers the speaker by itself to make room for the block.

Position is `p.area` (the right place for that scene type and side) or your own `{x, y, w, align, valign}`: `align` left, center, right; `valign` top, middle, bottom. In `behind` and `hero`, text goes behind the speaker. Add `front:1` to put a line in front, for example a second line low on the chest in vertical video:

```js
text(p, {x:540, y:1340, w:960, align:'center', front:1}, [['sm',68,'নিয়ে@3.95 সমস্যা@4.12'],['big',150,'ফেস@4.48 করছেন?@4.68']]);
```

`part(p, from, to)` gives a layer that exists only between two times, so one scene can carry two statements:

```js
let g = part(p, 38.1, 40.3); text(g, p.area, [...]);
g = part(p, 40.3, 99);       text(g, p.area, [...]);
```

End a part about 0.15s before the next part's first word.

## Building blocks

```js
card(p, x,y,w,h, css)              // dark rounded panel
icon(p, 'name', size, css, red)    // any Lucide icon; add position:absolute;left:..px;top:..px
pop(element, time, '', sound)      // scale-in. sound: 'pop' 'ding' 'buzz' 'tick' 'msg' or '' for none
rise(element, time)                // slides up
strike(lineElement, time)          // red line through it
```

Icon names are the Lucide set. Check one with `grep -o '"calendar-check"' assets/engine/icons.js`.

## Props

```js
// story layouts
focus(p, [['leaf','অর্গানিক@6.2',6.1,'check'],['tree','জঙ্গল@7.1',7.0,'x']], {all:7.9, result:{at:8.2, lines:[['big',120,'জংলি@8.3 মধু@8.6']]}})
timeline(p, x,y,w, [['এবং@15 {গিয়েছি}@15.3',15],['মধু@17|ছাঁকছি@17.4',17,'filter',1]])   // icon and 1 make the last one bigger
notes(p, x,y,w, [['notebook-pen','খাতা-কলম@12.3',12.2], ...])          // with {bg:'grid'}
const a = split(p, 2.8, {arrow:3.4}); stack(p, a, {...})                // framed speaker over a dark half
pile(p, x,y,w,h, [1,2,3,4], 'box', 18.4, {label:'কত@18.6'})             // box trophy x coin person star
versus(p, x,y,w,h, ['আগে@1','frown',['..@1.3']], ['এখন@2','smile',['..@2.3']], 1)
viewfinder(p, x,y,w,h, 3.1)   arrow(p, x0,y0,x1,y1, 3.2)   confetti(p, 16)
// the speaker or a picture inside graphics
orbit(p, x,y,size, 9)                       // circle with rings and orbiting dots
laptop(p, x,y,w, 20.5, {live:1})            // LIVE badge only if the speaker says it is live
phonevideo(p, x,y,h, 25)
cutout(p, x,y,w,h, 27.2)                    // speaker without background, put it after card() and sun(). Makes the scene need matte.py
sun(p, cx,cy,r, 27.3)                       // glowing disc behind a cutout or product
image(p, 'jar.png', x,y,w, 40)              // from proj/images/
// glass, 3D panel, glint
glass(p, x,y,w,h, 7.1)                      // frosted card over footage, then text(p, {x,y,w,front:1}, ...) on top
panel3d(p, x,y,w,h, {title:'ধাপ@1 ১@1.2', at:1, items:[['check','words@t',t],['x','words@t',t,1]], right:0})  // right:1 when it stands on the right side
sparkle(p, cx,cy,size, 10.6)
// numbers and maps
counter(p, p.area, 0,125000, 48, {pre:'৳', size:230})   gauge(p, x,y,size, 94, 48.5, 'ছাড়')
bdmap(p, x,y,h, [['সিলেট',12.9],[[90.4,23.8],13.2,'আমাদের অফিস']])       // 23 cities known by name, or [longitude,latitude]
worldmap(p, x,y,w, [['আমেরিকা',43]], {from:'বাংলাদেশ'})
gtext(p, 1130,340, 1.95, [['sm',74,'Hello@1.98'],['big',120,'আসসালামু@2.76 আলাইকুম@3.08']])   // glass card with centred text: y, height, time. {x,w} optional
// animated props: bulb rocket clipboard cash trophy gift target bell hourglass megaphone calendar box coin, or tile:<any icon>
band(p, y,h, 8.6);  prop(p, 'tile:notebook-pen', x,y,size, 8.6)
```

The first set of props works too:

```js
inset(p, x,y,w,h, {r, at, sw, dy})                 // speaker video in a frame. r = w/2 makes a circle. sw = crop width in source pixels
cards(p, x,y,w,h,gap, [['store','words@t',time,1], ...])       // stacked list, last value 1 = red
tiles(p, x,y,w,h,gap, [['video','top@t','bottom@t',time], ...], 1)  // side by side, final 1 adds + between
button(p, x,y,w,h, 'Book Now','calendar-check', showTime, clickTime)  // clickTime adds a cursor that presses it
cursor(p, x,y, time)
phone(p, x,y,h, {at, sent, typing, reply, icon})   // chat: message goes out, dots, reply comes
rows(p, x,y,w,h, 'copy','send', time, .3, 9)       // window whose list keeps filling
steps(p, x0,x1,y,size, ['search','send',...], time, duration)  // roadmap line
crowd(p, x,y, cols,rows,size, time, redTime)       // many people, some turn red
flip(p, x,y,w,h, '৳২৯৯','৳৫,০০০', showTime, flipTime)  // value changes
numeral(p, '১', x,y,size, time, 1)                 // giant outlined number
clock(p, x,y,size, time, spinSeconds, turns)
road(p, x,y,height, time, chooseTime)              // road splits in two, optional choice of the right one
globe(p, x,y,radius, time, arcsTime)               // arcs from Bangladesh to client countries
bars(p, x,y,w,h, [2,3,5], time)                    // only with figures the speaker gives
```

## Custom drawing

`E(parent, className, css, html)` adds any element or SVG. `tick(t => ...)` runs on every frame with **output** seconds. Convert with `T(sourceTime)`, and ease with `P(t, start, duration)` (0 to 1), `out()`, `io()`, `bk()` (overshoot).

```js
const car = E(p,'a','left:430px;top:560px;width:1100px', '<svg viewBox="0 0 1000 300">...</svg>');
tick(t => { const q = out(P(t, T(2.0), 1)); car.style.transform = `translateX(${(1-q)*-1500}px)`; });
```

Everything must be computed from `t`. CSS animations, `setTimeout`, `Date` and `Math.random` break it, because frames are rendered separately and out of order. Use theme colours through the variables `--a1` (light), `--a2`, `--a3`, `--a4` (deep), `--mid`, `--dk` (dark), `--lt` (pale) so all themes work. Draw original things, not logos or known characters.

## Sizes that work

| | vertical 1080x1920 | landscape 1920x1080 |
|---|---|---|
| `sm` | 68-80 | 66-84 |
| `big`, one or two words | 170-240 | 150-220 |
| `big`, a price or percent | 260-380 | 300-400 |
| graphic scene heading | `p.area`, content from y=520 | text left, visual from x=900 |
| keep clear | below y=1650 (Reels buttons) | 100px at the sides |

A graphic scene looks finished when about two thirds of the frame is used.
