"""The frozen-text hash commands of legal/references/churn.md section 3, on a small fixture."""

import json
import subprocess
import tempfile
import unittest
from pathlib import Path

AWK = "index($0,s){f=1} f{print} index($0,e){f=0}"


def sh(cmd, cwd):
    return subprocess.run(cmd, shell=True, cwd=cwd, check=True, capture_output=True, text=True).stdout.split()[0]


def json_hash(path, key, cwd):
    path_json = json.dumps(key)
    return sh(f"jq -S -c 'getpath({path_json})' {path} | sha256sum", cwd)


def block_hash(path, start, end, cwd):
    return sh(f"awk -v s='{start}' -v e='{end}' '{AWK}' {path} | tr -d '\\r' | sha256sum", cwd)


class FrozenHashTest(unittest.TestCase):
    def test_json_subtree_ignores_other_keys_order_and_whitespace(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "a.json").write_text('{"ui": {"ok": "Save"}, "legal": {"cgv": {"b": "2", "a": "1"}}}')
            base = json_hash("a.json", ["legal", "cgv"], d)
            (root / "a.json").write_text('{\n "legal": {"cgv": {"a": "1", "b": "2"}},\n "ui": {"ok": "Store"}}')
            self.assertEqual(base, json_hash("a.json", ["legal", "cgv"], d))
            (root / "a.json").write_text('{"ui": {"ok": "Save"}, "legal": {"cgv": {"b": "2", "a": "changed"}}}')
            self.assertNotEqual(base, json_hash("a.json", ["legal", "cgv"], d))

    def test_marker_block_ignores_text_outside_and_crlf(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            body = "<Page>\n  <p>other</p>\n  {/* legal:cgu:start */}\n  <p>Terms body</p>\n  {/* legal:cgu:end */}\n  <p>footer</p>\n</Page>\n"
            (root / "c.tsx").write_text(body)
            args = ("c.tsx", "legal:cgu:start", "legal:cgu:end", d)
            base = block_hash(*args)
            (root / "c.tsx").write_bytes(body.replace("other", "unrelated edit").replace("\n", "\r\n").encode())
            self.assertEqual(base, block_hash(*args))
            (root / "c.tsx").write_text(body.replace("Terms body", "Terms body changed"))
            self.assertNotEqual(base, block_hash(*args))


if __name__ == "__main__":
    unittest.main()
