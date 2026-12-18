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
## IN PROGRESS
cad/v2/build.py build_v2() ready. Next run python3 scripts/build_v2.py and resolve all actual collisions.
## NEXT STEPS
1. Finish shared BRep helpers, hinge and chassis. Keep kit copies unchanged except for placement.
2. Add motor saddle, hook, guides, shell and controls. Run checks and save local archive and prints.
3. Verify poses, mass split, solid overlaps, visual views, print limitations and write release notes.
## Decisions
Separate isolated hardware copies. Panel bottom 56 mm, front rises, hinge at rear. No old tilt towers.
Rejected reusing the old friction pins or assuming 30° downward travel through a seated tray.
## Open risks
INCOMPLETE V2 build, coupon, loaded tow, gear mesh, wire, mass assumptions and access.
UNPUSHED: main, 74fb5bd (plus this handoff)
Checks: python3 scripts/run_fusion_build.py wedge for old release only. Revert with git revert <hash>.
Prior agent limits interrupted V2. Draft files recovered, user requested continuation. No Fusion changes.
Pinned source output/wedge_v9/Wedge_XL_v9.f3d. Never save/close user's modified live Wedge document.
Run V2 via python3 scripts/build_v2.py with Fusion MCP active. Output renders/<run>/result.json.
Kit import tested with the pinned archive. 22 locked occurrences. Original modified document kept open.
