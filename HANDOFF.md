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
## IN PROGRESS
Finish and publish from renders/20261218T041514Z-v2-dedc5d/Wedge_XL_V2.f3d via --reopen and --publish. Check new joint and saved colors. No solid changes.
## NEXT STEPS
1. Run python3 scripts/build_v2.py. Compare installed print centers to STL signed centroids.
2. Review 4 views, hinge motion, service probes, guides, gears, printing, then archive and publish.
3. Write release notes and CHANGELOG.md, update AGENTS.md, commit and push main.
## Decisions
Separate isolated hardware copies. Panel bottom 56 mm, front rises, hinge at rear. No old tilt towers.
Rejected reusing the old friction pins or assuming 30° downward travel through a seated tray.
## Open risks
First draft passed static and size. Supersede its incorrect mass split (temporary bodies gave zero centers).
INCOMPLETE full service, second print audit, loaded towing, gear mesh and physical tests.
UNPUSHED: main, 6fa0d44 (plus this handoff)
Checks: python3 scripts/run_fusion_build.py wedge for old release only. Revert with git revert <hash>.
Prior agent limits interrupted V2. Draft files recovered, user requested continuation. No Fusion changes.
Pinned source output/wedge_v9/Wedge_XL_v9.f3d. Never save/close user's modified live Wedge document.
Run V2 via python3 scripts/build_v2.py with Fusion MCP active. Output renders/<run>/result.json.
Kit import tested with the pinned archive. 22 locked occurrences. Original modified document kept open.
