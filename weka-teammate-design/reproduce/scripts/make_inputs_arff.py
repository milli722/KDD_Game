import pandas as pd
def arff(path, relation, df, nominal):
    q = lambda v: "'" + str(v).replace("'", "\\'") + "'"
    lines = [f"@relation {relation}", ""]
    for c in df:
        lines.append(f"@attribute {c} " + ("{" + ",".join(map(q, nominal[c])) + "}" if c in nominal else "numeric"))
    lines += ["", "@data"]
    for row in df.itertuples(index=False):
        lines.append(",".join("?" if pd.isna(v) else q(v) if c in nominal else repr(float(v)) if float(v) % 1 else str(int(v)) for c, v in zip(df, row)))
    path.write_text("\n".join(lines) + "\n", encoding="ascii", newline="\n")
