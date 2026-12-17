# TSA Hybrid Racer XL · Fusion inspections

Run these commands from the repository root with Python 3.9 or newer. No third-party Python dependencies are required. Start Autodesk Fusion, sign in to the Hybrid Racer project and run the Fusion MCP add-in on `http://127.0.0.1:27182/mcp`. Keep Fusion idle until the run completes. Only run trusted scripts against this local bridge.

```sh
python3 scripts/run_fusion_build.py sample
python3 scripts/run_fusion_build.py sample --overlap
python3 scripts/run_fusion_build.py wedge
python3 scripts/run_fusion_build.py wedge --version 10
```

Each command submits a single Python script through `scripts/fusion_call.py`. It writes one JSON object to stdout and diagnostics to stderr. Exit codes are **0** for success, **1** for a failed check and **2** for a usage, execution or capture error. The overlap example should exit 1 and report 320 mm³ between Base and Block. Each sample owns a fresh unsaved design and closes it after measurement.

Find the report at `renders/<UTC>-<mode>-<run-id>/result.json`. It lists the paths and SHA-256 digests of the four 1550 × 870 orthographic PNGs. X runs from front to rear, Y is up and Z runs across the chassis. The side view looks from +Z. Each target uses fixed framing across runs. The runner restores the camera and display style and returns to the previous document when possible.

## Which Wedge to use

The verified release is **Wedge XL - Assembly v9**. Its eight linked file versions and expected geometry are pinned in [the spec](../cad/specs/wedge_xl.json). The two guide followers share one file. The original Hybrid Racer XL v35 stays separate.

- In the existing TSA workspace, the runner uses the local `output/wedge_v9/checks/cloud_reopened.json` to locate the cloud file by its ID. It checks the ID against the pinned fingerprint and requests the exact version. Close another open revision of Wedge first.
- In a fresh clone, open **v9** in Fusion using the version history before running `wedge`. A comparison against every local release occurrence is marked skipped without the local record. Assembly checks and all installed-body collision tests still run.
- The optional v10 command inspects the cloud revision found during setup. It has the same installed geometry checks and linked versions, but its saved view hides the panel. Visibility is preserved. Use v9 to compare the roof profile.
- Inspections never save, update links or edit source geometry. The bridge action permits file output and viewport changes. Only a clean assembly with matching file identities and reference versions is accepted. A changed source or failed restoration produces an error.

Run `python3 tests/live_fusion.py` to exercise two clean samples, the deliberate overlap and the pinned inspection in order. This creates four local run directories. For just the sample tests, use `python3 tests/live_fusion.py FusionAcceptance.test_sample`.

## Reading the results

The report groups solid bodies by installed occurrence path. Assembly bounds are in mm, volume in mm³ and modeled mass in kg. Each instance contributes once, even if hidden. Overlap is counted in both solids' individual volumes. Fusion assigns Steel to all 43 baseline bodies, so modeled mass cannot predict the weight of the printed vehicle. Unavailable measurements are null.

Static interference includes printed parts against each other and all installed hardware, with coincident faces excluded. A skipped check establishes no clearance. The separate v9 sweep, guide, wheel, gear, switch, cell removal and tow-line checks remain in the original workspace in `cad/wedge_v9.py` and `output/wedge_v9/checks/{fit,service,joint_drive}.json`. Historical build scripts can write to cloud files. Keep them separate from inspections.

## Visual geometry review

Use the four PNGs and JSON from one run per design state. Confirm the source version, pose, visible parts and image hashes before comparing. Reuse an existing capture when these match. Check the changed interfaces in the images and verify any suspected clash against the solids.

| View | Check |
| --- | --- |
| Isometric | Look for steps between the nose and sides, protruding supports, fenders crossing seams and abrupt changes at the hinge roots. |
| Front | Check the guide centerline, left and right wheel spacing, nose alignment and the two pivot supports. |
| Top | Check the panel centerline and overhang. Use a separately identified open view for the hitch, battery bay, motor, switch and pin path when the roof hides them. |
| Side | Compare the roof profile at the same angle. Check the wheel arches, switch opening, pin grip, rear button approach and tow-line exit. |

The v9 side view at 15° rear-down shows the roof extending 30.2 mm behind the button. The v9 release sweep in `output/wedge_v9/checks/fit.json` found that straight access with a 12 mm probe was blocked at 12.5° and 15°. Approaching 15° upward left 0.94 mm at worst. Check actual finger access on the prototype. A hidden panel in v10 exposes the interior but cannot demonstrate roof clearance.

For a changed part, rerun the affected clearance and motion checks on the isolated copy. Report visual findings, measured gaps, skipped checks and physical tests separately.

## Branching for a future comparison

Start each independent experiment at the same known-good tag. For example, from a clean checkout use

```sh
git switch -c codex/pivot-low wedge-v9-baseline
python3 scripts/run_fusion_build.py wedge
```

For the second experiment, commit any work on the first branch and use `git switch -c codex/pivot-high wedge-v9-baseline`. Each report records the Git commit, tracked edits and changes to the workflow inputs. Existing untracked project history stays outside that calculation.

Git branches isolate code only. Before implementing a geometry change, make an independent Fusion copy of v9 and any linked parts to edit. Confirm distinct file identities for every editable copy. Keep the remaining hardware, body, tilt poses and camera settings fixed. Compare minimum tilt clearance, rear button access, battery removal and level side profile on the copies. Record the copy versions and Git revision with each result. This runner provides the baseline and sample only.

Large local archives, print exports, release records and captures stay on the workstation. The small acceptance record in `cad/baselines/wedge_v9.json` ties the test run to its source commit.
