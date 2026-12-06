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
