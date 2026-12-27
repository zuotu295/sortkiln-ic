"""Offline state tests. The oracle is scripted, not a GenVM emulator."""
import json
import sys
import unittest
from types import SimpleNamespace as NS
from unittest.mock import patch

gl = NS(Contract=object, public=NS(view=lambda f: f, write=lambda f: f),
        vm=NS(UserError=ValueError), message=NS(sender_address="owner"),
        nondet=NS(), eq_principle=NS(strict_eq=lambda f: f()))
with patch.dict(sys.modules, genlayer=NS(gl=gl, TreeMap=dict)):
    from contracts.main import Sortkiln, findings


A, B, C, D, E = ["0x" + ch * 40 for ch in "abcde"]
TEXT = "Original testimony"


class TestState(unittest.TestCase):
    def setUp(self):
        gl.message.sender_address = A
        self.app = Sortkiln()
        self.app.records = {}


    def vote(self, *values):
        def reply(prompt):
            schema = json.loads(prompt.split("Schema: ")[1].split(" CONTEXT:")[0])
            return json.dumps(dict(zip(schema, values), quote="Original"))
        gl.nondet.exec_prompt = reply

    def state(self, key=A):
        return json.loads(self.app.inspect_record(key))

    def reject(self, method, *args):
        before = self.app.records.copy()
        with self.assertRaises(ValueError):
            method(*args)
        self.assertEqual(before, self.app.records)

    def test_unanchored(self):
        self.vote("OK")
        self.reject(findings, "test", [], "unrelated", {"check": ["OK"]})

    def test_invalid_label(self):
        self.vote("INVENTED")
        self.reject(findings, "test", [], TEXT, {"check": ["OK"]})

    def test_reinspection(self):
        k = A + "/X"
        self.app.dispatch("X", B, C, 100, 3, TEXT)
        self.reject(self.app.examine, k, 0, TEXT)
        gl.message.sender_address = B
        self.vote("BATTERY", "DIRECT", "CONFLICT", "NONE")
        self.app.examine(k, 0, TEXT)
        self.reject(self.app.examine, k, 1, TEXT)
        gl.message.sender_address = C
        self.vote("PAPER", "HEARSAY", "AGREE", "NONE")
        self.app.examine(k, 1, TEXT)
        self.assertEqual(self.state(k)["route"], "quarantine")
        self.vote("PAPER", "DIRECT", "AGREE", "CLEARED")
        self.app.examine(k, 2, TEXT)
        self.assertEqual(self.state(k)["route"], "paper")
        self.reject(self.app.examine, k, 3, TEXT)

    def test_cutoff(self):
        self.reject(self.app.dispatch, "Z", B, B, 100, 4, TEXT)
        self.app.dispatch("Y", B, C, 100, 4, TEXT)
        gl.message.sender_address = B
        self.vote("PAPER", "DIRECT", "AGREE", "NONE")
        self.app.examine(A+"/Y", 0, TEXT)
        self.assertEqual(self.state(A+"/Y")["route"], "resort")
