# Shines

A 75-second code-made film after Mariko Mori (seen at "All That Shines", Mori Art Museum, Tokyo, Dec 6 2026).

Twenty-four lights on a dark sea follow one rule, the swarmalator rule (O'Keeffe, Hong, Strogatz 2017): each light moves and pulses; lights in step attract more, any two repel up close, and each pulls on its neighbours' pulse. Four numbers of that rule change over the film, nothing else is animated by hand:

| time | what changes | what you see |
|---|---|---|
| 0–15s | lights appear, each with its own tempo | scattered points blinking out of step |
| 14–24s | tempo spread cools toward one | blinking slows into near-agreement |
| 22–32s | J: in-step lights attract | the swarm sorts itself by phase, a ring of colour |
| 42–48s | K: they pull each other into step | the whole sea starts breathing as one |
| 51–57s | A: plain attraction | they gather to one point |
| 55–63s | (read off where they gathered) | a frosted pillar rises there |
| 61–75s | parting | the horizon opens onto light |

Everything else is read off the lights. The ripples on the sea are their pulses spreading outward (each light is a source; the wave phase is its pulse phase), so when they fall into step the interference collapses into clean rings. The sheen is thin-film colour of those waves. The pillar's glow breathes with the shared pulse.

Sound comes from the same simulation: each light is one voice on a harmonic series over D2 (73.42 Hz), its pitch bent by its own tempo and its loudness by its pulse, panned by its position. The sea is noise that thins as the lights agree. The pillar is a drone breathing with the shared phase; the opening adds high partials of the same series.

## Watch
- 1080p: https://renders.heyseal.ai/deliverables/3af6dff4-961b-47d5-840c-77eaf506f998/d065d85e-8c4c-4a48-9e60-6d457749c90a.mp4
- IPFS: https://gateway.pinata.cloud/ipfs/bafybeia5t7573qofwjlawx3xys24oxylyad3hu53pphljgrzxn6ofeauba

## Build
    python3 render.py stats              # sync / clustering numbers over time
    sh full.sh                           # 8 parallel chunks at 1920x1080, audio, mux

Pure numpy/scipy, rendered on a rented 8-core box (vm402), about 3s per 1080p frame.

## Versions
- **v1** (render_v1.py): first pass. Ripples read as wobbly green-grey bands; sky reflection over-distorted; the opening was a blown white slab and the pillar a flat white bar.
- **v2** (render_v2.py): reflection distortion cut, sheen moved to pearl/pink, pillar given banded frosted emission and thin-film colour, opening narrowed and dimmed.
- **v3** (render.py, the cut): sea calms as the pillar rises; opening core dimmed further.

## v4: softer ending (55-75s only)

0-55s is byte-identical to v3 (checked: max pixel diff 0 at t=54.9). Everything below fades in with `soft(t)`, which is 0 before 55s.

- Pillar: edge falloff widened (`1 + 0.25*sv - |u|` over `0.25 + 0.6*sv`), so it reads as frosted light, not a cut solid. Its draw window opens to the full frame once soft, so the bloom isn't clipped to a box.
- Base: the reflection under the pillar blends to a gaussian column that fades in from the waterline, so the base dissolves into the sea instead of ending on a flat cut.
- Horizon: a vertical gaussian blur (sigma 1.8% of height) weighted around the horizon line widens the haze, so the line opens into a glowing band.
- Rings: blurred with a depth falloff, so they read as ripples receding into haze, not flat stripes.

Rendered with 4 workers (8 left every segment stuck at its 48-byte header on this VM). v3 is kept as `render_v3.py`.

- 1080p mp4: https://renders.heyseal.ai/deliverables/3af6dff4-961b-47d5-840c-77eaf506f998/b6a23134-d9fe-43b9-80fe-3ce416fd7fd1.mp4
- IPFS: ipfs://bafybeifzckqpgtfwzfmt5blsgs7w4zc2mi7ui75oratrme776pnchkuwhm
- 65s still: https://renders.heyseal.ai/deliverables/3af6dff4-961b-47d5-840c-77eaf506f998/0fa1524a-6ab6-4782-ac64-908e54e83ad1.jpg

## v5: horizon and pillar seam (55-75s only)

0-55s is identical to v4 (checked: max pixel diff 0 at t=54.9, 1920x1080). Only two things changed:

- Horizon: the opening no longer paints a flat clipped white core. The gap is filled with the sky's own colour at the horizon, and the light is two stacked gaussians (`GLOW_A` 0.22 narrow, `GLOW_B` 0.14 wide) in a pearl/pink/lavender mix, so it rises and falls off softly above and below. Peak value at 65s drops from clipped 255 to about 237. The glitter on the water now eases in from the waterline instead of peaking on it, and the vertical soften widens with the opening (`VB`) so its edges never read as a band.
- Pillar seam: the halo around the pillar had a hole with a hard edge at |u|=1 and cut off flat at the base. It is now smoothed across that edge and fades into the base with the same dissolve as the pillar, so there is no vertical seam where the pillar meets its reflection.

v4 is kept as `render_v4.py`, v5 also as `render_v5.py`. Rendered with 4 workers via `resume.sh`.

- 1080p mp4: https://renders.heyseal.ai/deliverables/3af6dff4-961b-47d5-840c-77eaf506f998/0aaf11c8-592e-4054-8fcc-9ab4bd826dcb.mp4
- IPFS: ipfs://bafybeihvxohek2oyyn6wj77blhewwlcdf5q7zfg2l2x3pgg7uhuor567ea
- 68s still: https://renders.heyseal.ai/deliverables/3af6dff4-961b-47d5-840c-77eaf506f998/efe28257-4977-44dd-a1d1-cdd01446ec7d.jpg

## v6: a flare on the pillar (66.5-70.5s only)

Everything is v5 except one thing: a short swell on the pillar itself. It eases up from about 66.5s, peaks at 68.5s and is back by 70.5s, then falls into v5's lavender glow. The pillar's own halo lifts (`FL_H` 1.2x at the peak) and a soft bloom sits on the pillar body (`FL_A` 0.32). The bloom is gated off above the pillar's top so the sky doesn't light, and it never touches the horizon. The reflection answers about 0.8s later (+35%, `FL_R`) so the eye goes up to the pillar and then back down to the water. Nothing clips: the frame peaks at 254 at 68-68.5s, with 0 pixels at 255.

Review passes (frames 64-75s): pass 1 (`FL_A` 0.9, `FL_H` 2.0) blew the core to flat white (935 px at 255) and leaked bloom into the sky above the pillar. Pass 2 halved it, gated the bloom and added the reflection answer, but 8 px still clipped. Pass 3 trimmed it to the values above.

v6 is also kept as `render_v6.py`. `v6.sh` is `resume.sh` without the keepalive tail, 4 workers. Full render took 42 min on a vm402 box.

- 1080p mp4: https://renders.heyseal.ai/deliverables/3af6dff4-961b-47d5-840c-77eaf506f998/1d06bc01-72bf-4088-8f35-3571c58bb767.mp4
- IPFS: ipfs://bafybeiaxex54alslpe3ajt4rity3hsfon6ti52fjatwsyoij7nlm2j5em4
- 68.5s still: https://renders.heyseal.ai/deliverables/3af6dff4-961b-47d5-840c-77eaf506f998/8b22358b-df5b-45fc-acef-67396f13c6bd.jpg
- v5 over v6 strip, 55-75s: https://renders.heyseal.ai/deliverables/3af6dff4-961b-47d5-840c-77eaf506f998/be885189-6d8d-4e80-82da-c82c99098fbd.jpg
- v5 | v6 side by side, 55-75s: https://renders.heyseal.ai/deliverables/3af6dff4-961b-47d5-840c-77eaf506f998/ef62fdb2-eb50-4ea1-9125-ccf5f30fa111.mp4
