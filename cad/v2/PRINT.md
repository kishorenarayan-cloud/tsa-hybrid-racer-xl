# Wedge XL V2 • prototype build notes

Start with **Test_hinge.stl**. The joint has a 3.8 mm integral pin, 0.35 mm nominal gaps and tapered ends. The thick flange sectors should stop the loose coupon at ±30°. Check the actual gaps with your nozzle and material. Verify free motion, layer strength, and stop engagement without forcing the tray. Keep supports out of the running gaps. Discard a fused or cracked coupon and adjust the fit before attempting the car.

## Slicing and assembly

- **Chassis_with_captive_tray.stl** contains two separate captive solids in their correct relative positions. Import as one object, preserve the spacing and leave scaling at 100%. The footprint is 303.91 × 136.41 mm before brim and supports. A 220 mm bed cannot accommodate this orientation. Allow at least 310 mm of usable X travel plus your slicer's margins. Do not scale the assembly to fit.
- The lowest points are the two guide feet. The rails, floating tray, deck and latch require planned support or bridging. Inspect every island and block support inside the hinge. The small coupon also has a suspended moving leaf. Support its external paddle if needed. No printer-specific toolpath or support-free hinge has been proven.
- **Shell.stl** is 225.45 × 103 mm as exported. Check the windshield and fender bridges and clear the four internal snap beads. The nominal wall is 1.0 mm. Set the slicer to preserve the thin walls. Paint the light strip and use either door from X=100 to 130 and Z=9.5 to 39.5 for the 30 mm square team number.
- Assemble the frame before clipping on the shell. Bond the four nylon sleeves concentrically in the 6.70 mm seats with temporary alignment axles. Keep adhesive out of the bores. The sleeve-to-wheel end gap is only 0.20 mm. Check free rolling, straight tracking and tire runout.
- The **Motor_slide.stl** takes the original can, supported close to its pinion. Fit the slide before fitting the motor. Four M2 screw locations and a replaceable strap are assumed. Check nut access, screw length, the 0.3 mm radial can gap and tooth contact before tightening. Align the shaft parallel to the driven axle. Match gear centers by measurement.
- Only 10T/40T at 32 DP is listed, provisionally. The nominal pitch center is 19.84375 mm. The three modeled slide offsets −0.5, 0, +0.5 mm correspond to about 20.25, 19.84 and 19.45 mm center distances. Use the slots for mesh setup. The extremes can bind or disengage the supplied pair. Pairs with the same 50-tooth sum share pitch spacing. No additional kit pairs are confirmed.
- Attach the BH321 across the two battery ledges and keep its spring travel clear. Seat the start button in its open cradle and the selector on its shelf. The rear legends are GO and B/S. Confirm NC operation and actual polarity before marking the battery and solar positions. Keep the leads clear of gears and the central wire. Check slack at full opening.
- Slide the shell into position with the tray up, before fitting the wheels. Spread the sides gently over the rail ledges. Test snap retention and check the window posts. The shell and solar panel carry no axle or tow loads.
- Flex the front tray edge clips just enough to fit the unmodified panel. Pull the front side release tab outward, support the tray by hand and lift the nose up to 30°. For battery access lift the cells and withdraw them toward the tab side. Never force negative travel. Confirm the two front seats and the single latch engage when closing. The latch has no intermediate detents.

## Track checks

Move the open guide slots over the fixed line with their lower mouths offset by 1.6 mm, then center the car. Verify sag and retention with the event wire. A Ø0.6 mm probe cleared the sampled 3–15 mm heights. Lower heights remain unverified. Use only the guide wire for steering.

Hook the 36 in line over the 36 mm offset recovery hook and seat the loop behind its return lip. Pull a 5 oz load along the actual surface. Check the knot, swing, yaw, guide friction and uninterrupted weight contact. A straight CAD probe only checks the free exit. Keep the load clear of the guide in motion.

Print one **Drag_link.stl** for a bench pull. Suspend the link at hitch height between the spring scale and tow line. Record starting and running force. Print two **Weigh_stand.stl** pieces and tare level scales under the front and rear wheels. Divide the rear reading by the total. Repeat with the complete race setup. Time loaded runs before claiming an improvement.

## Reproducibility

From the workspace root run the following with the original verified archive available and Fusion MCP running.

```sh
python3 scripts/build_v2.py
python3 scripts/check_v2_mesh.py renders/<run>
python3 scripts/build_v2.py --reopen renders/<run>/Wedge_XL_V2.f3d
```

Only add `--publish` to the last command to save another independent cloud design. The JSON spec controls the rebuild. Fusion parameters record dimensions on the generated solids. Keep the original assembly and the linked v9/v10 designs unchanged.
