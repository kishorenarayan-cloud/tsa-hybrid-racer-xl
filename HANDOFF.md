# Wedge XL compact revision
Apply selected V2 features directly in the existing Wedge XL - Assembly. Preserve its original styling.
## DONE
2bcacc8 V2 saved independently, stable code for motor slide and captive hinge. Leave V2 and v35 untouched.
Wedge XL - Assembly cloud v11 checkpoint saved from v10 plus the open 1.36° roof pose. Clean and complete.
6c26085 Pin compact Wedge layout and main assembly checkpoint
## IN PROGRESS
cad/compact/ design from v11 checkpoint. Build only after checking the source and reference versions.
## NEXT STEPS
1. Trial the compact frame and two-bar edge cradle on a local archive copy.
2. Check hardware, guides, battery, latch, controls, towing, travel, images and STL topology.
3. Apply the validated parts in the existing main assembly only. Confirm saved version and pack outputs.
## Decisions
Retain v9 faceted nose, filled windows, squiggle followers and hardware locations. No V2 long bed or perimeter rim.
Pivot at three-quarters of panel length. Limit opening before the descending rear edge obstructs the button.
## Open risks
INCOMPLETE compact CAD, physical print, spring, button, wiring and towing checks.
UNPUSHED: main, 6c26085 (plus this handoff)
Checks: see scripts/build_compact.py once implemented. git revert <hash> for code, restore v11 for Fusion.
