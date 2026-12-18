# Wedge V2 · independent lightweight prototype
Goal: build and validate the V2 chassis, captive rear hinge and removable shell on locked v9 hardware.
## DONE
2578f6e tagged pre-v2 on main, pushed. Existing legacy files were already untracked and remain local.
d3f3a00 agents-md
3cd2235 core
07cebb3 hinge
42dd9b0 chassis
7a6e14e motor-mount
07623c8 hitch
89c7347 guides
c20d01a shell
18a8542 controls
707d55c fixtures
74fb5bd assemble and verify
092e495 Flat motor feet, internal rail vents and retaining lips
6fa3eca Installed centers, persistent colors and service probes
c0719b8 Cross-check STL topology and axle moments
6fa0d44 Correct Fusion opening direction and verify saved motion
ea0549f Document V2 prototype and acceptance results
## IN PROGRESS
No partial CAD edits. Wedge XL V2 - bfdcad v1 is saved in Fusion, Wedge XL folder, no linked references.
Released output/v2/Wedge_XL_V2.zip and output/v2/Wedge_XL_V2_STLs.zip on the original Mac only.
Local release/ under output/v2 has the corrected F3D, six STLs, eight views, print notes and checks.
## NEXT STEPS
1. Read cad/v2/PRINT.md. Slice Test_hinge.stl first, check radial gaps, stops and external supports.
2. Check the 303.91 x 136.41 mm print footprint and support islands before attempting the captive assembly.
3. Measure kit mass, actual 10/40 gears, real switch throw and wire sag. Bench-test retention and stiffness.
4. Measure rear load with two tared stands. Run loaded trials, check yaw, line retention and track contact.
## Decisions
Keep v35 and v9/v10 originals unchanged. Use the pinned output/wedge_v9/Wedge_XL_v9.f3d for kit copies.
22 hardware occurrences plus frame, shell, motor slide and edge tray. V2 inputs in cad/specs/wedge_xl.json.
Positive Fusion motion opens the front. Reject negative motion into the shell and track and old separate pins.
Use the final archive only. Earlier draft dedc5d has reversed joint limits. Its STL geometry is identical.
## Open risks
PASSED static and open overlap, envelopes, access probes, mesh audit and joint 0/15/30. See cad/baselines/wedge_v2.json.
FAILED -30 installed. Lower stop set to 0. Coupon alone has mechanical stops ±30.
INCOMPLETE physical print, snap response, actual power and start, durability, cost receipts, loaded speed and safety.
Masses estimated. Installed PLA-equivalent 80.3 g. Estimated rear share 62.37% confirmed from STL moments.
UNPUSHED: none
Checks: python3 scripts/build_v2.py then python3 scripts/check_v2_mesh.py renders/<run>
Reopen: python3 scripts/build_v2.py --reopen renders/<run>/Wedge_XL_V2.f3d
Revert individual changes with git revert <hash>. The pre-v2 tag preserves the earlier code.
