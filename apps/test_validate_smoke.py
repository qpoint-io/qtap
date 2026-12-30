import json
from pathlib import Path
import subprocess
import unittest

from validate_smoke import CLIENTS, MODES, validate


def connection(protocol, client, tls=False):
    meta = {"connectionId": client + "-conn"}
    if tls:
        meta.update(tlsProbeTypesDetected=["openssl"], tlsProbeIntrospected=True)
    return {
        "type": "*eventstore.Connection",
        "item": {
            "meta": meta, "l7Protocol": protocol, "socketProtocol": "tcp",
            "source": {"exe": "/bin/" + client, "pid": 123,
                       "container": {"name": f"{protocol}-{client}-client-1"}},
        },
    }


def request(protocol, client):
    statement = (f"HSET {client}:hash field value" if protocol == "redis"
                 else f"SELECT * FROM {client}_test")
    return {"type": "*eventstore.DatabaseRequest",
            "item": {"databaseType": protocol, "connectionId": client + "-conn",
                     "statement": statement, "isError": False, "resultType": "integer"}}


class SmokeTest(unittest.TestCase):
    def test_cli_exit_status(self):
        validator = Path(__file__).with_name("validate_smoke.py")
        for protocol, code in (("kafka", 0), ("redis", 1)):
            result = subprocess.run(
                [validator, protocol, "-"], input=json.dumps(connection("kafka", "go")),
                text=True, capture_output=True,
            )
            self.assertEqual(result.returncode, code, result.stderr)
            if code:
                self.assertIn("missing attributed redis TCP connection", result.stderr)

    def test_all_modes(self):
        for mode in MODES:
            with self.subTest(mode=mode):
                protocol = mode.split("-")[0]
                lines = ["INFO starting TLS Probes", "malformed {", "[]"]
                for client in ("go",) if protocol == "kafka" else CLIENTS:
                    if protocol == "redis":
                        lines.append(json.dumps(request(protocol, client)))
                    if protocol == "mysql":
                        lines.append(f" ■ {client} → COM_QUERY SELECT * FROM {client}_test OK (3 rows)")
                    event = connection(protocol, client, mode.endswith("-tls"))
                    lines.append("QPOINT\tevent store submission\t" + json.dumps(event))
                self.assertEqual(validate(lines, mode), [])

    def test_connection_requirements(self):
        for field, replacement in (
            ("socketProtocol", "udp"), ("l7Protocol", "redis"), ("meta", {}),
            ("source", {"exe": "/bin/go", "pid": 4, "container": {"name": "redis-go-client-1"}}),
            ("source", {"exe": "", "pid": 4, "container": {"name": "kafka-go-client-1"}}),
            ("source", {"exe": "/bin/go", "pid": 0, "container": {"name": "kafka-go-client-1"}}),
        ):
            with self.subTest(field=field, replacement=replacement):
                event = connection("kafka", "go")
                event["item"][field] = replacement
                self.assertTrue(validate([json.dumps(event)], "kafka"))

    def test_request_must_match_attributed_tls_connection(self):
        for protocol in ("redis", "mysql"):
            conn = connection(protocol, "go", tls=True)
            unrelated = connection(protocol, "go")
            unrelated["item"]["meta"]["connectionId"] = "plain"
            lines = [json.dumps(conn), json.dumps(unrelated)]
            req = request(protocol, "go")
            mode = protocol + "-tls"
            self.assertEqual(len(validate(lines + [json.dumps(req)], mode)), 3)
            for update in ({"connectionId": "plain"}, {"connectionId": ""}, {"isError": True},
                           {"isError": None}, {"databaseType": "other"}, {"statement": "?"}):
                with self.subTest(protocol=protocol, update=update):
                    bad = {"type": req["type"], "item": {**req["item"], **update}}
                    self.assertEqual(len(validate(lines + [json.dumps(bad)], mode)), 4)

    def test_probe_and_introspection_are_both_required(self):
        for update in ({"tlsProbeTypesDetected": []}, {"tlsProbeIntrospected": False}):
            conn = connection("redis", "go", tls=True)
            conn["item"]["meta"].update(update)
            errors = validate(map(json.dumps, [conn, request("redis", "go")]), "redis-tls")
            self.assertIn("go: missing attributed redis-tls TCP connection", errors)

    def test_unanswered_redis_command_is_not_a_success(self):
        conn = connection("redis", "go")
        req = request("redis", "go")
        del req["item"]["resultType"]
        self.assertIn("go: missing successful decoded redis statement for this client",
                      validate(map(json.dumps, (conn, req)), "redis"))

    def test_mysql_summary_must_match_client_and_success(self):
        conn = json.dumps(connection("mysql", "go"))
        for summary in ("■ go ← COM_QUERY SELECT * FROM go_test OK",
                        "■ go → COM_QUERY SELECT * FROM ruby_test OK",
                        "■ other → COM_QUERY SELECT * FROM go_test OK",
                        "■ go → COM_QUERY SELECT * FROM go_test ERR 1"):
            self.assertEqual(len(validate([conn, summary], "mysql")), 4)
