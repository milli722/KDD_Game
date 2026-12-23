"""核對：GUI 內跑出的結果是否等於批次結果。"""
import re, sys
from pathlib import Path
o = Path(sys.argv[1]); bad = n = 0
mat = lambda s: re.findall(r"^\s+(\d+)\s+(\d+) \|", s, re.M)
for b in sorted(o.glob("cls_*.txt")):
    g = o / "gui" / b.name[4:]
    if not g.exists(): print("no GUI output", b.name); bad += 1; continue
    n += 1
    if mat(b.read_text(encoding="utf-8")) != mat(g.read_text(encoding="utf-8")): print("DIFF", b.name); bad += 1
for h in ("zero", "missing"):
    for s in ("02", "05"):
        r = lambda p: [l.strip() for l in p.read_text(encoding="utf-8").splitlines() if "==>" in l]
        n += 1; a, b = r(o / f"apriori_{h}_0.{s}.txt"), r(o / f"gui/apriori_{h}_{s}pct.txt"); 
        if a != b: print("DIFF rules", h, s, len(a), len(b)); bad += 1
for k in (2, 3, 4, 5):
    r = lambda p: re.search(r"squared errors: ([\d.]+)", p.read_text(encoding="utf-8"))[1]
    n += 1; a, b = r(o / f"km_m0_m9_k{k}_s1.txt"), r(o / f"gui/kmeans_k{k}.txt")
    if a != b: print("DIFF km", k); bad += 1
print("checked", n, "problems", bad)
