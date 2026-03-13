"""Diagnostic: check which JSON files in data/website_docs have selectors/actions keys."""
import json
from pathlib import Path

data_path = Path("data/website_docs")
for jf in sorted(data_path.glob("**/*.json")):
    try:
        with open(jf, 'r', encoding='utf-8-sig') as f:
            probe = json.load(f)
        has_sel = isinstance(probe, dict) and 'selectors' in probe
        has_act = isinstance(probe, dict) and 'actions' in probe
        status = "LOCATOR" if (has_sel or has_act) else "GENERIC"
        print(f"  {status:8s} | selectors={has_sel} actions={has_act} | {jf.name}")
    except Exception as e:
        print(f"  ERROR    | {jf.name}: {e}")
