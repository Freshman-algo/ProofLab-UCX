# Copyright (c) 2026-2027 Uchenna Lesedi Manyaka (Uche Labs).
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from claim_board import (
    build_project_board,
    detect_uchex_python,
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

    def write_fake_uchex(self, folder, gate_source):
        root = Path(folder)
        lab = root / "lab"
        lab.mkdir()
        (lab / "gate.py").write_text(gate_source, encoding="utf-8")
        return root

    def test_uchex_python_success_supports_stop(self):
        with tempfile.TemporaryDirectory() as folder:
            uchex = self.write_fake_uchex(
                folder,
                "import json\nprint(json.dumps({'decision': 'STOP', 'justified': False, 'reasons': ['fixture']}))\n",
            )
            board = build_project_board(uchex=uchex, uchex_python=sys.executable)
        row = next(claim for claim in board["claims"] if claim["id"] == "uchex-gate-stop")
        self.assertEqual(row["verdict"], "SUPPORTED")
        self.assertIn("decision=STOP", row["evidence"][0]["quote"])

    def test_gate_failure_reports_missing_numpy(self):
        with tempfile.TemporaryDirectory() as folder:
            uchex = self.write_fake_uchex(
                folder,
                "raise ModuleNotFoundError(\"No module named 'numpy'\")\n",
            )
            board = build_project_board(uchex=uchex, uchex_python=sys.executable)
        row = next(claim for claim in board["claims"] if claim["id"] == "uchex-gate-stop")
        self.assertEqual(row["verdict"], "UNPROVEN")
        self.assertIn("gate.py failed:", row["reason"])
        self.assertIn("numpy", row["reason"])
        self.assertIn("--uchex-python", row["reason"])
        self.assertNotEqual(row["reason"], "No gate decision was available.")

    def test_detect_uchex_python_prefers_venv(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            unix = root / ".venv" / "bin" / "python"
            windows = root / ".venv" / "Scripts" / "python.exe"
            unix.parent.mkdir(parents=True)
            windows.parent.mkdir(parents=True)
            unix.write_text("", encoding="utf-8")
            windows.write_text("", encoding="utf-8")
            detected = detect_uchex_python(root)
        self.assertEqual(detected, windows)

    def init_razor_repo(self, folder, qualified_text):
        root = Path(folder)
        (root / "docs").mkdir()
        (root / "Experts").mkdir()
        (root / "docs" / "QUALIFICATION.md").write_text(qualified_text, encoding="utf-8")
        (root / "Experts" / "MK1_Razor.mq5").write_text("// engine v1\n", encoding="utf-8")
        subprocess.run(["git", "init"], cwd=root, check=True, capture_output=True)
        subprocess.run(["git", "config", "user.email", "fixture@example.invalid"], cwd=root, check=True, capture_output=True)
        subprocess.run(["git", "config", "user.name", "fixture"], cwd=root, check=True, capture_output=True)
        subprocess.run(["git", "add", "."], cwd=root, check=True, capture_output=True)
        subprocess.run(["git", "commit", "-m", "qualified engine"], cwd=root, check=True, capture_output=True)
        commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True).strip()
        (root / "docs" / "QUALIFICATION.md").write_text(
            qualified_text.replace("COMMIT", commit),
            encoding="utf-8",
        )
        subprocess.run(["git", "add", "docs/QUALIFICATION.md"], cwd=root, check=True, capture_output=True)
        subprocess.run(["git", "commit", "-m", "record qualification"], cwd=root, check=True, capture_output=True)
        return root, commit

    def test_docs_only_drift_keeps_qualification_supported(self):
        with tempfile.TemporaryDirectory() as folder:
            root, commit = self.init_razor_repo(
                folder,
                "# Qualification record\n\n**Current Razor tree is fully qualified on the PC Strategy Tester at `COMMIT`.**\n",
            )
            (root / "README.md").write_text("docs only\n", encoding="utf-8")
            subprocess.run(["git", "add", "README.md"], cwd=root, check=True, capture_output=True)
            subprocess.run(["git", "commit", "-m", "docs only"], cwd=root, check=True, capture_output=True)
            from claim_board import score_qualification

            rows = score_qualification(root / "docs" / "QUALIFICATION.md", razor=root)
        row = next(claim for claim in rows if claim["id"] == "razor-current-tree-qualified")
        self.assertEqual(row["verdict"], "SUPPORTED")
        self.assertIn(commit[:7], row["reason"])

    def test_engine_change_requires_requalification(self):
        with tempfile.TemporaryDirectory() as folder:
            root, _commit = self.init_razor_repo(
                folder,
                "# Qualification record\n\n**Current Razor tree is fully qualified on the PC Strategy Tester at `COMMIT`.**\n",
            )
            (root / "Experts" / "MK1_Razor.mq5").write_text("// engine v2\n", encoding="utf-8")
            from claim_board import score_qualification

            rows = score_qualification(root / "docs" / "QUALIFICATION.md", razor=root)
        row = next(claim for claim in rows if claim["id"] == "razor-current-tree-qualified")
        self.assertEqual(row["verdict"], "CONTRADICTED")
        self.assertIn("needs requalification", row["reason"])
        self.assertNotEqual(row["verdict"], "SUPPORTED")

    def test_fully_qualified_without_engine_proof_stays_unproven(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "QUALIFICATION.md"
            path.write_text(
                "# Qualification record\n\n**Current Razor tree is fully qualified on the PC Strategy Tester at `a7a85595`.**\n",
                encoding="utf-8",
            )
            from claim_board import score_qualification

            rows = score_qualification(path, razor=folder)
        row = next(claim for claim in rows if claim["id"] == "razor-current-tree-qualified")
        self.assertEqual(row["verdict"], "UNPROVEN")
        self.assertNotEqual(row["verdict"], "SUPPORTED")

    def test_cli_uchex_python_option(self):
        with tempfile.TemporaryDirectory() as folder:
            uchex = self.write_fake_uchex(
                folder,
                "import json\nprint(json.dumps({'decision': 'STOP', 'justified': False}))\n",
            )
            result = run_cli(["--uchex", str(uchex), "--uchex-python", sys.executable])
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        board = json.loads(result.stdout)
        row = next(claim for claim in board["claims"] if claim["id"] == "uchex-gate-stop")
        self.assertEqual(row["verdict"], "SUPPORTED")


if __name__ == "__main__":
    unittest.main()
