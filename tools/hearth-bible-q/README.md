# Hearth hard Bible question slideshows (eden)

Account: Metricool brand "eden" (blogId 7681463) — Instagram ede.nnico + TikTok ede.nnico.
App promoted: **Hearth** (pixel-art Bible app that locks scrolling apps until you read). NOT Bible Meet.
Approved by the user 2026-12-14 ("these are actually sick. keep this style"). First post: Eutychus, Acts 20:9
(`slides/hearth-bible-q-eutychus/`). Look at `sample/` (2 Kings 13:21) before every post — match it.

## The format (4 slides, scrapbook collage, never change it)
1. Yellow sticky note: "if you can't answer this question, you shouldn't be on your phone" + funny reaction polaroid (`hook`).
2. White note with the HARD question + "(answer on the next slide)" + 2 reaction polaroids (`q1` someone trying to
   remember / faking it, `q2` a friend who clearly doesn't know).
3. The Hearth reader (`reader.py`, real KJV from `assets/kjv.json`) showing the chapter with the answer verse
   highlighted, red reference, one short answer line, and a reaction polaroid (`after`: shocked / smug / amazed).
4. Hearth lock screen + "i can't open TikTok until i read a chapter now" + "Hearth on the App Store".

## Questions (user rule: uncommon AND hard, and clearly Christian/biblical)
- ALWAYS start the question with "In the Bible," and name who the person is ("the prophet Elisha", "King Herod", "the apostle Paul") so anyone scrolling instantly knows it's a Bible question (user rule 2026-12-17). Slide 1 note says "this Bible question".
- Never the famous ones (Noah's ark, David & Goliath, Jonah swallowed, Adam & Eve, John 3:16, Ten Commandments, etc.).
- Strange, surprising, specific stories most Christians have never noticed. Answer must be in ONE verse (or 2 adjacent).
- `questions.json` is the bank. Skip any already in `slides/used.txt` ("eden HEARTH-BIBLE-Q" lines). When the bank
  runs low, write new ones in the same spirit and add them; ALWAYS check the verse text in `assets/kjv.json` really
  answers the question (print it) before using it.
- Captions on polaroids: short, lowercase, funny, relatable ("me pretending i know", "my friend who skipped 2 Kings").
  Never mean, never mocking God or the Bible — the joke is on us for scrolling instead of reading.

## Steps
```
pip install --break-system-packages pillow numpy
# stickers live on the Mac: stage /Users/sage/Arrows sticker/Asset {2,8,14,23,26,31,38}.png
export STICKERS=/mnt/user-data/uploads/sage          # folder that contains "Arrows sticker/"
export HF_KEY_FILE=<staged .hf_key>                   # never print/log/commit it
python3 genmeme.py spec.json OUT                      # 4 reaction photos (hook q1 q2 after)
python3 genmeme.py spec.json OUT q2                   # redo one
python3 collage.py spec.json OUT                      # OUT/c1..c4.jpg + OUT/contact.jpg
```
spec.json = question, book, chapter, verses[], ref, answer (short!), captions{}, photos{} (see `sample/spec.json`).
Optional "lead" (px above the highlighted verse, default 180).

LOOK at every reaction photo: real-looking person, funny clear expression, no warped hands/faces, no text, no phone
screens showing apps. Redo bad ones. LOOK at contact.jpg + each slide: nothing cut off, polaroid not covering the
highlighted verse, answer line on one or two lines.

## Gen Z voice (user rule 2026-12-17: "use gen z heading")
Headings sound like a Gen Z Christian posting, not a pastor: lowercase, short, slang used naturally (fr, no bc, be so fr, lowkey, ngl, bestie, 💀/😭 in titles only), never cringe-forced, never mocking God or the Bible. Always still clearly a Bible question.
- spec "hook_note" (slide 1 sticky note), rotate/vary, e.g.:
  "if u can't answer this Bible question put the phone down fr", "be so fr… can you answer this Bible question?",
  "no bc if you get this Bible question wrong you're done scrolling", "ngl most christians can't answer this one",
  "answer this Bible question or log off bestie"
- question (slide 2): still starts "In the Bible," but casual, e.g. "In the Bible, what happened to the kids who roasted the prophet Elisha for being bald?"
- answer line (slide 3): short + reactive, e.g. "two bears came out the woods 💀" → keep emojis OUT of slide text (fonts can't draw them): "two bears came out the woods. no warning."
- polaroid captions: "me at 2am 'one more vid'", "me acting like i read 2 Kings", "the friend who only knows Psalm 23"
- TikTok title: "God sent 2 bears after kids for roasting a prophet 💀", "this king got ate by worms for one sentence 😭", "bro pointed at a prophet and his hand dried up"
