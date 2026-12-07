import json
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent
csv_path = ROOT / "data" / "internships.csv"
json_path = ROOT / "data" / "dataset.json"
required = ["internship_id", "company", "role", "skills_required", "mode", "city", "stipend", "deadline"]

df = pd.read_csv(csv_path)
missing = [column for column in required if column not in df.columns]
if missing:
    raise ValueError(f"CSV is missing required columns: {missing}")
df = df[required].drop_duplicates(subset=["internship_id"])
df["stipend"] = pd.to_numeric(df["stipend"], errors="coerce").fillna(0).astype(int)
df["deadline"] = pd.to_datetime(df["deadline"], errors="coerce").dt.strftime("%Y-%m-%d")
df = df.dropna(subset=["deadline"])
json_path.parent.mkdir(parents=True, exist_ok=True)
json_path.write_text(json.dumps(df.to_dict(orient="records"), indent=2), encoding="utf-8")
print(f"Created {json_path} with {len(df)} records.")
