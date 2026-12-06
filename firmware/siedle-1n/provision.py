"""Personalize a reviewed 4 MiB Doorman factory image offline. Never writes hardware."""
import argparse
import base64
import binascii
import hashlib
import os
from pathlib import Path
import struct
import tempfile
import zlib

import yaml

FLASH_SIZE = 0x400000
CONFIG_OFFSET = 0x3ff000
CONFIG_SIZE = 4096
PARTITION = struct.Struct("<HBBII16sI")
PAYLOAD = struct.Struct("<8s32s33s65s97s")


def encode_settings(config):
    def field(name, minimum, maximum):
        value = config[name]
        if not isinstance(value, str):
            raise ValueError(f"{name} must be a quoted string")
        raw = value.encode("utf-8")
        if not minimum <= len(raw) <= maximum or b"\0" in raw:
            raise ValueError(f"{name} must occupy {minimum} to {maximum} UTF-8 bytes")
        return raw
    try:
        key = base64.b64decode(config["api_encryption_key"], validate=True)
    except (binascii.Error, ValueError, TypeError) as exc:
        raise ValueError("invalid base64 in api_encryption_key") from exc
    if len(key) != 32 or not any(key):
        raise ValueError("use a unique, random 32-byte Noise key")
    ssid = field("wifi_ssid", 1, 32)
    password = field("wifi_password", 8, 63)
    target = field("voip_target", 1, 96)
    data = PAYLOAD.pack(b"DMS3CFG1", key, ssid, password, target)
    return data + struct.pack("<I", zlib.crc32(data))


def inspect_factory(factory):
    if not 0x20000 <= len(factory) <= FLASH_SIZE or factory[0] != 0xe9:
        raise ValueError("expected an ESP32-S3 merged factory image")
    records = []
    pos = 0x8000
    while pos < 0x9000:
        magic, kind, subtype, offset, size, label, _ = PARTITION.unpack_from(factory, pos)
        if magic != 0x50aa:
            break
        records.append((kind, subtype, offset, size, label.rstrip(b"\0")))
        pos += PARTITION.size
    if factory[pos:pos+2] != b"\xeb\xeb" or hashlib.md5(factory[0x8000:pos]).digest() != factory[pos+16:pos+32]:
        raise ValueError("invalid partition-table digest")
    expected = [(0, 0x10, 0x10000, 0x1c0000, b"app0"), (0, 0x11, 0x1d0000, 0x1c0000, b"app1"),
                (1, 0x40, CONFIG_OFFSET, CONFIG_SIZE, b"door_cfg")]
    if not all(row in records for row in expected):
        raise ValueError("factory image lacks the required data and application partitions")
    if any(v != 0xff for v in factory[CONFIG_OFFSET:]):
        raise ValueError("the input factory image already contains unit configuration")


def personalize(factory_path, settings_path, output_path):
    factory = factory_path.read_bytes()
    inspect_factory(factory)
    settings = yaml.safe_load(settings_path.read_text())
    if not isinstance(settings, dict):
        raise ValueError("settings file must be a YAML mapping")
    record = encode_settings(settings)
    image = bytearray(factory.ljust(FLASH_SIZE, b"\xff"))
    image[CONFIG_OFFSET:CONFIG_OFFSET + len(record)] = record
    with tempfile.NamedTemporaryFile(dir=output_path.parent, delete=False) as tmp:
        staging = Path(tmp.name)
        try:
            tmp.write(image)
            tmp.flush()
            os.fsync(tmp.fileno())
            os.link(staging, output_path)
        finally:
            staging.unlink(missing_ok=True)
    print(f"Private unit image, {len(image)} bytes; SHA-256 {hashlib.sha256(image).hexdigest()}")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("factory", type=Path)
    cli.add_argument("unit_settings", type=Path)
    cli.add_argument("output", type=Path, help="new private binary (0600)")
    args = cli.parse_args()
    personalize(args.factory, args.unit_settings, args.output)
