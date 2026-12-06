"""Stage the pinned local Home Assistant integration and its single Python wheel."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
from urllib.request import urlopen
from zipfile import ZipFile

REVISION = "270cbb92f223831bb785c3173248b9fb8d32a5b7"
WHEEL = "dnspython-2.8.0-py3-none-any.whl"
URL = "https://files.pythonhosted.org/packages/ba/5a/18ad964b0086c6e62e2e7500f7edc89e3faa45033c71c1893d34eed2b2de/" + WHEEL
DIGEST = "01d9bbc4a2d76bf0db7c1f729812ded6d912bd318d3b1cf81d30c0f845dbf3af"


def stage(repository, output):
    output.mkdir(parents=True, exist_ok=False)
    result = subprocess.run(["git", "-C", str(repository), "rev-parse", REVISION + "^{commit}"],
                            check=True, text=True, capture_output=True)
    if result.stdout.strip() != REVISION:
        raise ValueError("unrecognized integration revision")
    snapshot = output / "upstream.zip"
    subprocess.run(["git", "-C", str(repository), "archive", "--format=zip", "-o",
                    str(snapshot.resolve()), REVISION, "custom_components/voip_stack",
                    "LICENSE", "THIRD_PARTY_NOTICES.md", "licenses"], check=True)
    with ZipFile(snapshot) as archive:
        archive.extractall(output)
    snapshot.unlink()
    manifest = json.loads((output / "custom_components/voip_stack/manifest.json").read_text())
    if manifest["requirements"] != ["dnspython==2.8.0"] or manifest["iot_class"] != "local_push":
        raise ValueError("re-audit integration dependencies")
    with urlopen(URL, timeout=60) as response:
        payload = response.read()
    if hashlib.sha256(payload).hexdigest() != DIGEST:
        raise ValueError("dnspython wheel digest mismatch")
    (output / "wheels").mkdir()
    (output / "wheels" / WHEEL).write_bytes(payload)
    (output / "UPSTREAM.txt").write_text("https://github.com/n-IA-hane/esphome-intercom\n" + REVISION + "\n")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("repository", type=Path)
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    stage(args.repository, args.output)
