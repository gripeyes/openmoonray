# Metal test kit
Runs a scratch build of `librendering_rt` with Metal inside the installed `moonray`. Reads the install, never writes to it. The install itself has no Metal code.

Setup once (about 200 MB, delete afterwards):

    export KIT_WORK=<scratch folder>; mkdir -p $KIT_WORK/src $KIT_WORK/run $KIT_WORK/o
    git -C <moonray submodule> archive 09665be include lib/rendering lib/common | tar x -C $KIT_WORK/src

`09665be` is the commit that matches the installed build. Never symlink an output folder into the install.

- `rt.sh <rt source> <out>`: builds the library and `default.metallib` in about 10 s. `<rt source>` is `moonray/moonray/lib/rendering/rt`.
- `sc.py <out.rdla> <kind> [res] [spp]`: scenes `small mesh dense prims inst nest minst motion side link linkrecv linkcomp cv<type><subtype>[m]`. `spp` is squared by MoonRay: 16 means 256 samples.
- `run.sh <build> <scene> <out> vectorized|xpu`: one render, `TH` sets threads. Start it directly, `nice` and `env` drop the library variables.
- `chk.py <rt source> <copy>`, then `rt.sh` on the copy: compares every GPU shadow ray with Embree. `all.sh <build> <tag> [scenes]` runs it.
- `tim.py <rt source> <copy>`, then `rt.sh`: GPU busy time, thread waiting time, queueing.
- `df.py ref.exr test.exr`: picture difference. Vector mode itself varies between runs (rms 0.9 to 1.7 percent on the test scenes), so compare against that.

`u.rdla`, `p.rdla`, `a.rdla`: the scalar against vector scenes (uniform sphere, primitives, adaptive sphere).
