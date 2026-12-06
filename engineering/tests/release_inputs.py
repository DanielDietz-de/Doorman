"""Verify complete candidate coverage and reject incomplete or tampered approval manifests."""
import hashlib
import json
from pathlib import Path
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "qualification"))
from verify_release import check_archives

candidate = Path(sys.argv[1])
commit = json.loads((candidate / "SOURCE.json").read_text())["source_commit"]
original = (candidate / "SHA256SUMS").read_bytes()
sha = lambda data: hashlib.sha256(data).hexdigest()
check_archives(candidate, commit, sha(original))
with tempfile.TemporaryDirectory() as temp:
    subset = Path(temp)
    for path in candidate.iterdir():
        if path.name != "SHA256SUMS":
            (subset / path.name).symlink_to(path.resolve())
    lines = original.splitlines(keepends=True)
    for invalid in (b"".join(lines[:-1]), original + lines[0], b"0"*64 + original[64:],
                    original.replace(b"  SOURCE.json", b"  ../SOURCE.json")):
        (subset / "SHA256SUMS").write_bytes(invalid)
        try:
            check_archives(subset, commit, sha(invalid))
        except ValueError:
            continue
        raise AssertionError("invalid candidate manifest accepted")
print("Every asset verified. Missing, duplicate, corrupt and unsafe checksum entries rejected.")
