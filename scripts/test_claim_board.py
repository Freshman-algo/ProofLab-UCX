# Copyright (c) 2026-2027 Uchenna Lesedi Manyaka (Uche Labs).
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from claim_board import (
    build_project_board,
    evaluate_spec,
    score_gate,
    score_rx2_traces,
    score_source,
)

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = Path(__file__).with_name("claim_board.py")
FIXTURE = ROOT / "examples" / "claim-board"


def run_cli(args):
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        capture_output=True,
        text=True,
        check=False,
    )


class ClaimBoardTests(unittest.TestCase):
    def test_missing_traces_are_unproven(self):
        row = score_rx2_traces(FIXTURE / "missing-folder")
        self.assertEqual(row["verdict"], "UNPROVEN")
        self.assertEqual(row["evidence"][0]["status"], "missing")

    def test_valid_fixture_traces_are_supported(self):
        row = score_rx2_traces(FIXTURE)
        self.assertEqual(row["verdict"], "SUPPORTED")
        self.assertTrue(any(item["status"] == "present" for item in row["evidence"]))

    def test_invalid_trace_is_contradicted(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "RX2_bad.done.tsv"
            target.write_text((FIXTURE / "invalid" / "RX2_fixture-bad.done.tsv").read_text(encoding="utf-8"), encoding="utf-8")
            row = score_rx2_traces(folder)
        self.assertEqual(row["verdict"], "CONTRADICTED")

    def test_gate_stop_is_supported_and_go_is_contradicted(self):
        stop = score_gate(json.loads((FIXTURE / "gate-stop.json").read_text(encoding="utf-8")))
        go = score_gate(json.loads((FIXTURE / "gate-go.json").read_text(encoding="utf-8")))
        missing = score_gate(None)
        self.assertEqual(stop["verdict"], "SUPPORTED")
        self.assertEqual(go["verdict"], "CONTRADICTED")
        self.assertEqual(missing["verdict"], "UNPROVEN")

    def test_transcript_quote_does_not_prove_the_spoken_result(self):
        rows = score_source(
            {
                "id": "fixture-transcript",
                "kind": "youtube",
                "title": "Fixture transcript",
                "path": str(FIXTURE / "transcript.txt"),
                "quote": "The tester filled every injected request on the December gold sample.",
            }
        )
        self.assertEqual(rows[0]["verdict"], "SUPPORTED")
        self.assertEqual(rows[1]["verdict"], "UNPROVEN")

    def test_missing_quote_stays_unproven(self):
        rows = score_source({"id": "empty", "kind": "article", "title": "No quote", "url": "https://example.invalid"})
        self.assertEqual(rows[0]["verdict"], "UNPROVEN")
        self.assertEqual(rows[1]["verdict"], "UNPROVEN")

    def test_fixture_board_never_marks_live_profit_green(self):
        spec = json.loads((FIXTURE / "board.json").read_text(encoding="utf-8"))
        board = evaluate_spec(spec, FIXTURE)
        by_id = {row["id"]: row for row in board["claims"]}
        self.assertEqual(by_id["razor-rx2-traces-valid"]["verdict"], "SUPPORTED")
        self.assertEqual(by_id["razor-current-tree-qualified"]["verdict"], "CONTRADICTED")
        self.assertEqual(by_id["razor-executes-safely"]["verdict"], "UNPROVEN")
        self.assertEqual(by_id["uchex-gate-stop"]["verdict"], "SUPPORTED")
        self.assertEqual(by_id["prooflab-ci-green"]["verdict"], "SUPPORTED")
        self.assertEqual(by_id["uchex-ci-green"]["verdict"], "UNPROVEN")
        self.assertEqual(by_id["live-profit"]["verdict"], "UNPROVEN")
        self.assertEqual(by_id["source-fixture-transcript-fact"]["verdict"], "UNPROVEN")

    def test_project_board_without_evidence_is_unproven(self):
        board = build_project_board()
        verdicts = {row["id"]: row["verdict"] for row in board["claims"]}
        self.assertEqual(verdicts["razor-rx2-traces-valid"], "UNPROVEN")
        self.assertEqual(verdicts["razor-executes-safely"], "UNPROVEN")
        self.assertEqual(verdicts["uchex-gate-stop"], "UNPROVEN")
        self.assertEqual(verdicts["prooflab-ci-green"], "UNPROVEN")
        self.assertEqual(verdicts["youtube-transcript-supplied"], "UNPROVEN")
        self.assertNotIn("SUPPORTED", verdicts.values())

    def test_cli_text_and_json(self):
        text = run_cli([str(FIXTURE / "board.json"), "--format", "text"])
        payload = run_cli([str(FIXTURE / "board.json")])
        self.assertEqual(text.returncode, 0)
        self.assertEqual(payload.returncode, 0)
        self.assertIn("UNPROVEN: Razor executes safely", text.stdout)
        self.assertIn("UNPROVEN is never shown as green.", text.stdout)
        board = json.loads(payload.stdout)
        self.assertEqual(board["schema"], "prooflab-claim-board/1")

    def test_supported_without_evidence_is_impossible(self):
        from claim_board import claim_row

        row = claim_row("x", "empty", "SUPPORTED", "should flip", [])
        self.assertEqual(row["verdict"], "UNPROVEN")


if __name__ == "__main__":
    unittest.main()
