# Batch 46: accurate layers, fibers, growth, displacement memory, close lights, path guiding

29 December 2026, on an M2 with 16 GB, Houdini 22.0.508. "Rendered" means the staged standalone renderer.
Installed the same day. The install check passed on CPU and XPU.

## What is new

| Topic | In short | Default | Check |
| --- | --- | --- | --- |
| Accurate layers | Every evaluation walks through up to three layers and connects each event to the light. Mirrors under layers, rough and brushed metal, bumps and scattering depths up to eight now work. The table of 4,096 paths per shading point is gone | off | Numerically tested, rendered on CPU and XPU |
| Particles in a layer | Grains, flakes or threads (SGGX microflakes) with a roughness | grains, as before | Numerically tested, rendered on CPU and XPU |
| Fibers | Light in a random walk runs along a direction, as in wood or muscle | off | Numerically tested, rendered on CPU and XPU |
| Close lights | Disk lights and mesh lights are sampled by the solid angle they cover. Close rectangles also follow the cosine to the surface | on, same expected image | Numerically tested, rendered on scalar and vector CPU |
| Displaced meshes | Less memory while they are prepared and rendered | on, same image | Rendered |
| MoonRay Weathering | Age from 0 to 1, moss and lichen patches, masks saved as textures with tiles | full age, as before | Tested in Houdini's Python |

## Accurate layers

14 materials at two angles against an independent path tracer: all within about 2.1 standard deviations. Clear stacks
return 0.99 to 1.00 of white light. Scattering layers lose energy to the limit of the walk and are corrected with the
generated table in `LayeredEnergy.h`, written by [energy.cc](energy.cc). Reciprocal within noise, one noisy case was
off by 3.2 percent. Scalar, vector and XPU pictures of eight materials agree within about 0.3 percent, 8 seconds each.

- The vector build calls the scalar kernel per lane. A native ISPC version was as fast or slower and is dropped.
- A dusty lacquer keeps rare bright samples. Known limit.
- Fast layers are about 15 percent too bright for an absorbing lacquer, 0.345 against 0.296. Hand calculation gives
  0.300. Left as it is, because it would change old scenes.

## Fibers

The average extinction stays the same, so the look only changes with direction. At 0.9 light spreads five times
further along the fibers than across. Fibers that point at the surface make it darker, like end grain. This is the
random walk form of Jakob 2010, not its diffusion model.

## Close lights

A floor close to each light, 4 samples per pixel, error against 196 samples:

| Light | Before | After | Mean, long render before and after |
| --- | --- | --- | --- |
| Disk | 0.0317 | 0.0128 | 0.0684, 0.0684 |
| Mesh | 0.0333 | 0.0133 | 0.0790, 0.0790 |
| Rectangle | 0.0072 | 0.0052 | 0.0629, 0.0629 |

Noise falls by 1.4 times for rectangles and 2.5 times for the others at the same samples, which is worth up to six times the samples. Lights further away than four times
their size, textured lights and narrowed spreads are unchanged.

- Disks follow the idea of Guillen 2017 without its elliptic integrals. The azimuth is stretched so that the density
  is even within 3 percent, and the rest is part of the density. No bias.
- Mesh faces use Arvo 1995.
- Peters 2021 samples polygons with the cosine exactly. The four corner cosines of Hart 2020 get most of it for less
  work, so that is what rectangles use. Peters itself is not implemented.

Test: `moonray/moonray/tests/lib/rendering/pbr/test_spherical_lights.py`, C++ and ISPC.

## Displacement

A cube with 6 million displaced points, 5 to 6 seconds:

| | Before | After |
| --- | --- | --- |
| Peak memory of the process | 2,837 MB | 1,954 MB |
| Ray tracing tree | 448 MB | 233 MB |
| Tree build | 1.3 s | 0.4 s |

The picture is the same within the difference of two equal runs. The compact tree is used from a million faces and
only for meshes that do not change. Rays were up to 28 percent slower in a benchmark with only rays, not visible in
the render. Live edits do not get the smaller tree, because Embree ignores the flag there. Displacement without
subdividing at all is not implemented.

## Weathering

Age shows the strongest places first and gives exactly the old masks at 1. Patches of growth open one after another in
damp and sheltered places. Save Textures writes 16 bit EXR files. The nearest surface fills the gaps between UV pieces.
Texture against mesh: mean error below 0.005. Two tiles of 512 pixels take 3 seconds.

## Old scenes

Eight old materials rendered with the previous install and the new build, scalar and vector: plain, lacquer, layered
paint, metal, brushed metal, glass, coat and sheen. All unchanged. The first build failed here: fast layers over brushed metal
became up to 40 percent brighter, because the wider rule for accurate layers also applied to fast ones. Fixed in
moonshine `567f03c` and rendered again, equal within 0.00001.

## In Houdini, main install

- A Solaris scene with the new settings, rendered with husk, CPU and XPU: fibers within 0.02 percent, flakes under an accurate layer
  within 0.1 percent.
- New settings are written when changed and disappear when reset. Unused ones are greyed out.
- Both weathering tests pass.
- Live edits through Hydra without a window ([live.cc](live.cc)), CPU and XPU: fibers, direction, accurate layers, particles,
  layers off and on, material removed and put back, all edits cleared. Each edit changes only its ball and going back
  gives the first picture again. 1 to 3 seconds each.
- Not tested: the same edits in a Houdini window. The test window stayed behind another app and its pictures were blank.

## Path guiding: not worth bringing back

MoonRay had path guiding until March 2025 (`82e2bb7`, 950 lines, after Muller 2017). I fitted it to the current source
in a scratch build and rendered two rooms lit only through a gap, 400 samples, against 2,704 samples.

| Room | Plain, seconds and error | Guided, seconds and error | Guided efficiency |
| --- | --- | --- | --- |
| Wide gap | 9.2, 31.0 | 5.4, 57.4 | 0.50 |
| Narrow gap | 11.1, 11.3 | 6.2, 20.0 | 0.58 |
| Narrow gap, a quarter guided | | 10.0, 14.1 | 0.71 |

The brightness is right, but it needs up to twice the time for the same noise in the scenes it is made for. It also only
worked in the scalar renderer and needed the progressive passes to learn. A modern version would guide the product with
the material and train on the vector renderer. That is a project of its own and only pays off for interiors with
mostly bounced light. Nothing was merged.

## Not covered

- Substance Painter: the masks are files to import. No export from Painter.
- Fast layers over brushed or polished metal look as before. Only accurate layers follow the brushing.
