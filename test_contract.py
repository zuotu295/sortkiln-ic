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
    from contracts.main import Sortkiln, decide


class TestState(unittest.TestCase):
    def setUp(self):
        gl.message.sender_address = "owner"
        self.app = Sortkiln()
        self.app.records = {}

    def vote(self, label):
        gl.nondet.exec_prompt = lambda prompt: label

    def state(self, key="owner"):
        return json.loads(self.app.inspect_record(key))

    def reject(self, method, *args):
        before = self.app.records.copy()
        with self.assertRaises(ValueError):
            method(*args)
        self.assertEqual(before, self.app.records)

    def test_invalid_output(self):
        self.vote("invented")
        self.reject(decide, "test", "evidence", ["YES", "NO"])

    def test_threshold(self):
        self.vote("FIBRE")
        self.app.intake("Q", 0, "Clean paper", 970)
        self.vote("REJECT")
        self.app.intake("Q", 1, "Wet paper", 30)
        self.assertEqual(self.state("owner/Q")["route"], "paper")
        self.app.intake("Q", 2, "Wet paper", 1)
        self.assertEqual(self.state("owner/Q")["route"], "resort")
        self.app.seal("Q", 3)
        self.reject(self.app.intake, "Q", 3, "New paper", 1)

    def test_locks(self):
        for kind, route in (("HOLD", "inspection"), ("HAZARD", "quarantine")):
            self.vote(kind)
            self.app.intake(kind, 0, "Unclear material", 1)
            self.assertEqual(self.state("owner/" + kind)["route"], route)
            self.reject(self.app.seal, kind, 1)
