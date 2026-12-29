# Contributing

Bangla or English, both are welcome in issues and pull requests.

**Good first contributions**

- A new layout or story object (`assets/engine/story.js`), with one example in `assets/examples/story-tour.js` and a line in `references/story.md`
- A new sound in `scripts/soundbank.py`, made in code
- Corrections to the Bangla text of the guides
- A speech model that hears Bangla, or a dialect, better
- Another language: digits, fonts and line spacing
- Reports about footage that goes wrong, with the message you saw and the size, length and frame rate of the video

**Rules**

1. Everything on screen is computed from the time `t`. No CSS animations, timers, `Date` or `Math.random`, because frames are rendered separately and out of order.
2. Use the theme variables (`--a1` to `--a4`), so all seven themes work. Check vertical and landscape.
3. Only add fonts, icons, pictures and sounds that you made or that have a free licence. Name the source in `THIRD_PARTY.md`.
4. No recordings of real people, client data or passwords in the repository, not even in examples.
5. Run `python3 tests/check.py` before you open a pull request, and add a picture or a short GIF for anything visible.
