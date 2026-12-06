"""Verify complete candidate coverage and reject incomplete or tampered approval manifests."""
import hashlib
import json
from pathlib import Path
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "qualification"))
from verify_release import check_archives, verify_bench_acceptance

candidate = Path(sys.argv[1])
commit = json.loads((candidate / "SOURCE.json").read_text())["source_commit"]
assert json.loads((candidate / "SOURCE.json").read_text())["bench_option"] == "B0.1"
from zipfile import ZipFile
with ZipFile(next(candidate.glob("*-donor_bench.zip"))) as bench:
    required = {"BENCH.md", "BENCH-HARNESS.csv", "bench-tray.stl", "bench-tray.step",
                "firmware/firmware.factory.bin", "firmware/firmware.ota.bin", "firmware/firmware.sha256",
                "BOM.csv", "CPL.csv", "Gerber-Excellon.zip", "assembly.step"}
    assert required <= set(bench.namelist())
original = (candidate / "SHA256SUMS").read_bytes()
sha = lambda data: hashlib.sha256(data).hexdigest()
option = check_archives(candidate, commit, sha(original))
verify_bench_acceptance(None, {})
for bad in ({}, {"revision": "B0.1"}, {"revision": "B0.1", "result": "passed", "evidence_reference": " "}):
    try:
        verify_bench_acceptance(option, {"bench_qualification": bad})
    except ValueError:
        continue
    raise AssertionError("bench qualification accepted without a physical evidence reference")
verify_bench_acceptance(option, {"bench_qualification": {"revision": "B0.1", "result": "passed",
                                                        "evidence_reference": "synthetic release-gate test"}})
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
