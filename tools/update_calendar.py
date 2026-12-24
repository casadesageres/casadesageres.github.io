"""Read the Airbnb calendar (iCal) and write availability.json.

The calendar address is kept in the repository secret AIRBNB_ICAL,
so it never appears in the public site.
"""
import datetime
import json
import os
import re
import sys
import urllib.request

url = os.environ.get("AIRBNB_ICAL", "").strip()
if not url:
    sys.exit("AIRBNB_ICAL is not set")

req = urllib.request.Request(url, headers={"User-Agent": "casadesageres-calendar"})
with urllib.request.urlopen(req, timeout=30) as r:
    text = r.read().decode("utf-8", "replace")

# Unfold folded lines (RFC 5545)
text = re.sub(r"\r?\n[ \t]", "", text)

blocked = []
for ev in re.findall(r"BEGIN:VEVENT(.*?)END:VEVENT", text, re.S):
    s = re.search(r"DTSTART[^:]*:(\d{8})", ev)
    e = re.search(r"DTEND[^:]*:(\d{8})", ev)
    if not s or not e:
        continue
    d = lambda v: datetime.date(int(v[:4]), int(v[4:6]), int(v[6:8])).isoformat()
    blocked.append([d(s.group(1)), d(e.group(1))])

blocked.sort()
today = datetime.date.today().isoformat()
blocked = [b for b in blocked if b[1] >= today]

out = {
    "updated": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    "blocked": blocked,
}

path = os.path.join(os.path.dirname(__file__), "..", "availability.json")
old = None
if os.path.exists(path):
    with open(path, encoding="utf-8") as f:
        try:
            old = json.load(f).get("blocked")
        except ValueError:
            old = None

if old == blocked:
    print("No change")
    sys.exit(0)

with open(path, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)
    f.write("\n")
print("Updated:", blocked)
