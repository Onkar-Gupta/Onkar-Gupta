# GitHub profile v2: "The engineer, detected". Shared spec

Owner: Onkar Gupta, computer vision and AI engineer, job hunting. Goal: the most eye-catching profile a recruiter opens this year, and still premium: cinematic, warm, precise. One film look across every asset. Display width on GitHub is 836 px on desktop and about 330 px on a phone.

## Look
- Colours: near-black brown #110B06, card #1A120B, line #4D3923, cream text #F4D9A0, soft #E3D7C3, muted #B9A384, orange #C8792C (shapes), light orange #DE9448 (big numbers). No other hues except what is in footage. No glow, neon, emoji, purple, blue UI.
- Fonts as TTF in /home/claude/v2/fonts: s7 Sora 700, s6 Sora 600, s4 Sora 400, m4/m5 IBM Plex Mono 400/500. Never use another font.
- Sentence case, UK English, NO em dashes. Use only the words and numbers given here. Invent nothing.
- Motion: confident and smooth, eased, seamless loop, no flashing (nothing blinks faster than once a second), no bounce.
- Every card: rounded corners 14 px (at display size) with transparent outside, 1.5 px #4D3923 outline.
- Text must be readable at display size: body at least 14 px display, labels at least 12.5 px.

## Machine rules
2 CPU cores, no GPU, shared by three workers. Draw static layers once. Keep frames uint8 with OpenCV (addWeighted, LUT, remap), antialiased text with Pillow ImageFont or cairo. Encode once at the end; check stills first. Put scripts and temp files in /home/claude/v2/work/<your name>/, finished assets in /home/claude/v2/assets/. Encode animated WebP with Pillow (save_all, loop=0, method=4, quality about 60 to 70) or ffmpeg libwebp_anim. Do not touch other folders, do not use browser or remote-device tools, do not publish anything.
Look at your own work: make a contact sheet of at least 6 moments, open it with Read, and fix what looks amateur (overlaps, clipped text, weak hierarchy, jumpy loop) before you finish. Iterate at least twice.
Report back: file names, sizes in KB, pixel size, loop length, anything not met. Under 150 words.

## Source material
/home/claude/src/portfolio/media/film-a|b1|b2|c.mp4 (his own film, 1280x720, 24 fps), /home/claude/src/object-tracking-counter/docs/demo.gif (560x315, real output), /home/claude/src/ppe-compliance-detection/docs/replay (117 real monitor frames 800x450 plus replay.json), /home/claude/src/recommendation-engine/rec_engine/static/genres/*.png
/home/claude/v2/work/svgkit_source.py: my generator from v1. T(text,x,y,font,size,fill,anchor) draws text as outlines, plus width(), wrap(), and the card look. Copy what you need.
