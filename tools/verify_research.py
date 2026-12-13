"""Check the initial research snapshot offline. Reads files, never runs source material."""
import csv
from hashlib import sha256
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]


def rows(name):
    with (ROOT / "manifests" / name).open(encoding="utf-8-sig", newline="") as stream:
        yield from csv.DictReader(stream)


def check():
    files = {}
    issues = []
    for row in rows("research.csv"):
        key = row["path"]
        rel = PurePosixPath(key)
        path = ROOT.joinpath(*rel.parts)
        if rel.is_absolute() or ".." in rel.parts or "\\" in key or ":" in key or path.resolve() != path or key in files:
            raise ValueError(f"Unexpected path {key}")
        value = (int(row["bytes"]), row["sha256"])
        files[key] = value
        if not path.is_file() or path.stat().st_size != value[0] or sha256(path.read_bytes()).hexdigest() != value[1]:
            issues.append(key)
    if len(files) != 2007:
        raise ValueError("Wrong number of research files")
    print(f"Checked {len(files)} research files in Git.")
    for row in rows("screens.csv"):
        if row["path"] in files:
            raise ValueError("Duplicate path")
        files[row["path"]] = (int(row["bytes"]), row["sha256"])
    for version, total in ((1, 7587), (2, 10384)):
        source = ROOT / f"sources/marketing/extras-v{version}/Реестр_SHA256.csv"
        count = 0
        with source.open(encoding="utf-8-sig", newline="") as stream:
            reader = csv.reader(stream)
            next(reader)
            for record in reader:
                if not record or not record[0].startswith("Stage_Marketing_Research/"):
                    continue
                name, size, digest = record
                key = f"sources/marketing/v{version}/" + name.split("/", 1)[1]
                if files.get(key) != (int(size), digest.lower()):
                    issues.append(key)
                count += 1
        if count != total:
            raise ValueError("Wrong source file count")
        print(f"Marketing v{version}: compared {count} manifest entries with original checksums.")
    if issues:
        print(*issues[:30], sep="\n")
        raise SystemExit(f"Missing or changed files: {len(issues)}")
    print("OK. To check the actual JPEG archives, run restore_screens.py --verify-only.")


if __name__ == "__main__":
    check()

