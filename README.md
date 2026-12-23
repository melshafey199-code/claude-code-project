# claude-code-project

Interior design and walkthrough video for the kitchen and bathroom of two apartments, modelled in Blender to the dimensions on the floor plans.

| | Apartment A | Apartment B |
|---|---|---|
| Kitchen | off-white and light oak | cashmere beige and walnut |
| Bathroom accent wall | green glazed tile | navy tile with gold veins |
| Fittings | brushed gold | matt black |

`stills/` holds finished images. `scripts/` holds the source.

## Needed

- Python 3.13 with `bpy pillow numpy numba embreex opencv-python-headless`
- Node with Playwright, and ffmpeg
- `fonts/`: Tajawal Light, Regular, Medium and Bold (Google Fonts)
- Not in the repository: `music.mp3`, and the plans as `o/planA.jpg` and `o/planB.jpg`

## Build, from `scripts/`

1. `python keys.py` renders 5 key frames for each of the 14 shots (resumable, slow on a CPU)
2. `python swatch.py`, then `node overlay.js`, makes the material swatches and Arabic cards
3. `python warp.py A0`, once for each shot in `shots.py`, makes the moving shots
4. `python assemble.py ../video.mp4` joins everything

`scene.py` holds the rooms and colours, `shots.py` the cameras.
