"""Build the local transfer archive from the pinned scripts and verified A/A data."""
import hashlib
import io
from pathlib import Path
import subprocess
import tarfile
import tempfile


def main():
    kit = Path(__file__).resolve().parent
    repo = kit.parents[1]
    manifest = (kit / "files.sha256").read_text(encoding="utf-8").splitlines()
    source = subprocess.check_output([
        "git", "-c", f"safe.directory={repo.as_posix()}", "-C", str(repo),
        "archive", "639522a", "scripts/finetune",
    ])
    with tarfile.open(fileobj=io.BytesIO(source)) as archive:
        files = {m.name: archive.extractfile(m).read() for m in archive if m.isfile()}
    for line in manifest:
        _, name = line.split("  ", 1)
        if name.startswith("experiments/lora-aa/data/"):
            files[name] = (repo / name).read_bytes()
    actual = [f"{hashlib.sha256(data).hexdigest()}  {name}"
              for name, data in sorted(files.items())]
    if sorted(actual) != sorted(manifest):
        raise ValueError("Input list or SHA-256 differs from files.sha256")
    with tempfile.NamedTemporaryFile(dir=kit, prefix="payload-", suffix=".tmp", delete=False) as tmp:
        path = Path(tmp.name)
    try:
        with tarfile.open(path, "w:gz") as archive:
            for name, data in sorted(files.items()):
                entry = tarfile.TarInfo(name)
                entry.size = len(data)
                archive.addfile(entry, io.BytesIO(data))
        path.replace(kit / "payload.tar.gz")
    finally:
        path.unlink(missing_ok=True)
    print(f"Verified and packed {len(files)} files")


if __name__ == "__main__":
    main()
