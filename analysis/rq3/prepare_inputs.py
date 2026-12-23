"""Rebuild RQ3 inputs from Game_Master.csv without changing the master.
Usage: python prepare_inputs.py /path/Game_Master.csv /path/output
Requires pandas. Labels reproduce the three Weka intervals, and binary
positive values are second, as required by the saved FP-Growth runs.
"""
from pathlib import Path
import sys
import pandas as pd

def write_arff(frame, path, levels=None):
    with path.open('w', encoding='utf-8', newline='') as f:
        f.write('@relation ' + path.stem + '\n')
        for col in frame.columns[:-1]:
            f.write(f'@attribute {col} {{no,yes}}\n')
        typ = 'numeric' if levels is None else '{' + ','.join("'" + v + "'" for v in levels) + '}'
        f.write(f'@attribute Avg_viewers_m0 {typ}\n@data\n')
        for row in frame.itertuples(index=False, name=None):
            vals = ['?' if pd.isna(v) else str(v) for v in row]
            if levels is not None:
                vals[-1] = "'" + vals[-1] + "'"
            f.write(','.join(vals) + '\n')

def main():
    d = pd.read_csv(sys.argv[1])
    out = Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    cols = [c for c in d if c.startswith(('genres_', 'themes_', 'game_modes_', 'player_perspectives_'))]
    assert len(d) == 1115 and len(cols) == 56
    mask = d.Avg_viewers_m0.notna()
    numeric = d.loc[mask, cols + ['Avg_viewers_m0']].copy()
    assert len(numeric) == 855
    levels = ['(-inf-977]', '(977-2738]', '(2738-inf)']
    labels = pd.cut(numeric.Avg_viewers_m0, [-float('inf'), 977, 2738, float('inf')], labels=levels).astype(object)
    assert labels.value_counts().to_dict() == dict.fromkeys(levels, 285)
    write_arff(numeric, out / 'RQ1_1_Release_Month_Numeric.arff')
    for filename, values, encoded in [
        ('RQ3_Heat_3class.arff', levels, labels),
        ('RQ3_High.arff', ['not_high', levels[2]], labels.where(labels == levels[2], 'not_high')),
        ('RQ3_Low.arff', ['not_low', levels[0]], labels.where(labels == levels[0], 'not_low')),
    ]:
        frame = numeric.copy()
        frame['Avg_viewers_m0'] = encoded
        write_arff(frame, out / filename, values)
    key = d.loc[mask, ['igdb_id']].copy()
    key.insert(0, 'row_no', range(1, len(key) + 1))
    key.to_csv(out / 'RQ3_row_key.csv', index=False)

if __name__ == '__main__':
    main()
