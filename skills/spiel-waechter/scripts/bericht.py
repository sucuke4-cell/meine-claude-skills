"""Is every part of the closing report there? python3 bericht.py message.txt   (or text over stdin). Exit code 1 = something is missing."""
import re, sys
PARTS = {"Neu": r"\bneu\b", "Fehler": r"fehler|bugs?\b", "Cheaten": r"cheat|schummel|betrug", "Ruckeln": r"ruckel|\blag|flüssig",
         "Was ich ändern würde": r"(ändern|vorschl[aä]g)", "Was nicht so gut ist": r"nicht (so |ganz )?gut|schwach|stört|gefällt mir nicht",
         "Nicht getestet": r"(nicht|un)\s?getestet", "Dazugelernt": r"dazugelernt|gelernt", "Skills": r"skills?\b"}
def missing(text): return [k for k, p in PARTS.items() if not re.search(p, text, re.I)]
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    text = open(sys.argv[1], encoding="utf-8").read() if len(sys.argv) > 1 else sys.stdin.read()
    gone = missing(text)
    if re.search(r"(keine|ohne) fehler mehr|fehlerfrei|100 ?% sicher", text, re.I): gone.append("a promise nobody can keep ('no faults')")
    if re.search(r"ruckel", text, re.I) and not re.search(r"\d+([.,]\d+)?\s*(ms|bilder)", text, re.I): gone.append("Ruckeln has no number")
    print("REPORT OK" if not gone else "MISSING: " + ", ".join(gone))
    sys.exit(bool(gone))
