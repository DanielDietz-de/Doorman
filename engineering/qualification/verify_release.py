"""Validate exact, physically tested candidate bytes for a protected-branch publication."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[2]
LABELS = ("core_board", "extension_audio", "handset_adapter", "mechanics", "firmware", "home-assistant", "verification")


def check_archives(candidate, tested, approved_digest):
    source = json.loads((candidate / "SOURCE.json").read_text())
    option = source.get("bench_option")
    if option not in (None, "B0.1"):
        raise ValueError("unrecognized bench variant")
    labels = (*LABELS, "donor_bench") if option else LABELS
    wanted = {f"Doorman-S3-S0.1-{tested[:12]}-{name}.zip" for name in labels} | {"SOURCE.json"}
    checks = candidate / "SHA256SUMS"
    if hashlib.sha256(checks.read_bytes()).hexdigest() != approved_digest:
        raise ValueError("the delivered manifest differs from the physically accepted manifest")
    if {p.name for p in candidate.iterdir()} != wanted | {"SHA256SUMS"}:
        raise ValueError("incomplete or unexpected candidate archive set")
    covered = set()
    for line in checks.read_text().splitlines():
        match = re.fullmatch(r"([a-f0-9]{64})  ([A-Za-z0-9_.-]+)", line)
        if not match:
            raise ValueError("invalid checksum record")
        expected, name = match.groups()
        if name not in wanted or name in covered or hashlib.sha256((candidate / name).read_bytes()).hexdigest() != expected:
            raise ValueError("invalid or duplicate candidate checksum")
        covered.add(name)
    if covered != wanted:
        raise ValueError("checksums must cover every archive and the source identity")
    if source["source_commit"] != tested or source["design"] != "S0.1":
        raise ValueError("archive source differs from physically tested source")
    return option


def verify_bench_acceptance(option, record):
    if option is None:
        return
    bench = record.get("bench_qualification")
    if (not isinstance(bench, dict) or bench.get("revision") != option or bench.get("result") != "passed"
            or not isinstance(bench.get("evidence_reference"), str) or not bench["evidence_reference"].strip()):
        raise ValueError("donor bench option requires its own reviewed physical evidence")


def verify(candidate):
    record = json.loads((ROOT / "engineering/qualification/physical.json").read_text())
    tested = record["tested_commit"]
    if (not re.fullmatch(r"[a-f0-9]{40}", tested) or record["issue"] != 3 or
            not re.fullmatch(r"siedle-s0\.1-prototype\.[1-9][0-9]*", record["release_tag"])):
        raise ValueError("invalid physical qualification identity or release tag")
    if not re.fullmatch(r"siedle-s0\.1-candidate-" + tested[:12] + r"-r[0-9]+a[0-9]+", record["tested_draft"]):
        raise ValueError("draft identifier does not match the tested commit")
    for field in ("verified_handset", "pcb_revision", "evidence_reference", "operator_approval_reference"):
        if not isinstance(record.get(field), str) or not record[field].strip():
            raise ValueError(f"missing reviewed qualification field {field}")
    if record.get("result") != "passed" or record.get("scope") != "prototype":
        raise ValueError("physical acceptance for a prototype is required")
    subprocess.run(["git", "merge-base", "--is-ancestor", tested, "HEAD"], cwd=ROOT, check=True)
    subprocess.run(["git", "diff", "--exit-code", tested, "HEAD", "--", ".",
                    ":(exclude)engineering/qualification/physical.json"], cwd=ROOT, check=True)
    option = check_archives(candidate.resolve(), tested, record["tested_manifest_sha256"])
    verify_bench_acceptance(option, record)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("candidate", type=Path)
    verify(cli.parse_args().candidate)
