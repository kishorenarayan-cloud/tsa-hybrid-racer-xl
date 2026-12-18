# Wedge XL working notes
Read HANDOFF.md first. Keep v35 and the Wedge v9/v10 sources and linked parts unchanged.
Use Fusion Racer through the local Fusion MCP add-in, with Fusion open and idle.
Work in mm. V2 fabrication XYZ maps to Fusion (X,Z,-Y). X increases toward the tail.
All dimensional inputs are in cad/specs/wedge_xl.json. Distinguish fit assumptions from measurements.
Locked kit includes the panel, BH321, AA cells, nylon sleeves, two switches, motor and shaft,
gears, wheels, treads and axles. Copy installed solids from verified v9, only rigidly relocate them.
National envelope with panel is 600 × 300 × 300 mm in every pose. Preserve a 30 × 30 mm ID area.
Keep panel removable, edge-held, unmodified and structurally independent. Retain both power sources.
Use the supplied AAs for racing. Hold NC at READY, select battery at SET, release at GO.
Student guides fit fixed wire up to 15 mm high. Keep the 5 oz load on track on the 36 in tow line.
Check full material cost below $50 excluding panel and recycled parts. Record receipts and AI use.
Use a neutral car name. See output/wedge_v9/NATIONAL.md and the local rulebook for documentation.
Legacy runner: python3 scripts/run_fusion_build.py wedge (read-only v9). See .github/README.md.
Main workflow is in cad/compact/ with shared helpers in cad/v2/. Use the commands in HANDOFF.md.
Review iso, top, front, side and solid checks from the same run. Never count skipped checks as passes.
Run changed checks once. Avoid repeat scans. Commit each part and update HANDOFF.md after milestones.
Keep local CAD, renders, archives, and legacy untracked files private. Stage named workflow files only.
Current decisions follow the main Wedge XL - Assembly v12. v11 is the recoverable checkpoint.
Keep the linked nose, filled skins, squiggle followers and original 160 mm wheelbase.
Open cradle pivots 75% back along the panel. Race flat and lift to +15° by hand for service.
The 36 mm lateral recovery hook and slotted motor slide are carried over from V2.
Read cad/compact/PRINT.md and cad/baselines/wedge_compact.json for prototype limits and assumptions.
Trial with python3 scripts/build_compact.py. --apply is a one-time guarded v11 migration, already done.
For later changes use the saved v12 as baseline. Never alter linked designs implicitly.
The independent Wedge XL V2 - bfdcad v1 remains an experiment with separate geometry and parts.
Use python3 scripts/build_v2.py only for that separate design. Do not publish a duplicate.
