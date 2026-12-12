# cartoon-shorts-50 — GitHub 20-part render package

Parallel Blender rendering for the 50 Rick's Clips-type cartoon shorts redo.
One film is split into 20 chunks; each chunk renders on its own
`ubuntu-latest` runner (4 vCPU / 16 GB, public repo = free minutes) and
uploads its frames as a workflow artifact (3-day retention). Assembly,
narration, captions and QC happen locally — runners only render frames.

## Repo layout (what gets uploaded)

```
.github/workflows/render20.yml   the render workflow (workflow_dispatch)
README.md                        this file
requirements.txt                 outside-Blender Python deps (pip-cached)
.gitignore
kit-code.zip                     kit code, unzipped by the workflow to kit/
stories/<film>/render_film.py    per-film render script (see contract)
stories/<film>/assets.txt        optional per-film Poly Haven list
stories/<film>/...               any other per-film inputs the script needs
```

`kit-code.zip` (488 files, 15,662,261 bytes / 14.94 MiB — rig part PNGs
dominate and barely compress) contains only code + rig parts:

- `kit/set_root.py`, `kit/scripts/polyhaven.py` (Poly Haven CC0 fetcher)
- `kit/rick-match/props_lib.py`, `fetch_assets.py`, `kit2/*.py` (paint kit)
- `kit/rick-match/tools/` (motion_check, make_ground_scuff)
- `kit/rick-match/stories/01-salted-cows/` (worked example: code, `chars/`,
  `cow3d/`, `rig/` incl. 300 rig-part PNGs + 57 JSON)
- `kit/cartoon-daily/tools/words.py`

Deliberately excluded: Poly Haven assets (221 MiB locally — fetched on the
runner, see below), the rejected substitute/painter engine, study/reference
scripts (`ricks-clips-study/`, `study_camera/`, `world/`), SFX fetcher,
Windows `.ps1`, test frames, `__pycache__`, and any credentials (none exist
in the kit tree; the zip was name- and content-scanned before packaging).

## How a run works

1. **prepare** job validates inputs and builds the chunk matrix
   (chunk *i* renders frames `start + i*frames-per-chunk` …
   `+ frames-per-chunk - 1`, clamped to `total-frames` when given).
2. Each **render** job (20 by default, `fail-fast: false`, 350-min timeout):
   - unzips `kit-code.zip` to `kit/` and symlinks the kit's baked-in local
     root path (`/home/hatch/workspace/rick-shorts-50/redo/work`) to it, so
     lineage files with absolute paths still resolve;
   - `setup-python` 3.12 with pip cache + `requirements.txt`
     (Pillow / numpy / scipy / opencv-headless);
   - apt: ffmpeg, GL/X libs Blender needs headless, DejaVu + Liberation
     fonts (kit code referencing `C:/Windows/Fonts/...` must fall back —
     see contract);
   - Blender **5.3.1** Linux x64 (~388 MB tarball) from
     `download.blender.org/release/Blender5.3/`, cached in
     `~/blender-5.3.1-linux-x64` via `actions/cache` (key
     `blender-5.3.1-linux-x64-v1`); version is asserted before rendering;
   - Poly Haven assets cached at `kit/rick-match/assets` (key includes the
     film name + hash of `stories/<film>/assets.txt`); on a miss,
     `kit/scripts/polyhaven.py` fetches either the film's `assets.txt`
     (`kind:id` per line, kind = `tex|model|hdri`) or, if absent, the
     default Salted Cows kit set (`polyhaven.py kit --yes`, ~221 MiB).
     The fetcher's `.done` markers make re-runs skip what the cache restored;
   - renders its chunk (timed; `RENDER_SECONDS` + `SECONDS_PER_FRAME` are
     printed to the log and `render.log` in the artifact);
   - verifies output: PNG count must equal the chunk's frame count, or a
     chunk `.mp4` is ffprobe-checked;
   - uploads `frames-<film>-chunk-<i>` artifact, retention 3 days.

