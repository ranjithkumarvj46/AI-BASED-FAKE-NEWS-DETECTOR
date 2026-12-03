import json
from pathlib import Path

FILE = Path("data/history.json")
def load_history():
    FILE.parent.mkdir(exist_ok=True)
    if not FILE.exists(): return []
    try: return json.loads(FILE.read_text(encoding="utf-8"))
    except Exception: return []
def save_result(result, preview):
    items = load_history()
    safe = {k:v for k,v in result.items() if k != "signals"}
    safe["preview"] = preview
    items.insert(0, safe)
    FILE.write_text(json.dumps(items[:100], indent=2), encoding="utf-8")
def clear_history():
    FILE.parent.mkdir(exist_ok=True)
    FILE.write_text("[]", encoding="utf-8")
