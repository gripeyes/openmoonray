# Harness

Four tiles use the same camera, matte ceramic arch, plinths, lacquer accent, polished sphere and ground. Each panel changes the key emitter. The sphere traces a reflection ray into the actual rectangle, disk or sphere, so the aperture shape comes from emitter geometry. Hard shadows and penumbrae come from ray visibility and finite-emitter sampling.

Run `./run.sh` here to produce a labeled, 1120 × 929 sRGB PNG. The optional argument sets samples per pixel and defaults to 32. Try `./run.sh 8` for a quick framing check or `./run.sh 64` for cleaner penumbrae. The script compiles one C++ translation unit in scratch, renders serially and uses the existing Homebrew OpenImageIO binary with one thread. The expected scratch peak is under 10 MB. `MOONRAY_REPO` can override the default MoonRay submodule path. The IES fixture must be at `../known.ies`.

## Lighting assumptions

- The rectangular emitter is 1.82 × 1.04 m with a common on-axis exposure scale. The gridded version calls the MoonRay area-shaping helper with a 29° half-angle, 34% feather and zero focus exponent.
- The spot uses a 0.52 m radius disk with a smooth falloff between about 15° and 28°. The IES lamp uses a 0.37 m radius sphere with a shared local frame across the emitting surface. Its Type C fixture is evaluated on unit outgoing directions with +z along emission.
- All tiles share the key's location, aim, color, camera exposure, a fixed diffuse fill and a display shoulder. The emitter radiance uses the reciprocal frontal projected area so the exposure scale has a consistent reference. Total emitted flux varies with the aperture and profile.
- The harness uses Lambertian materials and a polished Fresnel reflection with one scene bounce. It calls the production grid and IES helpers. The resulting sheet illustrates shape and falloff in a standalone scene.

Status: source only. The script and source are ready for a run after the IES fixture and header are present.
