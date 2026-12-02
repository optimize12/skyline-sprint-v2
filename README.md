# Skyline Sprint — v2 (fresh independent build)

Single-file Three.js endless runner built from the same brief as the original Skyline Sprint,
but with zero code reuse — new scene, new spawner, new audio, new HUD. Benchmark artifact.

## Controls
- Desktop: ←/→ or A/D lanes · Space start · P/Esc pause (Space resumes) · R restart · M mute
- Touch: swipe (or tap a side) for lanes · tap start · ⏸ button · tap anywhere to retry

## Notes
- Robust, energy rings +10 to score; best saved per localStorage key `skylinesprint.v2.best`
- QA hooks: `window.__sprint` (read-only getters, deterministic ring/barrier spawners, runway probe)
