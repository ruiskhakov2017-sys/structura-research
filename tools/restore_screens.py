"""Restore only the documented JPEGs of the STRUCTURA marketing research."""
import argparse
import csv
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
import zipfile

ROOT = Path(__file__).resolve().parents[1]
REPO = "ruiskhakov2017-sys/structura-research"
TAG = "research-2026-12-13"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def validate(value, message):
    if not value:
        raise ValueError(message)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--from-dir", type=Path, default=ROOT / "local-archives")
    parser.add_argument("--download", action="store_true", help="Download missing archives via authenticated GitHub CLI")
    parser.add_argument("--verify-only", action="store_true", help="Check all archives without extracting")
    args = parser.parse_args()
    manifest = json.loads((ROOT / "manifests/release.json").read_text(encoding="utf-8"))
    validate((manifest["repository"], manifest["release"]) == (REPO, TAG), "Unexpected source")
    plans = {}
    seen = set()
    with (ROOT / "manifests/screens.csv").open("r", encoding="utf-8-sig", newline="") as stream:
        for record in csv.DictReader(stream):
            dest = PurePosixPath(record["path"])
            validate(dest.parts[:3] in [("sources", "marketing", "v1"), ("sources", "marketing", "v2")]
                     and ".." not in dest.parts and dest.suffix == ".jpg"
                     and not re.search(r"[\\:]", str(dest)), dest)
            out = ROOT.joinpath(*dest.parts)
            validate(out.resolve() == out and out not in seen, out)
            seen.add(out)
            digest = record["sha256"]
            validate(re.fullmatch(r"[a-f0-9]{64}", digest), digest)
            plans.setdefault(record["package"], {}).setdefault(digest, []).append((out, int(record["bytes"])))
    validate(len(seen) == manifest["files"], "Wrong file count")
    validate(sum(map(len, plans.values())) == manifest["unique"], "Wrong image count")
    restored = 0
    for part in manifest["assets"]:
        name = part["name"]
        validate(re.fullmatch(r"screens-[0-9]{2}\.zip", name), name)
        archive = args.from_dir.resolve() / name
        if not archive.exists() and args.download:
            archive.parent.mkdir(parents=True, exist_ok=True)
            subprocess.run(["gh", "release", "download", TAG, "--repo", REPO,
                            "--pattern", name, "--dir", str(archive.parent)], check=True)
        if not archive.is_file():
            raise SystemExit(f"Missing {archive}. Use --download or --from-dir PATH.")
        validate(archive.stat().st_size == part["size"] and sha(archive.read_bytes()) == part["sha256"], name)
        files = plans.pop(name)
        with zipfile.ZipFile(archive) as source:
            validate(len(source.infolist()) == len(files) == part["images"], name)
            for digest, paths in files.items():
                data = source.read(digest + ".jpg")
                validate(sha(data) == digest and data.startswith(b"\xff\xd8\xff") and data.endswith(b"\xff\xd9"), digest)
                for out, size in paths:
                    validate(len(data) == size, out)
                    if args.verify_only:
                        continue
                    if out.exists():
                        validate(sha(out.read_bytes()) == digest, f"Existing file differs, stopped at {out}")
                        continue
                    out.parent.mkdir(parents=True, exist_ok=True)
                    with out.open("xb") as target:
                        target.write(data)
                    restored += 1
        print(f"{name} OK", flush=True)
    validate(not plans, "Missing package")
    print(f"Checked {manifest['unique']} distinct images for {len(seen)} paths. Wrote {restored} files.")


if __name__ == "__main__":
    main()

