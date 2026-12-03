import json
import os
import glob

BANK_DIR = "question-bank"
MANIFEST_PATH = os.path.join(BANK_DIR, "manifest.json")

DEFAULT_WEIGHTS = {
    "Security Principles": 0.26,
    "Business Continuity, DR & Incident Response": 0.10,
    "Access Controls Concepts": 0.22,
    "Network Security": 0.24,
    "Security Operations": 0.18,
}

existing_weights = {}
exam_title = "ISC2 Certified in Cybersecurity (CC)"

if os.path.exists(MANIFEST_PATH):
    try:
        with open(MANIFEST_PATH, "r", encoding="utf-8") as f:
            prev = json.load(f)
        if isinstance(prev, dict):
            if isinstance(prev.get("exam_title"), str) and prev["exam_title"].strip():
                exam_title = prev["exam_title"].strip()
            for item in prev.get("domains", []):
                if isinstance(item, dict) and item.get("name") and isinstance(item.get("weight"), (int, float)):
                    existing_weights[item["name"]] = float(item["weight"])
    except Exception:
        pass

domain_entries = {}
json_files = sorted(glob.glob(os.path.join(BANK_DIR, "*.json")))

for path in json_files:
    if os.path.abspath(path) == os.path.abspath(MANIFEST_PATH):
        continue
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception as exc:
        print(f"Skipping invalid JSON {path}: {exc}")
        continue

    if not isinstance(data, list):
        print(f"Skipping non-array JSON {path}")
        continue

    rel_path = path.replace(os.sep, "/")
    counts_by_domain = {}
    for q in data:
        if isinstance(q, dict):
            dname = str(q.get("domain") or "Uncategorized").strip() or "Uncategorized"
            counts_by_domain[dname] = counts_by_domain.get(dname, 0) + 1

    if not counts_by_domain:
        continue

    for dname, cnt in counts_by_domain.items():
        key = (dname, rel_path)
        if key not in domain_entries:
            weight = existing_weights.get(dname, DEFAULT_WEIGHTS.get(dname, 0.0))
            domain_entries[key] = {
                "name": dname,
                "weight": weight,
                "file": rel_path,
                "question_count": 0,
            }
        domain_entries[key]["question_count"] += cnt

manifest = {
    "exam_title": exam_title,
    "domains": list(domain_entries.values()),
}

with open(MANIFEST_PATH, "w", encoding="utf-8") as f:
    json.dump(manifest, f, indent=2, ensure_ascii=False)
    f.write("\n")

print(f"Updated {MANIFEST_PATH} with {len(manifest['domains'])} domain entries.")
