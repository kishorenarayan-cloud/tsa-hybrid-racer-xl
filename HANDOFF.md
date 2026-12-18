# Wedge XL compact revision
Transfer selected V2 improvements into the original short Wedge XL - Assembly.
## DONE
2bcacc8 Independent V2 preserved, as is the v35 reference.
6c26085 Pinned the main assembly and v11 rollback checkpoint, including its existing roof pose.
5f8c7ca Reused the V2 captive joint and motor saddle on the compact chassis with four edge pads.
a8032fd Cleared motor strap, restored flat printed panels and retained the main hardware.
b38e01a Trial, checks, export and guarded one-time migration of the pinned main assembly.
74c7a5f Saved assembly v12 and packaged local archive, print notes, photos from Fusion and seven STLs.
Cloud v12 complete, clean and current. 30 occurrences, 41 solids. Nose and guide links retained.
Trial renders/20261218T213845Z-compact-32563f and live renders/20261218T214040Z-compact-582f6a.
Local output/Wedge_XL_v12.zip passed archive check. Never commit the CAD, STLs or renders.
## IN PROGRESS
No half-finished code. Main assembly v12 is the new baseline. No need to rebuild or publish.
## NEXT STEPS
1. Read cad/compact/PRINT.md and start with Test_hinge.stl. Keep both shells aligned.
2. Check the actual usable bed, supports and latch. Test panel retention and AA swap on a print.
3. Verify real gear mesh, wire clearance, loaded tow contact, switch operation and weight split.
## Decisions and rejected ideas
Keep the short faceted Wedge body, filled windows, kit locations and squiggles.
Retain locating pads for the independent skins. Skip the longer V2 shell and perimeter rim.
Keep the offset recovery hook and motor slide. Crossbeam relief lets the tie reach the slide.
Pivot at X 184.5, 75% of panel length. Stop at +15° for rear button clearance. Race flat.
Avoid pulling stiff pins through the old stressed towers. Use a release tab and hand-supported lift.
## Results and open risks
PASSED static and sampled motion, control probes, wire samples, gear and wheel clearances, mesh.
Reviewed main iso, front, side, top, raised and portable panel-hidden views. Portable nose shading differs.
Printed solid PLA estimate 122.34 g versus 148.58 g. Estimated 58.35% rear, below V2 target.
INCOMPLETE physical tests in steps above. Measurements provisional. CAD alone cannot certify race eligibility.
UNPUSHED: none
## Checks and rollback
Use python3 scripts/verify_compact.py renders/20261218T214040Z-compact-582f6a on clean v12 if needed.
python3 scripts/build_compact.py runs a portable trial from the local pinned v9 archive.
Do not repeat --apply. It is guarded to clean v11. Use a new migration for future revisions.
git revert <hash> reverses code. Use Fusion v11 history to restore the prior main assembly separately.
