# Veiled Face — installed build

[Veiled Face GPU smoke render](veiled-promotion-gpu.png)

MoonRay now lives at the usual /Applications/MoonRay/installs/openmoonray location. The previous installation is preserved beside it as openmoonray-before-veiled-20261227-202340. The staged code includes the normal loader, OIDN routing, RenderVars, texture diagnostics and the Arras transport fix. Source pins were checked across all 20 submodules.

The promotion audit scanned 1,663 Mach-O files, runtime text and symlinks. No runtime path points into the build folder. Three generated launcher scripts were rebased to the final install location. The candidate shares the staged library binaries, confirmed by hashes before and after the move. No running process held the prior install open at promotion.

Houdini 22.0.508 used the existing user preference directory and MoonRay package, without a separate setup script or loader-path override. A cooked Solaris file resolved the installed delegate. Two fresh husk sessions completed the 256 × 192 Veiled Face fixture in vectorized and XPU modes. Both had finite RGB and alpha. Mean alpha was 0.53515. XPU ran 99.83% of bundled intersections and 99.92% of bundled occlusion rays on the M2. Each session used the installed transport library and one Houdini TBB, tbbmalloc and OIDN set. CPU rendering remains the default.

## Switch back

Close Houdini and any MoonRay renders first. This command preserves the current build under the build folder when it restores the prior install.

~~~sh
old=/Applications/MoonRay/installs/openmoonray-before-veiled-20261227-202340; live=/Applications/MoonRay/installs/openmoonray; held="$HOME/coding/moonray-build/veiled-face/promotion/rolled-back-new"; test -d "$old" && test -d "$live" && test ! -e "$held" && mv "$live" "$held" && mv "$old" "$live"
~~~

Later panel fixes and art work stay outside the installed directory.
