#!/usr/bin/env python3
"""Download config defaults from the official documentation.

Primary source: the Confluent Platform docs (docs.confluent.io), because CCDAK
is Confluent's exam and Confluent Platform ships its own Kafka build. Also
downloads the Apache Kafka docs (kafka.apache.org), so tools/check_defaults.py
can report settings where the two disagree.

Writes:
  data/confluent-config-defaults.json
  data/kafka-config-defaults.json

Usage:
  python3 tools/fetch_defaults.py                # current Confluent docs, latest Kafka release
  python3 tools/fetch_defaults.py --kafka 4.4.0  # pin the Apache Kafka version
"""
import datetime
import html
import json
import os
import re
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CP = "https://docs.confluent.io/platform/current/"
CONFLUENT_PAGES = {  # family -> config reference page
    "broker": "installation/configuration/broker-configs.html",
    "topic": "installation/configuration/topic-configs.html",
    "producer": "installation/configuration/producer-configs.html",
    "consumer": "installation/configuration/consumer-configs.html",
    "admin": "installation/configuration/admin-configs.html",
    "connect_worker": "installation/configuration/connect/index.html",
    "connect_source": "installation/configuration/connect/source-connect-configs.html",
    "connect_sink": "installation/configuration/connect/sink-connect-configs.html",
    "streams": "installation/configuration/streams-configs.html",
    "schema_registry_client": "schema-registry/connect.html",
    "schema_registry_server": "schema-registry/installation/config.html",
    "rest_proxy": "kafka-rest/production-deployment/rest-proxy/config.html",
}
# Defaults the Confluent docs only state in a sentence, not in a Type/Default table.
CONFLUENT_SENTENCES = {
    "schema_registry_client": ["schema-registry/fundamentals/serdes-develop/serdes-avro.html"],
}
# Defaults the docs only describe in words. The quoted text must still be on the
# page, or the fetch stops, so a docs change can't go unnoticed.
CONFLUENT_STATEMENTS = [
    ("broker", "allow.everyone.if.no.acl.found", "false", "security/authorization/acls/overview.html",
     "By default, if a resource has no associated ACLs, then only super users can access that resource"),
]
APACHE_PAGES = {
    "broker": "kafka_config", "topic": "topic_config", "producer": "producer_config",
    "consumer": "consumer_config", "admin": "admin_client_config", "connect_worker": "connect_config",
    "connect_source": "source_connector_config", "connect_sink": "sink_connector_config",
    "streams": "streams_config",
}
NAME = re.compile(r"^[a-z][a-z0-9_-]*(\.[a-z0-9_-]+)*$")


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "docs-defaults-fetcher"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read().decode("utf-8")


def text(s):
    t = html.unescape(re.sub(r"<[^>]+>", " ", s))
    return re.sub(r"\s+", " ", t).strip()


def clean(v):
    v = v.strip()
    if v in ('""', "“”", "''"):
        return ""
    m = re.match(r'^[“"](.*)[”"]$', v)
    return m.group(1).strip() if m else v


# ---- Confluent: one <h2>-<h5> heading or <dt> per setting, then "Type: … Default: …"
def parse_confluent(page):
    anchors = [(m.start(), text(m.group(2)).replace("¶", "").strip())
               for m in re.finditer(r"<(h[2-5]|dt)[^>]*>(.*?)</\1>", page, re.S)]
    out = {}
    for i, (pos, name) in enumerate(anchors):
        name = name.split(" ")[0]
        if not NAME.match(name):
            continue
        end = anchors[i + 1][0] if i + 1 < len(anchors) else len(page)
        t = text(page[pos:end])
        m = re.search(r"Default:\s*(.*?)\s*(?:Valid Values:|Importance:|Update Mode:|Dependents:|$)", t)
        if not m:
            continue
        ty = re.search(r"Type:\s*(\S+)", t)
        out.setdefault(name, {"default": clean(m.group(1)), "type": ty.group(1) if ty else ""})
    return out


def parse_sentences(page):
    out = {}
    for m in re.finditer(r"\b([a-z][a-z0-9_]*(?:\.[a-z0-9_]+)+) defaults to ([A-Za-z0-9_.-]+)", text(page)):
        out.setdefault(m.group(1), {"default": m.group(2).rstrip("."), "type": "", "from": "sentence"})
    return out


# ---- Apache Kafka: generated pages, one <h4> per setting
def parse_apache(page):
    chunks = re.split(r'<h4><a id="', page)[1:]
    out = {}
    for chunk in chunks:
        name = chunk.split('"', 1)[0]
        row = dict((text(k).rstrip(":").lower(), text(v))
                   for k, v in re.findall(r"<tr><th>(.*?)</th><td>(.*?)</td></tr>", chunk, re.S))
        if "default" in row:
            out[name] = {"default": clean(row["default"]), "type": row.get("type", "")}
    if len(out) != len(chunks):
        sys.exit(f"Parsed {len(out)} of {len(chunks)} settings: the Apache page format may have changed")
    return out


def latest_kafka():
    vs = re.findall(r'href="(\d+\.\d+\.\d+)/"', get("https://downloads.apache.org/kafka/"))
    return max(vs, key=lambda v: tuple(map(int, v.split("."))))


def save(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump(data, f, indent=1, ensure_ascii=False, sort_keys=False)
        f.write("\n")
    print("wrote", os.path.relpath(path, ROOT))


def main():
    today = datetime.date.today().isoformat()
    # Confluent
    first = get(CP + CONFLUENT_PAGES["producer"])
    cpv = re.search(r"Confluent Platform (\d+\.\d+)", first)
    conf = {"confluent_platform": cpv.group(1) if cpv else "current", "fetched": today, "sources": {}, "configs": {}}
    for fam, page in CONFLUENT_PAGES.items():
        url = CP + page
        cfg = parse_confluent(first if fam == "producer" else get(url))
        for extra in CONFLUENT_SENTENCES.get(fam, []):
            for k, v in parse_sentences(get(CP + extra)).items():
                cfg.setdefault(k, dict(v, source=CP + extra))
        if len(cfg) < 3:
            sys.exit(f"Only {len(cfg)} settings parsed from {url}: the page format may have changed")
        conf["sources"][fam] = url
        conf["configs"][fam] = dict(sorted(cfg.items()))
        print(f"confluent {fam:23} {len(cfg):4} settings")
    for fam, name, value, page, quote in CONFLUENT_STATEMENTS:
        if quote not in text(get(CP + page)):
            sys.exit(f"The docs no longer say: '{quote}' ({CP + page}). Recheck {name}.")
        conf["configs"][fam].setdefault(name, {"default": value, "type": "", "from": "statement",
                                               "source": CP + page, "quote": quote})
    save(os.path.join(ROOT, "data", "confluent-config-defaults.json"), conf)
    # Apache Kafka
    args = sys.argv[1:]
    version = args[args.index("--kafka") + 1] if "--kafka" in args else latest_kafka()
    short = "".join(version.split(".")[:2])
    ak = {"kafka_version": version, "fetched": today, "sources": {}, "configs": {}}
    for fam, page in APACHE_PAGES.items():
        url = f"https://kafka.apache.org/{short}/generated/{page}.html"
        ak["sources"][fam] = url
        ak["configs"][fam] = dict(sorted(parse_apache(get(url)).items()))
        print(f"apache    {fam:23} {len(ak['configs'][fam]):4} settings")
    save(os.path.join(ROOT, "data", "kafka-config-defaults.json"), ak)


if __name__ == "__main__":
    main()
