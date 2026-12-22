"""python run_weka.py Game_Master.csv /path/to/weka.jar output_dir
The jar argument may also be a Java classpath containing Weka and its dependencies.
"""
from pathlib import Path
import sys
import subprocess
import pandas as pd

def main():
    if len(sys.argv) != 4:
        raise SystemExit(__doc__)
    master = Path(sys.argv[1]).resolve()
    jar = sys.argv[2]
    out = Path(sys.argv[3]).resolve()
    out.mkdir(parents=True, exist_ok=True)
    inputs = out / "local_input"
    subprocess.run([sys.executable, str(Path(__file__).resolve().parent.parent / "prepare.py"),
                    str(master), str(inputs)], check=True)
    data = pd.read_csv(master)
    features = [c for c in data if c.startswith(("genres_", "themes_", "game_modes_", "player_perspectives_"))]
    a = data.loc[data.Avg_viewers_m0.notna(), features + ["Avg_viewers_m0"]]
    with (inputs / "release.arff").open("w", encoding="utf-8") as f:
        f.write("@relation release\n")
        for c in features:
            f.write(f"@attribute {c} {{no,yes}}\n")
        f.write("@attribute Avg_viewers_m0 numeric\n@data\n")
        a.to_csv(f, header=False, index=False, na_rep="?")
    targets = {"release": "release.arff", "next": "RQ1_1_Viewer_Numeric.arff",
               "duration": "RQ1_2_Listing_Duration.arff"}
    for name, filename in targets.items():
        for method in ["CorrelationAttributeEval", "ReliefFAttributeEval"]:
            cmd = ["java", "-Xmx1g", "-cp", jar, "weka.attributeSelection." + method,
                   "-i", str(inputs / filename), "-c", "last", "-s", "weka.attributeSelection.Ranker"]
            r = subprocess.run(cmd, capture_output=True, text=True, check=True)
            if "Ranked attributes:" not in r.stdout:
                raise RuntimeError(r.stdout + r.stderr)
            (out / f"{name}_{method}.txt").write_text(r.stdout, encoding="utf-8")

if __name__ == "__main__":
    main()
