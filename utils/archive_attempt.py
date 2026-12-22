"""
archive_attempt.py  -  put a finished or abandoned experiment "away" without losing it.

What it does
  * moves the notebooks, logs, data and reports of ONE experiment into  archive/<ARCHIVE_NAME>/
    (keeping the same folder layout, so nothing is renamed and everything can be restored)
  * writes archive/<ARCHIVE_NAME>/README.md  (what, why, what moved, how to restore)
  * adds one line to archive/INDEX.md        (the list of all archived experiments)
  * never deletes anything and never overwrites anything

Usage (run from anywhere inside the project; close the notebooks and stop their kernels first):
    python utils/archive_attempt.py --dry-run          # only show what WOULD move
    python utils/archive_attempt.py                    # do it
    python utils/archive_attempt.py --restore          # put everything back where it was

To archive a different experiment later, edit only the block between the two ===== lines.
"""
import argparse, json, shutil, sys, datetime, os
from pathlib import Path

# ===================== EDIT THIS BLOCK FOR EACH ARCHIVE =====================
ARCHIVE_NAME = "task1_attempt1_stylometry"
SHORT_DESC = "First Task 1 attempt: stylometric fingerprint (notebook 04) and simple version (notebook 05)"
WHY = ("Replaced by notebooks 04a_feature_extraction and 04b_fingerprint_analysis. Kept as a record of the first attempt "
       "(task requirement: keep all experiments). Archived so its outputs cannot mix with the new notebooks, which write to "
       "the same folders (data/processed/<DS>/features, reports/<DS>/task1_fingerprint) and read the same feature cache "
       "(data/interim/<DS>/features_cache.csv).")
DATASETS = ["v2_scene_crop", "v2_scene_crop_dry"]          # {DS} is replaced by each of these
PATHS = [
    "notebooks/04_task1_fingerprint.ipynb",
    "notebooks/05_task1_simple.ipynb",
    "logs/04_task1_fingerprint.log",
    "logs/05_task1_simple.log",
    "data/processed/{DS}/features",
    "data/processed/{DS}/manifest_task1.json",
    "data/interim/{DS}/features_cache.csv",
    "reports/{DS}/task1_fingerprint",
    "reports/{DS}/task1_simple",
]
# ============================================================================


def find_root():
    for start in (Path.cwd(), Path(__file__).resolve().parent):
        for cand in [start.resolve(), *start.resolve().parents]:
            if (cand / "utils" / "logger.py").exists():
                return cand
    sys.exit("Could not find the project root (the folder that contains utils/logger.py).")

def size_of(p: Path) -> int:
    return p.stat().st_size if p.is_file() else sum(f.stat().st_size for f in p.rglob("*") if f.is_file())
def human(n):
    for u in ("B", "KB", "MB", "GB"):
        if n < 1024 or u == "GB": return f"{n:.0f} {u}" if u == "B" else f"{n:.1f} {u}"
        n /= 1024
def expand():
    seen, out = set(), []
    for pat in PATHS:
        for ds in (DATASETS if "{DS}" in pat else [None]):
            rel = pat.format(DS=ds) if ds else pat
            if rel not in seen: seen.add(rel); out.append(rel)
    return out
def prune_empty_parents(root: Path, p: Path):
    for parent in p.parents:
        if parent == root or root not in parent.parents: break
        try: parent.rmdir()
        except OSError: break

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true"); ap.add_argument("--restore", action="store_true")
    a = ap.parse_args()
    root = find_root(); arch = root / "archive" / ARCHIVE_NAME; rec_path = arch / "moved_paths.json"
    print(f"project root: {root}\narchive     : {arch.relative_to(root)}\n")

    if a.restore:
        if not rec_path.exists(): sys.exit("Nothing to restore: moved_paths.json not found.")
        for rel in json.loads(rec_path.read_text(encoding="utf-8"))["moved"]:
            src, dst = arch / rel, root / rel
            if not src.exists(): print(f"  missing in archive, skipped: {rel}"); continue
            if dst.exists(): print(f"  ALREADY EXISTS, skipped:     {rel}"); continue
            if not a.dry_run: dst.parent.mkdir(parents=True, exist_ok=True); shutil.move(str(src), str(dst))
            print(f"  {'would restore' if a.dry_run else 'restored'}: {rel}")
        return

    todo, missing = [], []
    for rel in expand():
        p = root / rel
        (todo if p.exists() else missing).append(rel)
    clash = [rel for rel in todo if (arch / rel).exists()]
    if clash: sys.exit("These already exist inside the archive, stopping so nothing is overwritten:\n  " + "\n  ".join(clash))

    print("WILL MOVE" if not a.dry_run else "WOULD MOVE (dry run)")
    total = 0
    for rel in todo:
        n = size_of(root / rel); total += n; print(f"  {human(n):>9}  {rel}")
    print(f"  {'-' * 9}\n  {human(total):>9}  total\n\nnot found (fine, nothing to do): {len(missing)}")
    for rel in missing: print(f"             {rel}")
    if a.dry_run or not todo:
        print("\nNothing was changed." if a.dry_run else "\nNothing to archive."); return

    moved = []
    for rel in todo:
        src, dst = root / rel, arch / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        try: shutil.move(str(src), str(dst))
        except PermissionError:
            print(f"\nCOULD NOT MOVE {rel} (file is open). Close the notebook/Excel, stop the kernel, and run again.\nAlready moved files stay moved; running again continues.")
            break
        moved.append(rel); prune_empty_parents(root, src)

    prior = json.loads(rec_path.read_text(encoding="utf-8"))["moved"] if rec_path.exists() else []
    allmoved = sorted(set(prior) | set(moved))
    rec_path.write_text(json.dumps({"archive": ARCHIVE_NAME, "moved": allmoved, "date": datetime.date.today().isoformat()}, indent=2), encoding="utf-8")
    rows = "\n".join(f"| `{rel}` | {human(size_of(arch / rel))} |" for rel in allmoved)
    (arch / "README.md").write_text(
        f"# Archive: {ARCHIVE_NAME}\n\n**Date archived:** {datetime.date.today().isoformat()}\n\n**What this is:** {SHORT_DESC}\n\n"
        f"**Why it was archived:** {WHY}\n\n**Status:** not used any more; kept unchanged as a record.\n\n"
        f"## What is inside (same layout as the project root)\n\n| path | size |\n|---|---|\n{rows}\n\n"
        f"## What I learned / why it was replaced\n\n_(write 2-3 lines here)_\n\n"
        f"## How to restore\n\n```\npython utils/archive_attempt.py --restore\n```\n"
        f"(or copy single files back by hand; paths above are relative to the project root).\n", encoding="utf-8")
    index = root / "archive" / "INDEX.md"
    if not index.exists(): index.write_text("# Archived experiments\n\n| date | folder | what |\n|---|---|---|\n", encoding="utf-8")
    line = f"| {datetime.date.today().isoformat()} | `{ARCHIVE_NAME}/` | {SHORT_DESC} |\n"
    if line not in index.read_text(encoding="utf-8"):
        with open(index, "a", encoding="utf-8") as f: f.write(line)
    print(f"\nDone. Moved {len(moved)} items into {arch.relative_to(root)}\nNext: edit {arch.relative_to(root)}/README.md (the 'What I learned' lines), then commit.")

if __name__ == "__main__":
    main()
