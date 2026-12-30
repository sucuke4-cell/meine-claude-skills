#!/usr/bin/env python3
"""Lays the devices side by side: the same thing must have the same distance to the edge on every phone.
Usage: compare_devices.py numbers.txt     (the lines of _G.hudNumbers() of all devices, one after the other)
       compare_devices.py --proof         (the real faults of 30.12.2026, all four must be found)
Distances are in units of the design. Per thing only the edge it belongs to counts. PC is a different layout: shown, not compared."""
import sys, statistics
EDGE = {"Coins": ["left"], "Goal": ["left"], "Status": ["left"], "Boosts": ["left", "bottom"], "Buttons": ["right"], "WaterBar": ["middle", "bottom"]}
LIMIT = 12
PHONE_MAX_HEIGHT = 500

def read(text):
    devices, now = {}, None
    for line in text.splitlines():
        w = line.split()
        if not w:
            continue
        if w[0] == "DEVICE":
            now = {"size": (int(w[2]), int(w[4])), "parts": {}}
            devices[w[1]] = now
        elif now is not None and w[0] in EDGE:
            now["parts"][w[0]] = {w[i]: int(w[i + 1]) for i in range(1, len(w) - 1, 2)}
    return devices

def compare(devices):
    out = []
    groups = {"phones": [], "tablets": []}
    for name, d in devices.items():
        if name.startswith("pc"):
            continue
        groups["phones" if d["size"][1] < PHONE_MAX_HEIGHT else "tablets"].append(name)
    for kind, names in groups.items():
        for part, edges in EDGE.items():
            for edge in edges:
                got = {n: devices[n]["parts"][part][edge] for n in names if part in devices[n]["parts"]}
                if edge == "middle":
                    out += [f"{n}: {part} is {v} beside the middle" for n, v in got.items() if abs(v) > LIMIT]
                elif len(got) > 1:
                    best = min(got.values())  # closest to the edge = what it should look like everywhere
                    out += [f"{n}: {part} is {v} from the {edge} edge, on the other {kind} {best}" for n, v in got.items() if v - best > LIMIT]
    return out

PROOF = """DEVICE iphone_7 666 x 374
Coins left 20 right 904 bottom 464 middle -442
Buttons left 989 right 8 bottom 157 middle 490
Boosts left 10 right 822 bottom 2 middle -406
WaterBar left 458 right 310 bottom 14 middle 74
DEVICE galaxy_a06 799 x 359
Coins left 98 right 1062 bottom 445 middle -481
Buttons left 1157 right 86 bottom 195 middle 535
Boosts left 10 right 983 bottom 2 middle -486
WaterBar left 501 right 501 bottom 50 middle 0
"""
if __name__ == "__main__":
    if sys.argv[1:] == ["--proof"]:
        found = compare(read(PROOF))
        want = ["iphone_7: WaterBar", "galaxy_a06: Coins", "galaxy_a06: Buttons", "galaxy_a06: WaterBar"]
        missed = [w for w in want if not any(f.startswith(w) for f in found)]
        print("\n".join(found)); print("PROOF OK" if not missed and len(found) == 4 else f"PROOF FAILED {missed}"); sys.exit(bool(missed))
    d = read(open(sys.argv[1], encoding="utf-8").read())
    if len(d) < 2:
        sys.exit("at least two devices are needed")
    faults = compare(d)
    print("\n".join(faults) if faults else f"DEVICES OK, {len(d)} compared"); sys.exit(bool(faults))
