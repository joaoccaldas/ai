# AI

GitHub Pages site with several experiences:

- **`/`** — AI-native finance presentation (Joao Caldas · FP&A Director, Nordics)
  → https://joaoccaldas.github.io/ai/
- **`/cpu-studio/`** — *CPU Studio*, a mobile-first retro educational game: build ten computers across five eras, earn credits, troubleshoot hardware and collect historic machines (offline beta, no live P2P trading).
  → https://joaoccaldas.github.io/ai/cpu-studio/
- **`/belong/`** — *Belong*, an immersive scroll-driven 3D reimagining of
  [The Belong Festival](https://thebelongfestival.com/)
  → https://joaoccaldas.github.io/ai/belong/
- **`/stencil/`** — *Stencil*, a browser tattoo try-on: place a design on your
  photo, blend it into the skin, and export. See [`stencil/README.md`](stencil/README.md).
  → https://joaoccaldas.github.io/ai/stencil/
- **`/wepartner/`** — *Wepartner*, a professional, clean and immersive redesign
  of [wepartner.se](https://www.wepartner.se) with an AI · automation · machine
  learning differentiator. See [`wepartner/README.md`](wepartner/README.md).
  → https://joaoccaldas.github.io/ai/wepartner/
- **`/greatlinq-showcase/`** — beaviesAI Spatial Studio, the Greatlinq Demo.app
  cinematic site (flagship, lantern, hybrid, and João’s About). See
  [`greatlinq-showcase/README.md`](greatlinq-showcase/README.md).
  → https://joaoccaldas.github.io/ai/greatlinq-showcase/

A golden portal in the corner of the home page links into the Belong experience.

## Belong — a luxury immersive music experience

A single continuous scroll travels the desert through a full day→night→dawn cycle,
mirroring the festival's six emotional beats:

**Imagine · Curiosity · Interesting · Playfulness · Be Yourself · Love**

- Three.js scene with custom GLSL shaders: dunes that flow toward the viewer, a
  living sky, a sun that rises/sets and gives way to a rising moon, a starfield,
  and drifting embers
- Scroll-eased camera journey with a time-of-day indicator and progress rail
- All original festival content: the five pillars, the day/night experience, the
  gathering details, packages, and how to join — Jaisalmer · 27–29 November 2026

### Tech

- Self-contained `belong/index.html` (no build step)
- [Three.js](https://threejs.org/) r160 vendored locally in `vendor/` (no CDN dependency)
- Graceful fallbacks: content stays fully readable even if WebGL is unavailable,
  and the experience honours `prefers-reduced-motion`

- **`/pointcloud-walk-005/`** — *Pointcloud Walk 005*, a mobile-first, offline-capable interactive procedural point-cloud tunnel walk (self-contained 2D projection of 3D point data). Inspired by a user-supplied visual reference; not the original scan.
  → https://joaoccaldas.github.io/ai/pointcloud-walk-005/
