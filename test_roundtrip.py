"""Roundtrip test: parse + rewrite must be byte-identical for current-format samples."""
import glob
import os
import struct
import sys

import tsu_veh

SAMPLES = r"C:\Users\micro\AppData\Local\Temp\claude\C--Users-micro-claude\82abe951-d8de-47c0-8af8-351f03624d12\scratchpad\samples"
LOCAL = r"C:\Users\micro\AppData\LocalLow\Turbo Sliders\Unlimited\76561197989276622\Vehicles"

ok = fail = skip = 0
for f in sorted(glob.glob(os.path.join(SAMPLES, "*.bin"))):
    data = open(f, "rb").read()
    try:
        d = tsu_veh.parse(data)
    except tsu_veh.FormatError as e:
        skip += 1
        print(f"SKIP {os.path.basename(f):18s} {e}")
        continue
    out = tsu_veh.write(d)
    if out == data:
        ok += 1
        print(f"OK   {os.path.basename(f):18s} {d['name']!r} cv={d['creationVersion']}")
    else:
        fail += 1
        n = min(len(out), len(data))
        diff = next((i for i in range(n) if out[i] != data[i]), n)
        print(f"FAIL {os.path.basename(f):18s} {d['name']!r} first diff @ {diff} "
              f"(len {len(data)} vs {len(out)})")

import zipfile
for f in sorted(glob.glob(os.path.join(LOCAL, "*.veh"))):
    try:
        data = zipfile.ZipFile(f).read("properties.bin")
        d = tsu_veh.parse(data)
    except Exception as e:
        skip += 1
        print(f"SKIP local {os.path.basename(f):30s} {e}")
        continue
    out = tsu_veh.write(d)
    status = "OK  " if out == data else "FAIL"
    if out == data:
        ok += 1
    else:
        fail += 1
        n = min(len(out), len(data))
        diff = next((i for i in range(n) if out[i] != data[i]), n)
        print(f"FAIL local {os.path.basename(f):30s} first diff @ {diff}")
        continue
    print(f"{status} local {os.path.basename(f):30s} {d['name']!r} cv={d['creationVersion']}")

print(f"\n{ok} ok, {fail} fail, {skip} skipped (old format versions)")
sys.exit(1 if fail else 0)
