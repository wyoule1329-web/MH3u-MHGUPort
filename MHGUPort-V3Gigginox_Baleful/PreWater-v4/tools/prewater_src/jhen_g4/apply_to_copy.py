"""Create a separate mod ZIP without modifying the original. Python 3.9+."""
import hashlib
import json
import shutil
import sys
import zipfile
from pathlib import Path

base = Path(__file__).resolve().parent

def sha(data):
    return hashlib.sha256(data).hexdigest()

def apply(original, output):
    if output.exists():
        raise SystemExit("Choose a new output filename.")
    manifest = json.loads((base / "manifest.json").read_text())
    dependencies = json.loads((base / "base-checks.json").read_text())
    with zipfile.ZipFile(original) as z:
        names = set(z.namelist())
        existing = [k[:-len("exefs/subsdk1")] for k in names if k.endswith("/exefs/subsdk1")]
        if len(existing) != 1:
            raise SystemExit("Expected one MH3uV2 mod folder.")
        root = existing[0]
        if len(names) != len(z.infolist()) or any(
                not k.startswith(root) or ".." in k.split("/") or "\\" in k
                or ":" in k or k.startswith("/") for k in names):
            raise SystemExit("Unexpected ZIP layout.")
        required = {**dependencies, **{k:d["before"] for k,d in manifest.items() if d["before"]}}
        for key, expected in required.items():
            if root + key not in names or sha(z.read(root + key)) != expected:
                raise SystemExit("Wrong build, missing file or changed dependency: " + key)
        for key, d in manifest.items():
            if not d["before"] and root + key in names:
                raise SystemExit("File conflict: " + key)
            if sha((base / "Patch" / key).read_bytes()) != d["after"]:
                raise SystemExit("Patch checksum mismatch: " + key)
        dst = "MH3uV2 - PreWater v4 Jhen Mohran G4 v6/"
        keep = {i.filename[len(root):]:i for i in z.infolist()
                if not i.is_dir() and i.filename[len(root):] not in manifest}
        print("Base files verified. Writing", output, flush=True)
        with zipfile.ZipFile(output, "x", zipfile.ZIP_STORED, allowZip64=True) as w:
            for key, info in keep.items():
                with z.open(info) as reader, w.open(dst + key, "w", force_zip64=info.file_size >= 2**30) as writer:
                    shutil.copyfileobj(reader, writer, 1024**2)
            for key in manifest:
                w.write(base / "Patch" / key, dst + key)
    with zipfile.ZipFile(output) as t:
        if t.testzip() is not None or len(t.infolist()) != len(keep) + len(manifest):
            raise SystemExit("Output ZIP failed verification.")
        for key, original_info in keep.items():
            copied = t.getinfo(dst + key)
            if (copied.file_size, copied.CRC) != (original_info.file_size, original_info.CRC):
                raise SystemExit("Copy failed verification: " + key)
        for key,d in manifest.items():
            if sha(t.read(dst + key)) != d["after"]:
                raise SystemExit("Output verification failed: " + key)
    print("Verified",output)
if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit('Usage: python apply_to_copy.py "MH3uV2.zip" "Jhen.zip"')
    apply(Path(sys.argv[1]), Path(sys.argv[2]))
