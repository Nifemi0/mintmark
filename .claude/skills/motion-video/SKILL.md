---
name: motion-video
description: Make a motion-design video (ad, launch film, explainer) for Mintmark or any brand with the code-based pipeline in media/motion-kit - scenes in canvas/three.js, frame-captured to mp4, with an original synthesized score and picture-locked sound design. Use when asked for a video, ad, promo, launch film, motion graphics or animation.
---

# Motion video workflow

The kit lives in `media/motion-kit` (read its README). A finished example is `media/ad-45s` (the Mintmark ad): reuse its scenes and techniques.

## Sound comes first

Sight and sound are the only two channels; sound is half of what makes a video feel studio quality. Animating first and laying a track and generic whooshes on top is why pacing feels off.

1. **Pick and map the track before designing.** Choose the real music track first, detect its tempo and mark its accents (downbeats, hits, drops, risers). Set `FILM_BPM`/`DURATION` from the track and place every major visual arrival on a confirmed accent.
2. **Earn every SFX.** Each sound needs a visible cause on screen: audible typing when text types, a single click when a cursor lands, a real impact on a collision. If you can't point to what caused the sound, cut it. `scan.mjs` gives the frame-exact causes.
3. **Real sound packs, not synthesized audio.** Never invent sound effects or music from oscillators and noise; it sounds fake and gives the video away. `score.py`, `sfx.py` and `mix.py` are synthesized placeholders for timing only; the real pipeline is `make-music.py` -> `sfx_real.py` -> `mix_real.py`, using the CC0 sample library in `media/motion-kit/sounds/` (typing keys, ticks, clicks, pops, thuds, hits, stamps) and a real track. Add more with `fs_search.py` / `fetch_lib.py`. Use real recordings:
   - [Sonniss GDC Game Audio Bundles](https://sonniss.com/gameaudiogdc): studio-grade royalty-free WAVs (impacts, foley, cinematic hits).
   - [Pixabay Sound Effects](https://pixabay.com/sound-effects/): clean royalty-free UI clicks, typing, pops, modern motion SFX. Pixabay Music for tracks.
   - [Freesound.org](https://freesound.org/): 700k+ real recordings; filter to CC0 for commercial use with no attribution.
   Pixabay and Sonniss block automated downloads, so the user downloads those and uploads them. Freesound works through its API: ask for the user's API key with `request_credential` for host freesound.org (prefix `Token`; never ask them to paste it in chat), then `curl` without adding the header yourself. Only the compressed previews are downloadable this way; originals need OAuth2. Keep a `sounds/` folder with each file's source URL and license in `sounds/LICENSES.md`.
4. **Mix like a studio.** Music bed, then SFX with small per-hit variation (pitch ±3%, gain ±2 dB, pick from 3-5 takes so repeats don't sound robotic), then a master chain (EQ, gentle bus compression, limiter) to -14 LUFS.

## Steps

1. **Brief.** Get the subject, length, frame size, ending (usually the brand logo) and where it will be posted. If the brief names a length, don't change it without asking.
2. **Brand.** Pull colours and fonts from the product itself (for Mintmark: `public/styles.css` tokens, Space Grotesk / DM Sans / DM Mono, lime `#d8f36b`, ink `#18221c`, paper `#f8f9f7`). Recreate the real logo exactly and compare it side by side with the site's mark before rendering.
3. **Angle.** Pick one idea a viewer wouldn't predict, and use real product data on screen (catalog counts, real contract addresses, real API output). Label anything illustrative, like the fake look-alike address.
4. **Assets.** Use public-domain or own images only (Wikimedia Commons: check the license field; send a generic User-Agent and pace requests, since it rate-limits). Run them through `prep-duotone.py`.
5. **Copy the kit** to `media/<video-name>/`, set `FILM_BPM` in `film.html` and `DURATION` in `film.js`, then build scenes in beats.
6. **Build in passes, reviewing stills.** `node render.mjs --stills` plus `contact-sheet.py` after each act. Read the sheets and fix overlaps, legibility and empty frames.
7. **First full render, then review it end to end.** Extract frames at every half beat (`ffmpeg -vf fps=…`), make contact sheets, and list every timing, spacing and legibility issue. Fix them all, then render the final with `sub=2` motion blur.
8. **Sound.** Follow "Sound comes first": the track was picked before step 5. Here, map scanned cues (`scan.mjs`) and placed hits to real samples, mix, and mux with steady gain to -14 LUFS (no dynamic loudnorm). Sound changes don't need a video re-render: re-mux with `-c:v copy`.
9. **Deliver** the 1080p file plus a 720p copy (crf 26) so it previews on a phone. Keep videos out of git (`previews/` is ignored) and commit the source.

## What the user has asked for (follow these)

- **Pace:** 120 BPM with a new move every half beat felt too fast and hard to read. Default to **100 BPM**, with every line of text held long enough to read twice.
- **Music:** one **continuous** track. No drop-outs, breaks, tape-stops or near-silent gaps; sections change only by intensity. No repeating chime or arpeggio patterns.
- **Sound effects:** real recorded samples only (see above). **No swooshes or whooshes**, including noise-based swipes, tape flutter, marker scratches, paper rustle and whirs. They pile up and fight the music. Use only short clean hits: soft key clicks for typed letters, odometer ticks, pops, thuds, stamps, ring clicks, small digital blips. Keep effects under the music (0.3× RMS) and don't duck the music.
- **Look:** bold light mode, clean. No beige or sepia "artsy" look and no small eyebrow labels. Paint marker elements over images; vary image sizes (small, big, several at once).
- **Text:** never leave a frame empty or static for longer than a beat. The end card keeps gentle motion (slow push, rotating guilloche, scrolling data tape).
- **Git:** commit as Nifemi0 only, with no Claude co-author or session lines.

## Known pitfalls

- Playwright can capture one layer a frame late at cuts. `render.mjs` waits two animation frames per capture; keep that.
- Text drawn into a three.js texture reads mirrored on back faces: use `Ribbon`, which flips the back print.
- `paint()` cue keys must not include animated values, or every frame logs a new marker.
- With 2-subframe motion blur, very fast zooms show as a double image. Slow the move or accept it; 4 subframes doubles render time again.

- **Music choice:** the user picks by ear. Send 3 short candidates (CC0, ~100 BPM, 55 s+, no vocals) and wait. Measure structure with a proper energy plot (`librosa` rms with a 0.5 s window; do not sample single frames), find the drop, and place it on a major picture beat.
- **Loudness:** converge to -14 LUFS measured after the limiter; rubberband can overshoot, so export stretched audio as 32-bit float and leave 6 dB headroom.
- **Typing balance:** typing everywhere drowned the other sounds. Give headline text one tap per line (wood block) plus a light key click on every third letter; keep full per-key typing only for real typing UI (search box, terminal). Give every other visual event its own real sound: paper/card flips for documents and cards, camera shutter for photos, glass taps for dots and rows, coins for tokens, typewriter keys for ticker or printed output, chimes for verification, stamps, thuds for landings. No swooshes.
