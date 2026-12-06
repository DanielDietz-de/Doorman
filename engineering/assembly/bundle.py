"""Package and verify one complete, unpersonalized S0.1 prototype candidate."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import xml.etree.ElementTree as ET
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[2]
BOARDS = ("core_board", "extension_audio", "handset_adapter")
PCB_FILES = ("BOM.csv", "CPL.csv", "Gerber-Excellon.zip", "SHA256SUMS", "assembly-bottom.pdf",
             "assembly-top.pdf", "assembly.step", "outline.dxf", "schematic.pdf")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check_sums(path):
    for line in path.read_text().splitlines():
        expected, name = line.split("  ", 1)
        if Path(name).name != name or digest(path.parent / name) != expected:
            raise ValueError(f"{path.name}: digest differs for {name}")


def content(directory, names):
    return {name: directory / name for name in names}


def tree(directory):
    if not directory.is_dir():
        raise FileNotFoundError(directory)
    return {p.relative_to(directory).as_posix(): p for p in directory.rglob("*") if p.is_file()}


def verify_firmware(voice, fw, expected_profile):
    if (voice / "profile.txt").read_text().strip() != expected_profile:
        raise ValueError(f"wrong firmware profile for {expected_profile}")
    factory = voice / "firmware/firmware.factory.bin"
    from importlib.util import module_from_spec, spec_from_file_location
    spec = spec_from_file_location("doorman_personalizer", fw / "provision.py")
    personalizer = module_from_spec(spec)
    spec.loader.exec_module(personalizer)
    personalizer.inspect_factory(factory.read_bytes())
    expected_binaries = {"firmware.ota.bin", "firmware.factory.bin"}
    verified = set()
    for line in (voice / "firmware.sha256").read_text().splitlines():
        expected, name = line.split("  ", 1)
        if name not in expected_binaries or name in verified or digest(voice / "firmware" / name) != expected:
            raise ValueError("firmware checksum mismatch")
        verified.add(name)
    if verified != expected_binaries:
        raise ValueError("incomplete firmware hash list")
    ota = (voice / "firmware/firmware.ota.bin").read_bytes()
    if factory.read_bytes()[0x10000:0x10000+len(ota)] != ota:
        raise ValueError("factory and OTA applications differ")


def build(args):
    assembly, case, simulation, model, voice, ha, out = (
        args.assembly, args.case, args.simulation, args.model, args.voice, args.ha, args.output)
    revision = subprocess.check_output(["git", "-C", str(ROOT), "rev-parse", "HEAD"], text=True).strip()
    if not re.fullmatch(r"[a-f0-9]{40}", revision):
        raise ValueError("could not identify source revision")
    out.mkdir(parents=True, exist_ok=False)
    manifest = {"design": "S0.1", "source_commit": revision, "hardware_status": "prototype candidate", "bench_option": "B0.1",
                "physical_qualification": "separate operator record required"}
    source = out / "SOURCE.json"
    source.write_text(json.dumps(manifest, indent=2) + "\n")

    def pack(label, files):
        target = out / f"Doorman-S3-S0.1-{revision[:12]}-{label}.zip"
        with ZipFile(target, "x") as archive:
            for name, path in sorted({**files, "SOURCE.json": source}.items()):
                if not path.is_file() or path.stat().st_size == 0:
                    raise ValueError(f"missing content for {label}/{name}")
                info = ZipInfo(name)
                info.external_attr = 0o644 << 16
                archive.writestr(info, path.read_bytes(), compress_type=ZIP_DEFLATED)
        with ZipFile(target) as archive:
            if archive.testzip() is not None:
                raise ValueError(f"bad ZIP CRC in {target}")

    production = ROOT / "engineering/assembly"
    engineering = ROOT / "engineering"
    docs = {"HARNESS.csv": production / "HARNESS.csv", "FERTIGUNG.md": production / "FERTIGUNG.md", "SIEDLE.md": engineering / "SIEDLE.md",
            "ABNAHME.md": engineering / "ABNAHME.md"}
    for board in (*BOARDS, "donor_bench"):
        reports = assembly / "reports" / board
        erc = json.loads((reports / "erc.json").read_text())
        drc = json.loads((reports / "drc.json").read_text())
        if not erc["sheets"] or any(s["violations"] for s in erc["sheets"]) or any(
                drc[key] for key in ("violations", "schematic_parity", "unconnected_items")):
            raise ValueError(f"{board}: unresolved electrical or layout findings")
        check_sums(assembly / board / "SHA256SUMS")
        if board == "donor_bench":
            bench = args.bench_voice
            fw = ROOT / "firmware/siedle-1n"
            verify_firmware(bench, fw, "donor-bench.yaml")
            additions = {"BENCH.md": engineering / "BENCH.md", "BENCH-HARNESS.csv": production / "BENCH-HARNESS.csv",
                         **content(args.supplement / "tray", ("bench-tray.step", "bench-tray.stl", "bench-tray.FCStd")),
                         "bench-fit.txt": args.supplement / "bench-fit.txt",
                         "firmware/firmware.sha256": bench / "firmware.sha256",
                         "firmware/profile.txt": bench / "profile.txt", "firmware/tests.txt": bench / "tests.txt", "firmware/size.txt": bench / "size.txt",
                         "firmware/provision.py": fw / "provision.py", "firmware/README.md": fw / "README.md",
                         "LICENSE": ROOT / "LICENSE"}
            for file in ("firmware.factory.bin", "firmware.ota.bin"):
                additions["firmware/" + file] = bench / "firmware" / file
            for name, path in tree(fw / "vendor").items():
                if name in ("ORIGIN.md", "LICENSE", "THIRD_PARTY_NOTICES.md") or name.startswith("licenses/"):
                    additions["firmware/vendor/" + name] = path
        else:
            additions = {}
        pack(board, {**content(assembly / board, PCB_FILES), **docs, **additions})
    mechanical = ROOT / "mechanical/handset-adapter"
    pack("mechanics", {**content(case, ("base.stl", "lid.stl", "base.step", "lid.step", "handset-adapter.FCStd")),
                       **content(mechanical, ("dimensions.svg", "README.md")), **docs})
    fw = ROOT / "firmware/siedle-1n"
    verify_firmware(voice, fw, "doorman.yaml")
    pack("firmware", {**content(voice / "firmware", ("firmware.factory.bin", "firmware.ota.bin")),
                      **content(fw, ("README.md", "provision.py", "partitions.csv", "dependencies.lock")),
                      "profile.txt": voice / "profile.txt", "firmware.sha256": voice / "firmware.sha256", "LICENSE": ROOT / "LICENSE",
                      **{"vendor/" + n: p for n,p in tree(fw / "vendor").items()
                         if n in ("ORIGIN.md", "LICENSE", "THIRD_PARTY_NOTICES.md") or n.startswith("licenses/")},
                      "home-assistant/dashboard.yaml": fw / "home-assistant/dashboard.yaml", **docs})
    pack("home-assistant", {**tree(ha), **content(fw / "home-assistant", ("dashboard.yaml", "INSTALL.md")), **docs})
    verification = {"reports/" + n: p for n,p in tree(assembly / "reports").items()}
    verification.update({"simulation/" + n: p for n,p in tree(simulation).items()
                         if p.suffix in (".csv", ".dat", ".cir")})
    verification.update({"ha-model/" + n: p for n,p in tree(model).items()})
    if not all((simulation / name).is_file() for name in (
            "supervision.csv", "adapter-corners.csv", "audio-corners.csv", "transformer-corners.csv", "tlv9002-transient.csv", "donor-pickup.csv")):
        raise ValueError("missing electrical model results")
    if len(re.findall(r"^ok ha-softphone-[\w-]+\.json iteration=", (model / "model.log").read_text(), re.M)) != 9:
        raise ValueError("incomplete softphone model evidence")
    suites = ET.parse(model / "ha-integration.xml").getroot().findall("testsuite")
    if (sum(int(s.attrib["tests"]) for s in suites) < 32 or
            any(int(s.attrib[key]) for s in suites for key in ("errors", "failures", "skipped"))):
        raise ValueError("incomplete Home Assistant runtime evidence")
    pack("verification", {**verification, **docs, **content(args.supplement, ("lands.txt", "fit.txt", "cost.txt")), "RESULTS.md": engineering / "qualification/RESULTS.md", "COSTING.md": production / "COSTING.md",
                         "jlcpcb-2026-12-06.csv": engineering / "sourcing/jlcpcb-2026-12-06.csv",
                         "firmware.sha256": voice / "firmware.sha256", "size.txt": voice / "size.txt",
                         "firmware-tests.txt": voice / "tests.txt"})
    checks = out / "SHA256SUMS"
    checks.write_text("".join(f"{digest(p)}  {p.name}\n" for p in sorted(out.iterdir())))
    check_sums(checks)
    print(checks.read_text(), end="")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for name in ("assembly", "case", "simulation", "model", "voice", "bench-voice", "ha", "supplement", "output"):
        cli.add_argument("--" + name, type=Path, required=True)
    build(cli.parse_args())
