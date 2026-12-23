"""Append prerelease-month fields without modifying the existing master.
Usage: python extend_master.py /path/to/Game_Master /path/to/output
Uses Python standard library only.
"""
import csv
import sys
from pathlib import Path
from decimal import Decimal
from collections import Counter
from shutil import copyfile

root, out = map(Path, sys.argv[1:3])
assert root.resolve() != out.resolve(), "Use a new output directory."
out.mkdir(parents=True, exist_ok=True)

def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.reader(f))

def write_csv(path, rows):
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        csv.writer(f).writerows(rows)

def decimal_string(value):
    return format(Decimal(value).normalize(), "f") if value else ""

header, *rows = read_csv(root / "Game_Master.csv")
assert len(header) == 287 and len(rows) == 1115
assert len({r[0] for r in rows}) == len(rows)
assert header[0:3] == ["igdb_id", "release_year", "release_month"]

with (root / "audit/listed_months.csv").open(encoding="utf-8-sig", newline="") as f:
    audit = list(csv.DictReader(f))
assert len({(r["review_igdb_id"],r["offset"]) for r in audit}) == len(audit)
prior = {r["review_igdb_id"]:r for r in audit if int(r["offset"]) == -1}
extra = {}
for r in rows:
    game, year, month = r[:3]
    prior_month = int(year) * 12 + int(month) - 1
    known = 2016 * 12 + 1 <= prior_month <= 2024 * 12 + 9
    record = prior.get(game)
    assert known or record is None
    if record:
        assert (int(record["ym"][:4])*12+int(record["ym"][5:7])) == prior_month
    listed = str(int(record is not None)) if known else ""
    viewers = decimal_string(record["Avg_viewers"]) if record and record["conflict"] == "0" else ""
    extra[game] = [listed, viewers]

new_fields = ["m_minus_1", "Avg_viewers_m_minus_1"]
assert Counter(x[0] for x in extra.values()) == {"1":63,"0":1040,"":12}
assert sum(bool(x[1]) for x in extra.values()) == 63
write_csv(out / "Game_Master_v2.csv", [header + new_fields] + [r + extra[r[0]] for r in rows])

source = (root / "Game_Master.arff").read_text(encoding="utf-8").splitlines()
data_index = source.index("@data")
attributes = [line.split()[1] for line in source[:data_index] if line.startswith("@attribute ")]
assert attributes == header and len(source[data_index+1:]) == len(rows)
arff_rows = source[data_index+1:]
assert [x.split(",")[0] for x in arff_rows] == [r[0] for r in rows]
# Retain original textual representation of each data row, including old missing values.
new_data = [line + "," + ",".join(x or "?" for x in extra[r[0]]) for line,r in zip(arff_rows, rows)]
assert all(a.rsplit(",",2)[0]==b for a,b in zip(new_data,arff_rows))
new_header = ["@relation Game_Master_v2"] + source[1:data_index] + [f"@attribute {n} numeric" for n in new_fields]
(out / "Game_Master_v2.arff").write_text("\n".join(new_header + ["@data"] + new_data)+"\n", encoding="utf-8")
fields = read_csv(root / "Fields.csv")
assert len(fields) == 288 and [r[1] for r in fields[1:]] == header
fields += [
    ["288","m_minus_1","Twitch 上榜","IGDB 首發前一個日曆月：1=進前200，0=未上榜，?=榜單不可觀察","numeric","12"],
    ["289","Avg_viewers_m_minus_1","Twitch 各月","IGDB 首發前一個日曆月的平均觀看人數，只有榜單觀測數值才填入；未上榜及未知均不補零","numeric","1052"],
]
write_csv(out / "Fields_v2.csv",fields)
copyfile(root/"Game_Key.csv",out/"Game_Key.csv")

idx = header.index("Avg_viewers_m0")
pairs = [(extra[r[0]][1],r[idx]) for r in rows if extra[r[0]][1] and r[idx]]
assert idx+1==124 and len(pairs)==62
print("Verified: 1115 rows, 287 original columns unchanged, 289 total.")
print("Pre-release observed status:",Counter(x[0] for x in extra.values()))
print("Pre-release viewers available:",sum(bool(x[1]) for x in extra.values()))
print("Both numerical fields available:",len(pairs))
