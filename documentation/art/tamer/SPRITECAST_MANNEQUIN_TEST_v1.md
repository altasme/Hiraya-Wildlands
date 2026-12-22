# SpriteCast free mannequin walk test (ART, 2026-12-22, H-ART-0128, 0 credits, no keys)

**Director-approved scope:** free test only, code review first, no keys. Source: https://github.com/Sunghwan0112/spritecast (MIT). It stayed outside the repo; none of its code or models is copied here. Only our own render output is kept.

## Code review (what I read before running)
- Mannequin path (`creature.py mannequin` -> `charpipe.py render`) uses local numpy/pillow/scipy and a headless Chromium (vendored three.js, no CDN URLs in `render*.html`). No API key is read on this path (keys appear only in the paid `design`/`walk` steps, which I did not run).
- Network: only optional model downloads (a cut-out model, a face model) in code paths the free render does not use. Subprocess calls run its own scripts. No `eval`/`exec` of fetched code found. I did not audit all 14k lines; this is a path review, not a security audit.
- Run in a throwaway venv in the session scratchpad (numpy, pillow, scipy, playwright); Playwright used the pre-installed Chromium. Render took about 5 minutes in software WebGL.

## Result (spec `tamer_spec_v1.json`: woman mannequin, view above, pitch 30, cardinal facings, 8 frames)
- Output: 8 frames x 4 facings (+ idle), 1024x1024 RGBA, limbs colour-coded as pose guides. Contact sheet: `spritecast_test/spritecast_mannequin_walk_guide_v1.png`.
- **Motion quality is clearly better than my 2D study:** real arm swing opposite the legs, hip and shoulder counter-rotation, knee lift, natural foot roll; contact, down, passing and up poses all present.
- Rough foot check (east, stance frames 4-6): the lowest foot moves back 79 then 76 render-px per frame (about 4 % variation), so the stance foot is near constant speed. This is a rough single-view measure, not the engine test.
- Proportions are realistic (about 7.5 heads), the Tamer placeholder is about 4.5. A painted Tamer would need stylised proportions, so these frames are a **motion guide, not final art**. The render also faces the camera at pitch 30 with body turn; whether that matches our three-quarter top-down view is [VERIFY] by an art test.

## Usable in two ways
1. **Free, now:** use the walk as a pose reference to refine my baked-parts sheet (stride length, arm swing, bob), then re-measure foot drift. Zero credits.
2. **Paid, later (not approved):** SpriteCast draws the design over these guides with an OpenAI image model (about $0.07 per facing sheet, own key). Not our GameLabStudio credits; needs your approval and a design first.

## Open / risks
- Mannequin model licence is not stated in its repo: [VERIFY] before any shipped frame derives from it (our frames would be our own drawing, but the guide geometry is theirs).
- Third-party code is untrusted; no plan to install it in the project.
- Not done: no Godot test of these frames, no stylised proportions, no game-ready spritesheet, no painted art.
