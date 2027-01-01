import argparse, os, pathlib, shutil, subprocess, sys
P=pathlib.Path
root=P(__file__).resolve().parent
ap=argparse.ArgumentParser()
ap.add_argument("--new", required=True, type=P, help="staged MoonRay prefix")
ap.add_argument("--old", default=P("/Applications/MoonRay/installs/openmoonray"), type=P)
ap.add_argument("--label", choices=["old-scalar", "new-scalar", "new-vectorized", "new-xpu"])
ap.add_argument("--timeout", type=int, default=180)
a=ap.parse_args()
out=root/"results"
out.mkdir(exist_ok=True)
failed=False
for label,prefix,mode in [("old-scalar",a.old,"scalar"),("new-scalar",a.new,"scalar"),("new-vectorized",a.new,"vectorized"),("new-xpu",a.new,"xpu")]:
 if a.label and label!=a.label:
  continue
 prefix=prefix.resolve()
 tasks=subprocess.check_output(["ps","-Ao","%cpu,command"],text=True)
 busy=any(float(row.split(None,1)[0])>5 and any(name in row for name in ("SpektraSynthetic","painterly-ofx"))
          for row in tasks.splitlines()[1:] if row.strip())
 if busy:
  raise SystemExit("Deferred while SpektraSynthetic is active")
 env={"HOME":str(P.home()),"PATH":"/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin",
      "TMPDIR":str(out),"REZ_MOONRAY_ROOT":str(prefix),"RDL2_DSO_PATH":str(prefix/"rdl2dso"),
      "MOONRAY_CLASS_PATH":str(prefix/"shader_json"),"ARRAS_SESSION_PATH":str(prefix/"sessions"),
      "DYLD_LIBRARY_PATH":str(prefix/"lib"),"DYLD_PRINT_LIBRARIES":"1"}
 if label.startswith("new"):
  env["DYLD_LIBRARY_PATH"]=str(root/"tbb")+":"+env["DYLD_LIBRARY_PATH"]
 cmd=[str(prefix/"bin/moonray"),"-info","-threads","4","-exec_mode",mode,"-in",str(root/"scene.rdla"),"-out",str(out/(label+".exr"))]
 image=out/(label+".exr")
 if image.exists(): raise SystemExit("Results already exist; use a fresh results directory")
 try:
  with (out/(label+".log")).open("w") as log:
   r=subprocess.run(cmd,env=env,cwd=out,stdout=log,stderr=subprocess.STDOUT,timeout=a.timeout)
  print(label,"exit",r.returncode, "image",image.exists(),flush=True)
  if r.returncode or not image.exists():
   failed=True
   continue
  logtext=(out/(label+".log")).read_text(errors="replace")
  probe=[line for line in logtext.splitlines() if "dyld[" in line and "librendering_rt.dylib" in line]
  if not any(str(prefix)+"/lib/" in line for line in probe) or (
      label.startswith("new") and str(a.old.resolve())+"/" in logtext):
   print(label,"renderer library did not resolve exclusively to expected prefix",flush=True)
   failed=True
  if str(prefix) not in logtext:
   print(label,"missing prefix in loader log",flush=True)
   failed=True
  oiio=shutil.which("oiiotool") or "/Applications/MoonRay/installs/bin/oiiotool"
  if oiio:
   check=subprocess.run([oiio,str(image),"--stats"],capture_output=True,text=True,timeout=30)
   (out/(label+".stats")).write_text(check.stdout+check.stderr)
   import re
   if check.returncode or re.search(r'(?i)nan\s*count:\s*[1-9]|inf\s*count:\s*[1-9]',check.stdout):
    print(label,"image statistics failed",flush=True)
    failed=True
 except subprocess.TimeoutExpired:
  print(label,"timed out",flush=True)
  failed=True

sys.exit(1 if failed else 0)
