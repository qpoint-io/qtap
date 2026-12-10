#!/usr/bin/env python3
"""Check one completed qtap app run without starting qtap or Docker."""

import argparse
from collections import defaultdict
import json
from pathlib import PurePosixPath
import re
import sys


CLIENTS = ("go", "java", "node", "ruby")
MODES = ("redis", "redis-tls", "mysql", "mysql-tls", "kafka")
SQL = re.compile(r"(?:SELECT\s+.+?\s+FROM|INSERT\s+INTO)\s+(go|java|node|ruby)_test\b", re.I)
REDIS = re.compile(r"(?:get|set|lpush|lrange|hset|hgetall|publish)\s+(go|java|node|ruby):\S+", re.I)
MYSQL_SUMMARY = re.compile(r"■\s+(\S+)\s+→\s+COM_QUERY\s+(.+?)\s+OK(?: \(\d+ (?:affected|rows)\))?")
ANSI = re.compile(r"\x1b\[[0-9;]*m")


def text(value):
    return value.strip() if isinstance(value, str) else ""


def obj(value):
    return value if isinstance(value, dict) else {}


def event_record(line):
    # Zap emits either a JSON record or a console prefix followed by JSON fields.
    start = line.find("{")
    if start < 0 or (start and not line[:start].rstrip().endswith("event store submission")):
        return {}
    try:
        return obj(json.loads(line[start:]))
    except ValueError:
        return {}


def validate(lines, mode):
    protocol = mode.split("-")[0]
    clients = ("go",) if protocol == "kafka" else CLIENTS
    names = {f"{protocol}-{client}-client-1": client for client in clients}
    connections = defaultdict(set)
    requests = set()
    summaries = set()
    for raw in lines:
        line = ANSI.sub("", raw).strip()
        if protocol == "mysql":
            summary = MYSQL_SUMMARY.fullmatch(line)
            if summary and (query := SQL.match(summary[2])):
                summaries.add((query[1].lower(), summary[1]))

        record = event_record(line)
        item = obj(record.get("item"))
        if record.get("type") == "*eventstore.DatabaseRequest":
            if item.get("databaseType") != protocol or item.get("isError") is not False:
                continue
            if protocol == "redis" and not text(item.get("resultType")):
                continue
            pattern = REDIS if protocol == "redis" else SQL
            statement = pattern.match(text(item.get("statement")))
            cid = text(item.get("connectionId"))
            if statement and cid:
                requests.add((statement[1].lower(), cid))
        elif record.get("type") == "*eventstore.Connection":
            if item.get("l7Protocol") != protocol or item.get("socketProtocol") != "tcp":
                continue
            source = obj(item.get("source"))
            name = text(obj(source.get("container")).get("name")).lstrip("/")
            exe, pid = text(source.get("exe")), source.get("pid")
            if name not in names or not exe or type(pid) is not int or pid <= 0:
                continue
            meta = obj(item.get("meta"))
            probes = meta.get("tlsProbeTypesDetected")
            if mode.endswith("-tls") and not (
                isinstance(probes, list) and any(text(p) for p in probes)
                and meta.get("tlsProbeIntrospected") is True
            ):
                continue
            cid = text(meta.get("connectionId"))
            if cid:
                connections[names[name]].add((cid, PurePosixPath(exe).name))

    errors = []
    for client in clients:
        if not connections[client]:
            errors.append(f"{client}: missing attributed {mode} TCP connection")
        elif protocol != "kafka" and not any(
            (client, cid) in requests or (client, exe) in summaries
            for cid, exe in connections[client]
        ):
            errors.append(f"{client}: missing successful decoded {protocol} statement for this client")
    return errors


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=MODES)
    parser.add_argument("log", type=argparse.FileType("r", encoding="utf-8"))
    args = parser.parse_args()
    with args.log as lines:
        errors = validate(lines, args.mode)
    if errors:
        sys.exit("\n".join(errors))
    print(f"PASS: {args.mode}")
