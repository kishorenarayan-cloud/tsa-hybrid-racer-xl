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
New build: cad/v2/ holds geometry modules. Use the run command in HANDOFF.md.
Review iso, top, front, side and solid checks from the same run. Never count skipped checks as passes.
Run changed checks once. Avoid repeat scans. Commit each part and update HANDOFF.md after milestones.
Keep local CAD, renders, archives, and legacy untracked files private. Stage named workflow files only.
Current decisions: independent V2 with a rear captive hinge, edge tray, box rails and offset hook.
Use pre-v2 for rollback. A branch does not isolate Fusion cloud designs.
V2 cloud Wedge XL V2 - bfdcad v1 is standalone with zero external references.
V2 geometry is independent of the older inspection workflow. Specs live under the v2 key.
Use python3 scripts/build_v2.py, then python3 scripts/check_v2_mesh.py renders/<run>.
Check the generated archive with python3 scripts/build_v2.py --reopen renders/<run>/Wedge_XL_V2.f3d.
Read cad/v2/PRINT.md for the coupon, motion limits, hand checks and fixture instructions.
The installed hinge opens 0 to +30 degrees. The coupon alone allows ±30. No negative race travel.
Use the installed centers for load estimates and confirm against the mesh moments and real scales.
No cloud publication for a routine check. Add --publish only for an intended independent release.