Caches are per-branch and capped at 10 GB/repo; Blender (~1.2 GB extracted)
+ assets (~221 MiB) + pip fit comfortably. First run of a film pays the
download cost; later runs restore from cache.

## Story render script contract — `stories/<film>/render_film.py`

The proof-film builder must provide exactly this interface. The workflow
invokes it **inside Blender's Python**:

```bash
blender -b -y --factory-startup -P stories/<film>/render_film.py -- \
    --frames A-B --out DIR --samples N --pct N
```

Requirements:

- Parse args from `sys.argv` after `--`. `--frames A-B` is an inclusive,
  1-based frame range; `--out` is a directory that already exists;
  `--samples` = Cycles samples; `--pct` = resolution percentage.
- Render at **1080×1920, 24 fps** base (env `RENDER_W`/`RENDER_H`/
  `RENDER_FPS` are set), scaled by `--pct`. CPU Cycles, flicker lock
  (seed 0, no animated seed, adaptive sampling OFF, OIDN, motion blur off
  except where the kit requires it).
- Write `frame_%04d.png` per frame into `--out` (frame number = film frame
  number), **or** a single `chunk.mp4`. PNG sequence is preferred (lossless,
  re-assemblable). Nothing else in `--out` except logs is fine.
- Exit non-zero on any failure; never write partial frames silently.
  If `--frames` extends past the film's last frame (only possible when
  `total-frames=0`), clamp to the last frame instead of erroring.
- Paths must be relative to the script / env, never baked absolute paths:
  env `KIT_ROOT` (= `<repo>/kit`), `ASSETS_DIR`
  (= `<repo>/kit/rick-match/assets`), `BLENDER_BIN` are provided.
  Kit code lives under `$KIT_ROOT/rick-match/...`; add `kit2/`, the story
  folder etc. to `sys.path` from `KIT_ROOT` / `__file__`.
- Fonts: no `C:/Windows/Fonts/...` — use DejaVu/Liberation from
  `/usr/share/fonts` (installed by the workflow) with a fallback chain.
- Deterministic per frame: frame *N* must render identically regardless of
  which chunk renders it (no dependence on chunk start, wall clock, or
  unseeded randomness).
- Optional `stories/<film>/assets.txt`: one `kind:id` per line
  (`tex:sparse_grass`, `model:barrel_03`, `hdri:kloofendal_48d_partly_cloudy_puresky`),
  `#` comments allowed. Without it the full default kit set is fetched.

## Dispatch inputs

| input | default | meaning |
|---|---|---|
| `film` | — (required) | folder under `stories/`, e.g. `02-windshield-wiper` |
| `frames-per-chunk` | `78` | frames per chunk job |
| `chunks` | `20` | parallel jobs (1–20; 1 = smoke test) |
| `start-frame` | `1` | first frame of chunk 0 |
| `total-frames` | `0` | film length; 0 = unknown |
| `samples` | `32` | Cycles samples/frame |
| `pct` | `100` | % of 1080×1920 |

Sizing: a ~65 s film at 24 fps ≈ 1560 frames → `frames-per-chunk=78`,
`chunks=20`, `total-frames=1560`. Set `total-frames` whenever known so the
last chunk is exact and frame-count verification is strict.

## Smoke test first (measure s/frame before any full film)

Dispatch once with: `film=<film>`, `chunks=1`, `frames-per-chunk=1`,
`start-frame=1`, `total-frames=<film total>`, `samples=<production value>`,
`pct=100`. One runner renders frame 1 at full res; read
`SECONDS_PER_FRAME` from the job log / artifact `render.log`, and check the
PNG visually. Then estimate: full-film wall time ≈
`ceil(total/20) × s/frame` + ~3–6 min setup (less once caches are warm).
If s/frame makes a chunk approach the 350-min timeout, lower `samples`
or raise `chunks` usage / split the film into two dispatches by
`start-frame` before committing.

Note the very first run also populates the Blender + assets caches, so its
setup time is not representative; `SECONDS_PER_FRAME` excludes setup.
