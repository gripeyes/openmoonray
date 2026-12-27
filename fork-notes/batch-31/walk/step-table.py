from pathlib import Path
print("case mode frame mcrt_s mean center peak steps exits nulls setup_ns trace_ns finish_ns setup_ns_step trace_ns_step finish_ns_step")
for p in sorted(Path('profile').glob('*.done')):
 a=p.read_text().split()
 print(*a,*(round(int(n)/int(a[7]),1) for n in a[10:]))
