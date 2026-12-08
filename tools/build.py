#!/usr/bin/env python3
"""Validates every JSON file and builds dist/GuardVillager.mcaddon (plus .mcpack files).

Usage: python3 tools/build.py
"""
import json
import os
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIST = os.path.join(ROOT, "dist")
PACKS = {"BP": "GuardVillager_BP", "RP": "GuardVillager_RP"}


def files(pack):
    for base, _, names in os.walk(os.path.join(ROOT, pack)):
        for n in sorted(names):
            yield os.path.join(base, n)


def validate():
    errors = 0
    for pack in PACKS:
        for path in files(pack):
            if path.endswith(".json"):
                try:
                    with open(path, encoding="utf-8") as fh:
                        json.load(fh)
                except ValueError as e:
                    print(f"INVALID JSON {os.path.relpath(path, ROOT)}: {e}")
                    errors += 1
    manifests = {p: json.load(open(os.path.join(ROOT, p, "manifest.json"))) for p in PACKS}
    rp_uuid = manifests["RP"]["header"]["uuid"]
    deps = [d.get("uuid") for d in manifests["BP"].get("dependencies", [])]
    if rp_uuid not in deps:
        print("BP manifest does not depend on the RP uuid")
        errors += 1
    uuids = [manifests[p]["header"]["uuid"] for p in PACKS]
    for p in PACKS:
        uuids += [m["uuid"] for m in manifests[p]["modules"]]
    if len(set(uuids)) != len(uuids):
        print("Duplicate UUIDs in manifests")
        errors += 1
    return errors


def write_zip(target, pack_map):
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as z:
        for pack, folder in pack_map.items():
            for path in files(pack):
                rel = os.path.relpath(path, os.path.join(ROOT, pack))
                z.write(path, os.path.join(folder, rel) if len(pack_map) > 1 else rel)


def main():
    if validate():
        sys.exit(1)
    os.makedirs(DIST, exist_ok=True)
    write_zip(os.path.join(DIST, "GuardVillager.mcaddon"), PACKS)
    write_zip(os.path.join(DIST, "GuardVillager_BP.mcpack"), {"BP": PACKS["BP"]})
    write_zip(os.path.join(DIST, "GuardVillager_RP.mcpack"), {"RP": PACKS["RP"]})
    print("JSON valid. Built:", ", ".join(sorted(os.listdir(DIST))))


if __name__ == "__main__":
    main()
