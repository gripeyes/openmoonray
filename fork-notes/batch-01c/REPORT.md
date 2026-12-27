# Solaris light spread • Batch 1C

[Beam sheet](spread.png) · [Light support table](lights.tsv) · [All trials](../results.tsv) · [Commits](commits.txt)

## Artist controls — source only

Select a single rectangle or disk on the Solaris Light LOP. In MoonRay, press **Drag Spread in Viewport** and drag the gold dot. Esc exits. Spread 0–1 represents a half-angle of 0–90°. The dot moves on a straight diagonal so a hemisphere remains reachable. The guide moves its cross-section towards the emitter as the cone widens. It shows the outer geometric limit, not a threshold in the image. Native Spread overrides USD cone angle. Set its authoring mode to Do Nothing to return to USD. Animated or relative values require panel editing. A positive uniform transform is required.

**Use Shaping** is off by default. Off gives the existing square angular filter. On gives a circular cone, softness, focus and now focus tint. A white tint cancels focus but leaves the cone intact. Disk lights can otherwise become spots if USD cone settings are authored. PortalLight inherits the rectangular filter and has no separate circular mode. The normal Light LOP cannot create a USD PortalLight. The guide can read an explicit MoonRay portal on a rectangle, where the outline is an upper bound. See the table for omitted controls. No extra light classes justify a planar beam. No highlight control was added in 1B. No SSS changes here.

The generated HdMoonrayRendererPlugin_Light.ds supplies the existing spread value and authoring menu plus a button. moonray_spread.py uses the same GeometryDrawable, gadget and ViewerStateDragger pattern as the light filter. It writes moonray:spread through the LOP. In hdMoonray, light.cc rdlClassName chooses the class, Sync handles DirtyParams, syncParams applies native overrides then UsdLux fallbacks and resets missing values. Finalize removes the object. RectLight and DiskLight update cache angle and shape. Their sample, intersect and eval share overlap bounds and area-to-solid-angle density. PortalLight delegates to RectLight. Shaped emitters with image distributions retain image sampling, so narrow textured beams can still be noisy.

[RenderMan](https://renderman.atlassian.net/wiki/spaces/REN27/pages/542225952) and [Houdini Light LOP / Karma](https://www.sidefx.com/docs/houdini/nodes/lop/light.html) describe normalization in terms of source size. Neither establishes constant flux for a shrinking area-light cone. [UsdLux shaping](https://openusd.org/release/api/class_usd_lux_shaping_a_p_i.html) specifies an off-axis cosine power and a tint interpolated towards white. We retained angular attenuation and existing area normalization. No extra brightness mode. No renderer parity claim or external code port.

## Measured in a running renderer

Installed MoonRay CPU, 192 × 192, 3 threads, fixed exposure, white diffuse receiver 1 m away. Each shape has six EXRs at 9°, 24° and 45°, Normalize off and on. Integrated red on the finite receiver at 9° relative to 45° was 3.93% for the rectangle and 3.95% for the disk, nearly identical with either Normalize setting. This measures received light, not spherical flux. The artist sheet uses Normalize off. Outlines use the actual guide footprint function at the receiver depth and were composited for review. They are not a viewport capture. The disk looks squarer as its native angular spread grows.

## Numerically tested

Houdini 22.0.508 loaded generated panels from the checkout in an isolated session. Real Light LOP cooks authored and removed spread and RGB tint. Synthetic mouse events exercised the drag handler. USD stages at 0.01 and 1 metres per unit exercised focus, tint, angle and softness edits, clear, removal and deletion. The guide inverse was checked at both scales. Median direct edit plus cook versus handle edit, cook and guide calculation was 2.65 vs 2.73 ms for rect and 1.33 vs 1.45 ms for disk. The previous guide cost 4.64 and 3.37 ms. Profiling isolated expensive exception-based iteration through host matrices and vectors. Explicit indexing removed it. No drawing or renderer latency is included.

A standalone Monte Carlo test used production overlap functions extracted from the source and the shared emission function, plus an independent light-plane integrator. Timings are three-run medians on this shared Mac. For a 9° half-angle, 0.2 softness and zero focus, 1,536 central receivers met about 12.3–12.5% relative RMS against numerical quadrature. This deliberately isolates narrow-cone rejection. It excludes shadows, materials and scene traversal. The full-disk proposal uses polar sampling in the harness.

| Light | Baseline → clipped ns/draw | Draws per receiver | Time at comparable RMS |
|---|---:|---:|---:|
| Rect | 18.98 → 35.30 | 3808 → 32 | 111.0 → 1.73 ms |
| Disk | 32.46 → 40.12 | 4752 → 32 | 236.9 → 1.97 ms |

All 20 paired means agreed within five pooled standard errors. At 80° the rectangle could run slower for unchanged variance. The disk reverts to uniform disk sampling when covered. Density comparisons used 400,060 extracted C++ and ISPC overlap cases. Worst absolute error divided by max(1, scalar PDF) was 0.000172. Angular scalar vs NEON maximum error was 9.84e−7 over 48 profiles. Tests integrated cosine-weighted flux including hard cone analytic checks and compared black, intermediate and white tint. BSDF reciprocity does not apply to a light source.

All 1,200 extracted default-off attenuation comparisons were exact. Two PDF fixes intentionally affect existing scenes. For a covered unit disk the sample density is 1/π, while intersection used 1/4. Reverse-facing intersections also used negative spread half-widths. These are corrections to sampling weights, not changes to emission. No claim of identical final frames for those cases.

## Integration limits — source only

Merged, not built. Isolated checks compiled ISPC and syntax-checked renderer, TestLights and Hydra C++ translation units. Linked TestLights, full-scene MIS, actual viewer picking, graphical undo and redraw, live Hydra restarts and pixels after dragging or deleting a light remain unverified. They require a rebuilt plugin and interactive Solaris. The installed renderer and live Houdini packages were untouched.

Commit file columns are repository, branch, signed topic commits, signed local merge and signed super-repo pin. Sampling starts at b53f31e, renderer tint at d022cdd, Hydra tint at ba22d4d, handle at 41137b1 and both follow-up DCC topics at b131dcc.
