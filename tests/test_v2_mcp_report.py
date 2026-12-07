"""
Unit tests for PICEE-PA v2.0.0 MCP Middleware and Art. 116 / AgID 169/2026 Audit Report.
"""

import sys
import unittest
from pathlib import Path

SRC_DIR = Path(__file__).resolve().parent.parent / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from picee import (
    ActionClass,
    PiceeMcpMiddleware,
    PiceePaGuard,
    __version__,
    generate_pa_audit_report,
)
from picee.cli import main as cli_main


class TestV2McpAndAuditReport(unittest.TestCase):
    def test_01_mcp_tool_call_blocks_exclusive_l3_and_allows_signed_l3(self):
        guard = PiceePaGuard(ipa_code="C_F839_NA", office_code="UOR_TRANSIZIONE_DIGITALE")
        mcp = PiceeMcpMiddleware(guard=guard)
        mcp.register_tool(
            "approve_award",
            lambda cig: {"cig": cig, "awarded": True},
            action_class=ActionClass.L3,
        )

        # 1. Fail-closed on exclusive algorithmic decision (CdS 8472/2019)
        blocked_resp = mcp.handle_jsonrpc(
            {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/call",
                "params": {
                    "name": "approve_award",
                    "arguments": {
                        "cig": "B999888777",
                        "_picee_governance": {
                            "rup_name": "Ing. RUP",
                            "rup_tax_code": "LMBVLR80A01F839X",
                            "digital_signature_token": "sig",
                            "is_exclusive_algorithmic": True,
                        },
                    },
                },
            }
        )
        self.assertIn("error", blocked_resp)
        self.assertEqual(blocked_resp["error"]["data"]["decision"], "DENY")

        # 2. Signed non-exclusive L3 call passes + yields ModI + AEB evidence
        ok_resp = mcp.handle_jsonrpc(
            {
                "jsonrpc": "2.0",
                "id": 2,
                "method": "tools/call",
                "params": {
                    "name": "approve_award",
                    "arguments": {
                        "cig": "B999888777",
                        "_picee_governance": {
                            "rup_name": "Ing. RUP",
                            "rup_tax_code": "LMBVLR80A01F839X",
                            "digital_signature_token": "eidas:spid:signed-ok",
                            "is_exclusive_algorithmic": False,
                        },
                    },
                },
            }
        )
        self.assertIn("result", ok_resp)
        self.assertEqual(ok_resp["result"]["_picee_evidence"]["decision"], "ALLOW")
        self.assertIsNotNone(ok_resp["result"]["_picee_evidence"]["modi_message_id"])

        # 3. Compliance Audit Report renders intact Merkle verification
        report_md = generate_pa_audit_report(guard.ledger, ipa_code="C_F839_NA", procedure_ref="GARA_B999888777")
        self.assertIn("VERIFICATA (INTATTA)", report_md)
        self.assertIn("Det. DG n. 169/2026", report_md)
        self.assertIn("Art. 116", report_md)

    def test_02_mcp_rejects_unknown_method_or_tool(self):
        mcp = PiceeMcpMiddleware()
        bad_method = mcp.handle_jsonrpc({"jsonrpc": "2.0", "id": 10, "method": "tools/list"})
        bad_tool = mcp.handle_jsonrpc({"jsonrpc": "2.0", "id": 11, "method": "tools/call", "params": {"name": "ghost"}})
        self.assertEqual(bad_method["error"]["code"], -32600)
        self.assertEqual(bad_tool["error"]["code"], -32601)

    def test_03_version_and_cli_report(self):
        self.assertEqual(__version__, "2.0.0")
        self.assertEqual(cli_main(["version"]), 0)
        self.assertEqual(cli_main(["report"]), 0)


if __name__ == "__main__":
    unittest.main()
