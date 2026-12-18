# Faith quotes slideshows (river.viv) — approved 2026-12-13

Style copied from TikTok @infinite.quotes (2M+ views a post): cinematic film photos of real-looking people
small in the frame, tiny white centered text with lots of empty space, one saveable point per slide.
Promotes Bible Meet (the user's Christian friendship app) only on the LAST slide.

Approved sample: `sample/slide1.jpg … slide7.jpg`, spec in `sample/spec.json`. The user said "looks great".
LOOK at the sample before making a new post: every new post must match it.

## A post
- 6 photo slides + 1 app slide (5–7 photo slides is fine).
- Slide 1 = the hook / topic, lowercase, short ("signs your friendship is from God").
- Slides 2–5 = one point each, plain words, sincere, never preachy, never telling people what to do in a bossy way.
- Last photo slide = a soft question that leads to the app ("still praying for friends like this?").
- App slide = Bible Meet screen on a phone over the last photo, blurred and darkened, small text
  "this is where i found mine" / "Bible Meet" (or a close variation). Screens: `map` or `meeting`.
- Lowercase except God / Jesus / Him / Scripture / Bible Meet. No emojis in the slide text (the font can't draw them).

## Topics (rotate, never repeat a used one — check slides/used.txt for "faith-quotes")
Christian friendship, community, dating with faith, growing in faith together. Examples:
signs your friendship is from God · my rules as a Christian girlfriend · how to find Christian friends as an adult ·
things my Christian friends taught me · signs you're in the right community · green flags in a Christian guy ·
what a God-centered friendship looks like · how to make friends at a new church · things I stopped doing when I got closer to God ·
signs God is sending you new people · the friend who prays for you · what nobody tells you about moving and finding church friends.
Never name a specific church day.

## Photos
`python3 gen.py spec.json <photodir>` (Higgsfield platform API, Grok Imagine; HF_KEY_FILE = the staged Mac key). Redo single slides with `python3 gen.py spec.json <photodir> 3 5`. The script adds the film-photo style. (OpenAI's image API is out of credits as of 2026-12-13.)
Each "photo" prompt: WHO (friends/couple/a girl alone, faces turned away or far), WHAT they're doing (fits the slide's line),
WHERE (golden fields, hills, coast, lake, forest path, wildflower meadow, old car in a field, porch, picnic), LIGHT
(golden hour / dusk / overcast). Vary places across the post. People must look real; no close-up faces.
LOOK at every photo: reject anything with warped hands/bodies, extra people merging, text, logos, a visible face that looks AI.

## Render
`python3 make.py spec.json <photodir> <outdir>` → slide1..N.jpg + contact.jpg.
Set each slide's "y" so the text sits in EMPTY space (sky, mist, calm water), never over faces, people, or busy leaves.
LOOK at contact.jpg and each slide at full size; move "y" and re-render until every line is easy to read.

## Out of API credits (since 2026-12-17)
If gen.py says HIGGSFIELD_OUT_OF_CREDITS, make the photos with the Higgsfield connector instead:
mcp__Higgsfield__generate_image_batch, one request per photo slide (model "auto", use_case "people_lifestyle",
aspect_ratio "9:16", prompt = the slide's "photo" + gen.py's STYLE text), jobs_wait until done, curl each
result_url and save as W/p<N>.jpg (N = slide number, RGB jpg). Then continue with make.py as usual.
