#!/usr/bin/env python3
"""Validates every JSON file and builds dist/GuardVillager.mcaddon (plus .mcpack files).

Reads the version from the VERSION file and stamps it into both manifests.\nBump VERSION before every build so Minecraft sees a newer pack version. The in-game pack names stay\nfixed (a changed name makes Minecraft treat it as a new add-on); the version appears in the\nmanifest version, the pack description and the download file names.\n\nUsage: python3 tools/build.py
"""
import json
import os
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIST = os.path.join(ROOT, "dist")
PACKS = {"BP": "GuardVillager_BP", "RP": "GuardVillager_RP"}
NAMES = {"BP": "Guard Villager (Behavior)", "RP": "Guard Villager (Resources)"}
DESCRIPTIONS = {
    "BP": "Armed guard villagers that defend villages. Requires the Guard Villager resource pack.",
    "RP": "Models, textures and sounds for the Guard Villager add-on.",
}


def read_version():
    with open(os.path.join(ROOT, "VERSION"), encoding="utf-8") as fh:
        text = fh.read().strip()
    return text, [int(x) for x in text.split(".")]


def stamp(version_text, version):
    """Writes the VERSION file's version into both manifests (header, modules, BP->RP dependency)."""
    manifests = {}
    for pack in PACKS:
        path = os.path.join(ROOT, pack, "manifest.json")
        with open(path, encoding="utf-8") as fh:
            manifests[pack] = (path, json.load(fh))
    rp_uuid = manifests["RP"][1]["header"]["uuid"]
    for pack, (path, m) in manifests.items():
        m["header"]["version"] = version
        # Keep the pack name fixed (a changed name makes Minecraft treat it as a new add-on);
        # the version is shown in the description.
        m["header"]["name"] = NAMES[pack]
        m["header"]["description"] = f"Version {version_text}. {DESCRIPTIONS[pack]}"
        for mod in m["modules"]:
            mod["version"] = version
        for dep in m.get("dependencies", []):
            if dep.get("uuid") == rp_uuid:
                dep["version"] = version
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(m, fh, indent=2)
            fh.write("\n")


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
    version_text, version = read_version()
    stamp(version_text, version)
    if validate():
        sys.exit(1)
    os.makedirs(DIST, exist_ok=True)
    for old in os.listdir(DIST):
        os.remove(os.path.join(DIST, old))
    v = f"v{version_text}"
    write_zip(os.path.join(DIST, f"GuardVillager_{v}.mcaddon"), PACKS)
    write_zip(os.path.join(DIST, f"GuardVillager_BP_{v}.mcpack"), {"BP": PACKS["BP"]})
    write_zip(os.path.join(DIST, f"GuardVillager_RP_{v}.mcpack"), {"RP": PACKS["RP"]})
    print("JSON valid. Built:", ", ".join(sorted(os.listdir(DIST))))


if __name__ == "__main__":
    main()
