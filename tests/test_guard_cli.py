"""
Unit tests for PICEE-PA v1.4 runtime guard (@govern_pa_action / PiceePaGuard) and CLI.
"""

import sys
import unittest
from pathlib import Path

SRC_DIR = Path(__file__).resolve().parent.parent / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from picee import (
    ActionClass,
    Decision,
    PiceeGovernanceViolation,
    PiceePaGuard,
    __version__,
    govern_pa_action,
)
from picee.cli import main as cli_main


class TestGuardAndCli(unittest.TestCase):
    def test_01_l0_assistive_action_allowed_and_audited(self):
        guard = PiceePaGuard()

        @govern_pa_action(action="doc.summarize", action_class=ActionClass.L0, guard=guard)
        def summarize(text: str) -> str:
            return text[:10]

        outcome = summarize("Delibera di Giunta 2026", governance={"rup_name": "RUP Test", "rup_tax_code": "TST123"})
        self.assertEqual(outcome.decision, Decision.ALLOW)
        self.assertEqual(outcome.result, "Delibera d")
        ok, _, _ = guard.ledger.verify_integrity()
        self.assertTrue(ok)
        self.assertEqual(len(guard.ledger), 1)
        self.assertIsNotNone(outcome.modi_envelope)

    def test_02_l3_exclusive_algorithmic_decision_fails_closed(self):
        guard = PiceePaGuard()

        @govern_pa_action(action="decree.sign", action_class=ActionClass.L3, guard=guard)
        def issue_act() -> str:
            return "ISSUED"

        with self.assertRaises(PiceeGovernanceViolation) as ctx:
            issue_act(
                governance={
                    "rup_name": "RUP Test",
                    "rup_tax_code": "TST123",
                    "is_exclusive_algorithmic": True,
                    "digital_signature_token": "sig-valid",
                }
            )
        self.assertEqual(ctx.exception.decision, Decision.DENY)
        self.assertEqual(len(guard.ledger), 1)
        ok, _, _ = guard.ledger.verify_integrity()
        self.assertTrue(ok)

    def test_03_l2_without_rollback_fails_closed(self):
        guard = PiceePaGuard()

        def mutate_registry() -> bool:
            return True

        with self.assertRaises(PiceeGovernanceViolation) as ctx:
            guard.execute_guarded(
                mutate_registry,
                action="registry.update",
                resource="registry/item-1",
                purpose="Reversible update without rollback",
                action_class=ActionClass.L2,
                rup_name="RUP Test",
                rup_tax_code="TST123",
                digital_signature_token="sig-1",
            )
        self.assertIn("rollback", ctx.exception.reason)

    def test_04_l3_signed_with_rup_imputation_succeeds(self):
        guard = PiceePaGuard(ipa_code="REG_CAMPANIA")

        @govern_pa_action(action="award.approve", action_class=ActionClass.L3, guard=guard)
        def approve_award(cig: str) -> str:
            return f"APPROVED:{cig}"

        outcome = approve_award(
            "B123456789",
            governance={
                "rup_name": "Ing. Valerio Test",
                "rup_tax_code": "LMBVLR80A01F839X",
                "digital_signature_token": "eidas:spid:token-ok",
                "is_exclusive_algorithmic": False,
            },
        )
        self.assertEqual(outcome.result, "APPROVED:B123456789")
        self.assertEqual(outcome.modi_envelope.issuer_ipa, "REG_CAMPANIA")

    def test_05_cli_simulate_and_version(self):
        self.assertEqual(cli_main(["version"]), 0)
        self.assertEqual(cli_main(["simulate"]), 0)
        self.assertEqual(__version__, "1.4.0")


if __name__ == "__main__":
    unittest.main()
