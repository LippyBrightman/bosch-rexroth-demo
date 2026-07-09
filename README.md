# Bosch Rexroth — Irrigation Rig Demo (ctrlX)

The working technical demo Zach Slater built for his Bosch Rexroth placement interview
(9 April 2026, Cirencester). It takes the closed feedback loop from his home
plant-waterer (soil-moisture sensor → pump → stop at saturation) and rebuilds it on
Bosch Rexroth's **ctrlX** automation stack as a virtual dual-axis irrigation gantry.

This repo is the recovered source, pulled off the Surface Pro (`SlaterSurfacePro`) on
9 July 2026 where it lived under `C:\Users\gavin\OneDrive\Documents\`. It is the code
Bosch asked Zach to "revive" at the start of his placement year.

## Architecture

```
Python client  ──HTTPS/REST──▶  ctrlX Data Layer  ──▶  PLC (MotionProg)  ──▶  ctrlX CORE (virtual)  ──▶  2× MS2N axes
```

1. A **Python script** authenticates to a running **ctrlX CORE** and pulses PLC motion
   booleans over the **Data Layer REST API v2** to jog the axes.
2. A **PLC Engineering** project (CODESYS-based) runs on the CORE and exposes those
   symbols (`bEnable` / `bReset` / `bJog` under `MotionProg`).
3. **ctrlX CORE Virtual** is the controller the script talks to (default `192.168.1.1`).

## Layout

| Folder | What it is |
|--------|-----------|
| `python-client/` | The `uv` Python project. **`ctrlx_toggle_test.py`** is the working demo (auth → browse → read/pulse motion booleans). Also holds PLC program screenshots (`*.png`) and the slide `visuals/`. `irrigation_demo.py` / `main.py` are stubs. |
| `plc-project/` | The ctrlX PLC Engineering project — **`irrigation-demo-2.project`** is the latest; several backups included (incl. `SECOND-BACKUP`, 20 Apr, worked on after the interview). Compiled boot/precompile caches were deliberately left out (regenerated on build). |
| `linselect/` | Saved LinSelect kit-sizing project (`Request_08042026_101655.LinSelect`, 8 Apr). |
| `presentation/` | The interview slide decks (`.pptx`). |

## Reviving the demo

1. **Run ctrlX CORE Virtual.** Install from the ctrlX Works / PLC Engineering installers
   (they were in `C:\Users\gavin\Downloads\` on the Surface: `ctrlx-works-1.12.12`,
   `ctrlx-plc-engineering-2.6.9`) or download fresh from Bosch Rexroth. Note its IP
   (default `192.168.1.1`).
2. **Load the PLC project.** Open `plc-project/irrigation-demo-2.project` in ctrlX PLC
   Engineering, download it to the CORE, and run it. This publishes the `MotionProg`
   symbols to the Data Layer.
3. **Run the client.** In `python-client/`:
   ```
   uv sync
   uv run python ctrlx_toggle_test.py
   ```
   Edit `BASE_URL` / `USERNAME` / `PASSWORD` at the top of the script if the CORE isn't
   on the default `192.168.1.1` with the default `boschrexroth`/`boschrexroth` login.

## Provenance / notes

- Recovered from `SlaterSurfacePro` OneDrive on 2026-07-09; also present in Gavin's iCloud
  Obsidian vault as `Rexroth Plan.md`.
- The original in-place git repo (in the Surface's `Bosch Rexroth` folder) was **not**
  carried over — this is a fresh repo. History, if ever needed, remains on the Surface.
- The presentation deck also exists as a React/Next.js case study at
  `../website` (repo `LippyBrightman/BoschRexroth`, live at zachslater.com).
