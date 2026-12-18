# Wedge XL compact revision
Apply selected V2 features directly in the existing Wedge XL - Assembly. Preserve its original styling.
## DONE
2bcacc8 V2 saved independently, stable code for motor slide and captive hinge. Leave V2 and v35 untouched.
Wedge XL - Assembly cloud v11 checkpoint saved from v10 plus the open 1.36° roof pose. Clean and complete.
6c26085 Pin compact Wedge layout and main assembly checkpoint
5f8c7ca Shorten frame and reuse the captive hinge with open panel bars
a8032fd Clear motor strap passage and transfer compact parts into Wedge
b38e01a Validate compact motion and mesh before updating the pinned assembly
## IN PROGRESS
Review the finish and service path on the revised trial, then apply only passing geometry to Wedge XL v11.
## NEXT STEPS
1. Trial the compact frame and two-bar edge cradle on a local archive copy.
2. Check hardware, guides, battery, latch, controls, towing, travel, images and STL topology.
3. Apply the validated parts in the existing main assembly only. Confirm saved version and pack outputs.
## Decisions
Retain v9 faceted nose, filled windows, squiggle followers and hardware locations. No V2 long bed or perimeter rim.
Pivot at three-quarters of panel length. Limit opening before the descending rear edge obstructs the button.
## Open risks
INCOMPLETE compact CAD, physical print, spring, button, wiring and towing checks.
UNPUSHED: main, b38e01a (plus this handoff)
Checks: see scripts/build_compact.py once implemented. git revert <hash> for code, restore v11 for Fusion.
