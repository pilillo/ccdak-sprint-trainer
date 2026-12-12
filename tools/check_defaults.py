#!/usr/bin/env python3
"""Check every config default the trainer states against the official docs.

Reads data/confluent-config-defaults.json (primary: Confluent Platform docs)
and data/kafka-config-defaults.json (Apache Kafka docs, used when a setting is
missing from the Confluent pages). Both come from tools/fetch_defaults.py.
Checks:
  - every row of the "Setting | Default" tables in lessons/*.md
  - defaults written in the text of lessons, in question explanations and
    correct answers, and in the cheat sheets of index.html

Exit status 1 if any stated default disagrees with the docs, or can't be
read and isn't on the reviewed list below.
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONF = json.load(open(os.path.join(ROOT, "data", "confluent-config-defaults.json")))
DOCS = json.load(open(os.path.join(ROOT, "data", "kafka-config-defaults.json")))
SOURCES = [("confluent", CONF), ("apache", DOCS)]

# Which documentation pages to search first, per lesson file and per quiz topic.
CLIENT = ["producer", "consumer", "admin"]
LESSON_FAMILIES = {
    "01": ["broker", "topic"], "02": ["topic", "broker"], "03": ["broker"], "04": ["topic", "producer", "consumer", "broker"],
    "05": ["producer"], "06": ["producer"], "07": ["producer"], "08": ["producer", "consumer", "broker"],
    "09": ["consumer", "broker"], "10": ["consumer", "broker"], "11": ["consumer", "broker"],
    "12": ["schema_registry_client", "schema_registry_server"], "14": ["broker"] + CLIENT, "15": ["broker", "topic"], "16": ["rest_proxy"], "17": ["connect_worker", "connect_source"],
    "18": ["connect_sink", "connect_worker"], "19": ["connect_worker"], "20": ["streams"], "21": ["streams"],
    "22": ["streams"], "25": ["producer", "consumer", "streams"], "27": ["admin"], "28": ["streams"],
    "29": ["broker", "consumer", "producer"], "31": ["streams", "broker", "connect_worker", "connect_source"],
}
TOPIC_FAMILIES = {
    "fund": ["broker", "topic"], "stor": ["topic", "broker"], "prod": ["producer"], "cons": ["consumer", "broker"],
    "str": ["streams"], "con": ["connect_sink", "connect_source", "connect_worker"], "ops": ["broker"] + CLIENT,
    "mon": ["consumer", "producer", "broker"], "cli": ["admin", "broker", "topic"], "test": ["producer", "consumer"],
    "dep": ["streams", "broker"], "sr": ["schema_registry_client", "schema_registry_server"], "ksql": [], "rest": ["rest_proxy"],
}
ROW_HINTS = {"(consumer)": ["consumer"], "(broker)": ["broker"], "(worker)": ["connect_worker"],
             "(connector)": ["connect_source", "connect_sink"]}

# Wording a script can't compare directly. Each entry was checked by hand against
# the docs value shown in the comment; if the docs value changes, the check fails.
REVIEWED = {
    ("client.id", "generated"): "",                                   # docs: empty; the client generates producer-N / consumer-<group>-N
    ("partitioner.class", "built-in"): "null",                        # docs: null = built-in partitioning
    ("state.dir", "temp directory"): "${java.io.tmpdir}",
    ("metadata.log.dir", "first of log.dirs"): "null",                # docs: null = the first entry of log.dirs
    ("default.production.exception.handler", "fail"): "org.apache.kafka.streams.errors.DefaultProductionExceptionHandler",
}

TIME = {"ms": 1, "s": 1000, "sec": 1000, "seconds": 1000, "second": 1000, "min": 60000, "minute": 60000,
        "minutes": 60000, "hour": 3600000, "hours": 3600000, "day": 86400000, "days": 86400000}
SIZE = {"bytes": 1, "byte": 1, "kb": 1024, "kib": 1024, "mb": 1024**2, "mib": 1024**2, "gb": 1024**3, "gib": 1024**3}
BYTE_SETTINGS = re.compile(r"(\.bytes$|^batch\.size$|^buffer\.memory$|^max\.request\.size$|bytes$)")


def lookup_all(name, families):
    """Every (source:family, default) for this name: Confluent first, then Apache; preferred families first."""
    hits = []
    for src, data in SOURCES:
        fams = [f for f in families if f in data["configs"]] + [f for f in data["configs"] if f not in families]
        for fam in fams:
            if name in data["configs"][fam]:
                hits.append((f"{src}:{fam}", data["configs"][fam][name]["default"]))
    return hits


def lookup(name, families):
    hits = lookup_all(name, families)
    return hits[0] if hits else (None, None)


def docs_base(name, value):
    """Docs default as a number in ms or bytes, when the setting is a duration or size."""
    m = re.match(r"^-?\d+", value.strip())
    if not m:
        return None
    n = int(m.group(0))
    if n < 0:
        return n
    if name.endswith(".ms"):
        return n
    if name.endswith(".minutes"):
        return n * 60000
    if name.endswith(".hours"):
        return n * 3600000
    if BYTE_SETTINGS.search(name):
        return n
    return n


def claim_base(value):
    v = value.strip().lower().replace(",", "")
    m = re.match(r"^(about\s+)?(-?\d+(?:\.\d+)?)\s*([a-z]+)?$", v)
    if not m:
        return None, False
    n, unit = float(m.group(2)), (m.group(3) or "")
    approx = bool(m.group(1))
    if unit in TIME:
        return n * TIME[unit], approx
    if unit in SIZE:
        return n * SIZE[unit], approx
    if unit == "":
        return n, approx
    return None, False


def simple(s):
    s = s.replace("class ", "")
    return {x.strip().split(".")[-1].replace("Assignor", "").lower() for x in s.split(",") if x.strip()}


def same(name, claim, doc):
    claim = claim.replace("`", "")
    c = claim.strip()
    lead = re.match(r"^(about\s+)?-?\d[\d.,]*(\s*(ms|s|sec|seconds|min|minutes|hours?|days?|bytes|KB|KiB|MB|MiB|GB|GiB)\b)?", c)
    if lead:
        c = lead.group(0)
    c = re.sub(r"\s*\((?!\d).*?\)\s*$", "", c)          # drop trailing notes such as "(3.9+)" or "(100 with EOS)"
    c = re.sub(r"\s*\(\d[^)]*\)", "", c)                  # drop "(Kafka 4.0+)"-style notes
    c = c.split(", ")[0] if re.match(r"^\d", c) else c    # "5, 0 before" -> "5"
    d = re.sub(r"\s*\(.*\)\s*$", "", doc.strip())         # "604800000 (7 days)" -> "604800000"
    if (name, claim.strip().strip("`")) in REVIEWED or (name, c) in REVIEWED:
        key = (name, claim.strip().strip("`")) if (name, claim.strip().strip("`")) in REVIEWED else (name, c)
        return REVIEWED[key] == doc.strip()
    if c.lower() == d.lower():
        return True
    if name.endswith("listeners") and re.fullmatch(r"\d+", c):     # a port number vs a listener URL
        return bool(re.search(r":" + c + r"\b", d))
    if c.lower() == "none" and d.lower() in ("", "null"):
        return True
    cb, approx = claim_base(c)
    db = docs_base(name, d)
    if cb is not None and db is not None:
        return abs(cb - db) <= (0.02 * abs(db) if approx else 0.5)
    if "," in d or d.startswith("class ") or "." in d:
        sc, sd = simple(c), simple(d)
        if sc and all(any(x and x in y for y in sd) for x in sc) and len(sc) == len(sd):
            return True
    return False


results = []  # (status, where, name, claim, family, docs)


def check(where, name, claim, families, any_family=False):
    hits = lookup_all(name, families)
    if not hits:
        results.append(("UNKNOWN", where, name, claim, "", ""))
        return
    if any_family:   # text mentions don't say which component they mean
        ok = [h for h in hits if same(name, claim, h[1])]
        fam, doc = ok[0] if ok else hits[0]
    else:            # tables: the preferred family, from Confluent if it has it
        fam, doc = hits[0]
    results.append(("OK" if same(name, claim, doc) else "MISMATCH", where, name, claim, fam, doc))


# 1. Lesson config tables
for fn in sorted(os.listdir(os.path.join(ROOT, "lessons"))):
    if not fn.endswith(".md"):
        continue
    fams = LESSON_FAMILIES.get(fn[:2], CLIENT)
    in_table = False
    for i, line in enumerate(open(os.path.join(ROOT, "lessons", fn)), 1):
        if re.match(r"^\| Setting \| Default", line):
            in_table = True
            continue
        if not line.startswith("|"):
            in_table = False
        if not in_table or line.startswith("|---"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        setting, default = cells[0], cells[1]
        hint = next((v for k, v in ROW_HINTS.items() if k in setting), [])
        names = re.findall(r"`([^`]+)`", setting)
        if "config/offset/status.storage.topic" in setting:
            names = ["config.storage.topic", "offset.storage.topic", "status.storage.topic"]
        if (setting.replace("`", "").split(" (")[0], default) in REVIEWED:
            check(f"{fn}:{i}", setting.replace("`", "").split(" (")[0], default, hint + fams)
            continue
        parts = [p.strip() for p in default.split(" / ")]
        if len(parts) == len(names):
            for n, p in zip(names, parts):
                check(f"{fn}:{i}", n, p, hint + fams)
        else:
            for n in names:
                check(f"{fn}:{i}", n, default, hint + fams)

# 2. Defaults written in text. Only settings that exist in the docs are checked.
NAME = r"`?\b([a-z][a-z0-9]*(?:\.[a-z0-9_]+)+)\b`?\**"
VAL = r"([0-9][0-9.,]*(?:\s*[a-zA-Z]+)?|true|false|[a-z_]+)"
NAME_EQ = r"`?\b([a-z][a-z0-9_]*(?:\.[a-z0-9_]+)*)\b"   # dotless names allowed when followed by =
PATTERNS = [
    re.compile(NAME + r"\s*\(" + r"([0-9][0-9.,]*\s*(?:ms|s|MB|GB|GiB|KB|bytes|minutes?|hours?|days?)?)(?:[,)]| or | by default)"),
    re.compile(NAME_EQ + r"\s*=\s*" + VAL + r"`?\s*\(the default[^)]*\)"),
    re.compile(NAME + r"[^.()]{0,25}\(default\s+" + VAL + r"\)"),
    re.compile(NAME + r"\s*\(" + VAL + r" by default\)"),
    re.compile(r"[Tt]he default is `?" + NAME_EQ.replace("`?", "") + r"=" + VAL),
]


def scan(where, txt, fams):
    for p in PATTERNS:
        for m in p.finditer(txt):
            name, val = m.group(1), m.group(2).strip().rstrip(".,")
            if lookup(name, fams)[0] is None:
                continue
            check(where, name, val, fams, any_family=True)


for fn in sorted(os.listdir(os.path.join(ROOT, "lessons"))):
    if not fn.endswith(".md"):
        continue
    body = open(os.path.join(ROOT, "lessons", fn)).read()
    body = re.sub(r"```.*?```", "", body, flags=re.S)
    for i, line in enumerate(body.split("\n"), 1):
        if not line.startswith("|"):
            scan(f"{fn} (text)", line, LESSON_FAMILIES.get(fn[:2], CLIENT))

src = open(os.path.join(ROOT, "index.html")).read()
RAW = json.loads(re.search(r"const RAW=(\[[\s\S]*?\n\]);", src).group(1))
for r in RAW:
    k = r[4] if len(r) > 4 else 1
    txt = " ".join([r[1]] + r[2][:k] + [r[3]])      # stem, correct answers, explanation (never the wrong answers)
    scan(f"question: {r[1][:50]}", txt, TOPIC_FAMILIES.get(r[0], CLIENT))
sheets = re.search(r"const SHEETS=\{[\s\S]*?\n\};", src).group(0)
scan("cheat sheets", re.sub(r"<[^>]+>", "", sheets), ["topic", "broker"] + CLIENT + ["streams"])

# 3. Statements a pattern can't read. Each names the exact text it covers; if
#    that text is edited away, the entry is reported as stale.
CLAIMS = [
    ("lessons/14-security.md", "Other values are `requested` and `none` (the default).", "ssl.client.auth", "none", ["broker"]),
    ("index.html", "<code>security.protocol</code>: PLAINTEXT (default)", "security.protocol", "PLAINTEXT", ["producer", "consumer"]),
    ("lessons/13-schema-evolution.md", "| **BACKWARD** (default) |", "schema.compatibility.level", "BACKWARD", ["schema_registry_server"]),
    ("lessons/12-schema-registry.md", "(default port 8081)", "listeners", "8081", ["schema_registry_server"]),
    ("lessons/19-connect-rest.md", "## Endpoints to know (port 8083)", "listeners", "8083", ["connect_worker"]),
    ("index.html", "Through the REST API (default port 8083)", "listeners", "8083", ["connect_worker"]),
]
for path, quote, name, val, fams in CLAIMS:
    if quote not in open(os.path.join(ROOT, path)).read():
        results.append(("STALE", path, name, val, "", quote))
    else:
        check(f"{path} (listed claim)", name, val, fams)

# Report
bad = [r for r in results if r[0] != "OK"]
print(f"Confluent Platform {CONF['confluent_platform']} docs, Apache Kafka {DOCS['kafka_version']} docs "
      f"(fetched {CONF['fetched']}). "
      f"Checked {len(results)} stated defaults: {len(results) - len(bad)} OK, {len(bad)} to fix.")
for st, where, name, claim, fam, doc in bad:
    if st == "MISMATCH":
        print(f"  MISMATCH  {where}: {name} = '{claim}', docs ({fam}) say '{doc}'")
    elif st == "STALE":
        print(f"  STALE     {where}: the text for {name} changed; update CLAIMS in this script: '{doc}'")
    else:
        print(f"  UNKNOWN   {where}: {name} = '{claim}' is not in the downloaded docs")
if "-v" in sys.argv:
    for st, where, name, claim, fam, doc in results:
        if st == "OK":
            print(f"  ok  {name:45} '{claim}'  ==  '{doc}'  [{fam}]  {where}")
sys.exit(1 if bad else 0)
