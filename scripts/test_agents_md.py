# Copyright (c) 2026-2027 Uchenna Lesedi Manyaka (Uche Labs).
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AGENTS = ROOT / "AGENTS.md"
PATH_RE = re.compile(r"`([^`]+)`")


class AgentsMdTests(unittest.TestCase):
    def test_agents_md_exists_and_stays_short(self):
        self.assertTrue(AGENTS.is_file())
        lines = AGENTS.read_text(encoding="utf-8").splitlines()
        self.assertLessEqual(len(lines), 150)

    def test_agents_md_paths_exist(self):
        text = AGENTS.read_text(encoding="utf-8")
        missing = []
        found = 0
        for match in PATH_RE.findall(text):
            if " " in match or match.startswith("python"):
                continue
            if "/" not in match and match not in {"AGENTS.md", "LICENSE"}:
                continue
            found += 1
            if not (ROOT / match).exists():
                missing.append(match)
        self.assertGreater(found, 0)
        self.assertEqual(missing, [])

    def test_proof_template_exists(self):
        template = ROOT / "templates" / "AGENTS.proof.md"
        self.assertTrue(template.is_file())
        text = template.read_text(encoding="utf-8")
        self.assertIn("SUPPORTED", text)
        self.assertIn("UNPROVEN", text)
        self.assertIn("PROOFLAB_ROOT", text)
        self.assertIn("docs/STATUS.md", text)

    def test_status_files_exist(self):
        self.assertTrue((ROOT / "docs" / "STATUS.md").is_file())
        self.assertTrue((ROOT / "templates" / "STATUS.template.md").is_file())
        agents = AGENTS.read_text(encoding="utf-8")
        self.assertIn("Start here: read `docs/STATUS.md`.", agents)
        self.assertIn("End of session: update `docs/STATUS.md` and the knowledge records.", agents)


if __name__ == "__main__":
    unittest.main()
