"""Standalone tests with a fake renderer and oiiotool. No MoonRay install needed."""

import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


TOOLS = Path(__file__).resolve().parent
RENDERER = r'''
import pathlib, struct, sys, time
args = sys.argv[1:]
mode = args[args.index('-exec_mode') + 1]
out = pathlib.Path(args[args.index('-out') + 1])
scenario = pathlib.Path(args[args.index('-in') + 1]).read_text()
if 'slow' in scenario:
    time.sleep(20)
if mode == 'metal':
    print('Native Metal requested. Each frame falls back to xpu if the scene needs it.')
    if 'refusal' in scenario:
        print('Native Metal cannot draw this scene exactly, using xpu: test feature')
    if 'failed-native' in scenario:
        print('Native Metal stopped, starting again with xpu: test feature')
    if 'missing-native' not in scenario:
        print('Native Metal finished in 1.0 s')
    elapsed = '00:00:10.000'
else:
    print('Executing a vectorized render since execution mode was set to vector.')
    elapsed = '00:00:20.000'
if 'missing-time' not in scenario:
    print('00:00:00    1.0 GB | Total time = ' + elapsed)
if 'missing-image' not in scenario:
    reference = 'pixel_samples' in args
    width, height = (1, 2) if 'tall' in out.name else (2, 1)
    green = 1.0 if reference else 1.25
    if 'zero-noise' in out.name:
        green = 1.0
    if 'nan' in out.name:
        green = float('nan')
    out.write_bytes(f'PF\n{width} {height}\n-1\n'.encode() + struct.pack('<6f', 1, green, 1, 1, green, 1))
print('Wrote ' + str(out))
if 'failed-exit' in scenario:
    sys.exit(7)
'''
OIIO = r'''
import shutil, sys
shutil.copyfile(sys.argv[1], sys.argv[-1])
'''


class EqualQualityTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.work = Path(self.temp.name)
        binary_dir = self.work / "runtime" / "bin"
        binary_dir.mkdir(parents=True)
        self.renderer = binary_dir / "moonray"
        self.make_program(self.renderer, RENDERER)
        self.make_program(binary_dir / "oiiotool", OIIO)
        self.scene = self.work / "scene.rdla"
        self.scene.write_text("-- test scene\n")
        self.env = dict(os.environ, PATH=f"{binary_dir}{os.pathsep}{os.environ['PATH']}")
        self.env.pop("NATIVE_INPUTS", None)

    def make_program(self, path, source):
        path.write_text(f"#!{sys.executable}\n{source}")
        path.chmod(0o700)

    def call(self, script, *args):
        return subprocess.run([sys.executable, str(TOOLS / script), *map(str, args)],
                              cwd=self.work, env=self.env, text=True, capture_output=True, timeout=8)

    def provenance(self, action, stem, mode="vectorized", args=()):
        options = ["--timeout", "1"] if action == "run" else []
        return self.call("provenance.py", action, *options, stem, self.scene, mode, self.renderer, *args)

    def successful_render(self, stem, mode="vectorized", args=()):
        result = self.provenance("run", stem, mode, args)
        self.assertEqual(result.returncode, 0, result.stderr)

    def quality(self, *stems):
        return self.call("equal_quality.py", "ref.exr", *stems)

    def reference(self):
        self.successful_render("ref", args=("-scene_var", "pixel_samples", "14"))

    def test_equal_quality_uses_total_time_for_both_modes(self):
        self.reference()
        self.successful_render("cpu")
        self.successful_render("gpu", "metal")
        result = self.quality("cpu", "gpu")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("total time  20.00 s  speed at equal quality 1.00x", result.stdout)
        self.assertIn("total time  10.00 s  speed at equal quality 2.00x", result.stdout)

    def test_rejects_fallback_and_missing_native_completion(self):
        for scenario, diagnostic in (("refusal", "fell back"), ("failed-native", "fell back"),
                                     ("missing-native", "does not confirm")):
            with self.subTest(scenario=scenario):
                self.scene.write_text(scenario)
                result = self.provenance("run", "gpu", "metal")
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(diagnostic, result.stderr)
                self.assertFalse((self.work / "gpu.exr").exists())
                self.assertFalse((self.work / "gpu.provenance.json").exists())

    def test_failed_or_incomplete_runs_never_publish_provenance(self):
        scenarios = {"failed-exit": "status 7", "missing-image": "missing or empty file",
                     "missing-time": "expected one renderer Total time", "slow": "timed out"}
        for scenario, diagnostic in scenarios.items():
            with self.subTest(scenario=scenario):
                self.scene.write_text("-- test scene\n")
                self.successful_render("cpu")
                self.scene.write_text(scenario)
                result = self.provenance("run", "cpu")
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(diagnostic, result.stderr)
                self.assertFalse((self.work / "cpu.exr").exists())
                self.assertFalse((self.work / "cpu.provenance.json").exists())

    def test_cache_rejects_changed_settings_scene_asset_executable_and_products(self):
        asset = self.work / "image.exr"
        asset.write_bytes(b"first")
        self.scene.write_text('foo = "image.exr"\n')
        self.successful_render("cpu")
        self.assertEqual(self.provenance("check", "cpu").returncode, 0)
        changed = self.provenance("check", "cpu", args=("-scene_var", "pixel_samples", "8"))
        self.assertIn("arguments or runtime changed", changed.stderr)
        for path in (self.scene, asset, self.renderer, self.work / "cpu.exr", self.work / "cpu.log"):
            with self.subTest(path=path.name):
                original = path.read_bytes()
                path.write_bytes(original + b"\n")
                self.assertNotEqual(self.provenance("check", "cpu").returncode, 0)
                path.write_bytes(original)
                self.assertEqual(self.provenance("check", "cpu").returncode, 0)

    def test_cache_rejects_updated_staged_library(self):
        lib = self.renderer.parent.parent / "lib"
        lib.mkdir()
        runtime = lib / "libmoonray.dylib"
        runtime.write_bytes(b"build one")
        self.successful_render("cpu")
        runtime.write_bytes(b"build two")
        self.assertNotEqual(self.provenance("check", "cpu").returncode, 0)

    def test_nested_oidn_and_render_destinations(self):
        lib = self.renderer.parent.parent / "lib/oidn-2.5.1/lib"
        lib.mkdir(parents=True)
        device = lib / "device.dylib"
        device.write_bytes(b"one")
        self.scene.write_text('RenderOutput("/var"){["file_name"]="output.exr"}')
        self.successful_render("cpu")
        (self.work / "output.exr").write_bytes(b"result")
        self.assertEqual(self.provenance("check", "cpu").returncode, 0)
        device.write_bytes(b"two")
        self.assertNotEqual(self.provenance("check", "cpu").returncode, 0)

    def test_quality_rejects_missing_or_mismatched_comparison_inputs(self):
        self.reference()
        self.successful_render("cpu")
        (self.work / "cpu.provenance.json").unlink()
        result = self.quality("cpu")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("unverified render", result.stderr)
        self.assertEqual(result.stdout, "")
        self.scene.write_text("-- changed scene\n")
        self.successful_render("cpu")
        result = self.quality("cpu")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("different scene inputs", result.stderr)

    def test_quality_rejects_invalid_pixels_without_partial_results(self):
        self.reference()
        self.successful_render("cpu")
        for stem, diagnostic in (("tall", "image dimensions"), ("nan", "nonfinite pixels"),
                                 ("zero-noise", "nonzero image error")):
            with self.subTest(stem=stem):
                self.successful_render(stem)
                result = self.quality("cpu", stem)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(diagnostic, result.stderr)
                self.assertEqual(result.stdout, "")


if __name__ == "__main__":
    unittest.main()
