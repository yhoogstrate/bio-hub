#!/usr/bin/env python3

import json
import sys
import os
import tarfile
import hashlib
import urllib.request
from tqdm import tqdm

# ── 1. load config ────────────────────────────────────────────────────────────

REQUIRED_FIELDS = ["taxons_url", "taxons_md5", "taxons_path", "taxons_idx_path"]

with open("taxons/taxons.json") as f:
    data = json.load(f)

missing = [field for field in REQUIRED_FIELDS if field not in data]
if missing:
    print(f"Missing fields: {', '.join(missing)}", file=sys.stderr)
    sys.exit(1)

# ── 2. helpers ────────────────────────────────────────────────────────────────

def download(url, dest_path):
    """Download url to dest_path with a progress bar."""
    response = urllib.request.urlopen(url)
    total = int(response.headers.get("Content-Length", 0))
    block = 8192
    with open(dest_path, "wb") as f, tqdm(
        total=total, unit="B", unit_scale=True, desc=os.path.basename(dest_path)
    ) as bar:
        while chunk := response.read(block):
            f.write(chunk)
            bar.update(len(chunk))

def read_current_md5(taxons_path):
    """Read the MD5 stored in the header of an existing taxons file."""
    if not os.path.isfile(taxons_path):
        return None
    with open(taxons_path) as f:
        for line in f:
            if line.startswith("# MD5 taxdump.tar.gz:"):
                return line[len("# MD5 taxdump.tar.gz:"):].strip()
    return None

# ── 3. fetch remote md5 ───────────────────────────────────────────────────────

md5_local = "taxdump.tar.gz.md5"
download(data["taxons_md5"], md5_local)

with open(md5_local) as f:
    remote_md5 = f.read().strip().split()[0]
os.remove(md5_local)

# ── 4. compare and update if needed ──────────────────────────────────────────

current_md5 = read_current_md5(data["taxons_path"])

if remote_md5 == current_md5:
    print(f"taxons is already up to date: {current_md5}")
    sys.exit(0)

print(f"updating taxons: {current_md5 or '[ no file present ]'} -> {remote_md5}")

# ── 5. download and extract ───────────────────────────────────────────────────

archive = "taxdump.tar.gz"
download(data["taxons_url"], archive)

tmp_path = data["taxons_path"] + ".tmp"
n = 0

with open(tmp_path, "w") as fh_w, tarfile.open(archive, "r:gz") as tar:
    for member in tar:
        if member.name == "names.dmp":
            f = tar.extractfile(member)
            for line in tqdm(f, desc="parsing names.dmp", unit=" lines"):
                fields = [col.strip() for col in line.decode("ascii").split("|")]
                if fields[3] == "scientific name":
                    fh_w.write(fields[0] + "\t" + fields[1] + "\n")
                    n += 1

os.remove(archive)

# ── 6. write final file with header ──────────────────────────────────────────

with open(tmp_path) as fh_r, open(data["taxons_path"], "w") as fh_w:
    fh_w.write(f"# MD5 taxdump.tar.gz: {remote_md5}\n")
    fh_w.write(f"# n: {n}\n")
    for line in tqdm(fh_r, desc="writing taxons", unit=" lines"):
        fh_w.write(line)


os.remove(tmp_path)
print(f"done — {n} scientific names written to {data['taxons_path']}")
