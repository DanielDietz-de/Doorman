"""Validate documented physical approval for a tagged, integrated prototype."""
import argparse
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[2]


def verify(candidate, tag):
    if not re.fullmatch(r"siedle-s0\.1-prototype\.[1-9][0-9]*", tag):
        raise ValueError("use a numbered S0.1 prototype tag")
    current = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    source = json.loads((candidate / "SOURCE.json").read_text())
    if source["source_commit"] != current or source["design"] != "S0.1":
        raise ValueError("candidate differs from tagged source")
    record = json.loads((ROOT / "engineering/qualification/physical.json").read_text())
    tested = record["tested_commit"]
    if not re.fullmatch(r"[a-f0-9]{40}", tested) or record["issue"] != 3:
        raise ValueError("invalid physical qualification identity")
    for field in ("verified_handset", "pcb_revision", "evidence_reference", "operator_approval_reference"):
        if not isinstance(record.get(field), str) or not record[field].strip():
            raise ValueError(f"missing reviewed qualification field {field}")
    if record.get("result") != "passed" or record.get("scope") != "prototype":
        raise ValueError("physical acceptance for a prototype is required")
    subprocess.run(["git", "merge-base", "--is-ancestor", tested, current], cwd=ROOT, check=True)
    subprocess.run(["git", "diff", "--exit-code", tested, current, "--", ".",
                    ":(exclude)engineering/qualification/physical.json"], cwd=ROOT, check=True)
    subprocess.run(["sha256sum", "--strict", "--check", "SHA256SUMS"], cwd=candidate, check=True)
    expected = {"core_board", "extension_audio", "handset_adapter", "mechanics", "firmware", "home-assistant", "verification"}
    names = {p.name for p in candidate.iterdir()}
    wanted = {f"Doorman-S3-S0.1-{current[:12]}-{name}.zip" for name in expected} | {"SHA256SUMS", "SOURCE.json"}
    if names != wanted:
        raise ValueError("incomplete or unexpected candidate archive set")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("candidate", type=Path)
    cli.add_argument("tag")
    args = cli.parse_args()
    verify(args.candidate.resolve(), args.tag)
