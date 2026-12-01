"""Unit and cross-file contract tests for indian-property-drafting."""
import json
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

from docx import Document
from docx.oxml.ns import qn
from docx.shared import Pt

ROOT = Path(__file__).resolve().parent.parent
BASE_DIR = ROOT / "skills" / "_property_drafting_base"

sys.path.insert(0, str(BASE_DIR))
import fix_docx_tables  # noqa: E402


class TestDocxScripts(unittest.TestCase):
    def test_fix_docx_tables_constants_match_transactional_layout(self):
        self.assertEqual(fix_docx_tables.USABLE_WIDTH_CM, 16.0)
        self.assertEqual(fix_docx_tables.DEFAULT_HEADER_FONT_PT, 12)
        for cols, pcts in fix_docx_tables.PROFILES.items():
            self.assertEqual(len(pcts), cols)
            self.assertEqual(sum(pcts), 100)
        self.assertEqual(fix_docx_tables.PROFILES[2], [30, 70])

    def test_fix_table_handles_zero_columns_without_zero_division(self):
        doc = Document()
        table = doc.add_table(rows=1, cols=1)
        tbl_grid = table._tbl.tblGrid
        for grid_col in list(tbl_grid):
            tbl_grid.remove(grid_col)
        self.assertEqual(len(table.columns), 0)
        fix_docx_tables.fix_table(table)

    def test_fix_table_applies_16cm_widths_and_12pt_header(self):
        doc = Document()
        for n_cols in (2, 5):
            table = doc.add_table(rows=2, cols=n_cols)
            for idx, cell in enumerate(table.rows[0].cells):
                cell.text = f"Header {idx + 1}"
            fix_docx_tables.fix_table(table)

            tbl_layout = table._tbl.tblPr.find(qn("w:tblLayout"))
            self.assertIsNotNone(tbl_layout)
            self.assertEqual(tbl_layout.get(qn("w:type")), "fixed")

            grid_cols = table._tbl.tblGrid.findall(qn("w:gridCol"))
            self.assertEqual(len(grid_cols), n_cols)
            total_twips = sum(int(gc.get(qn("w:w"))) for gc in grid_cols)
            self.assertLessEqual(abs(total_twips - int(16.0 * 567)), 10)

            for cell in table.rows[0].cells:
                for para in cell.paragraphs:
                    for run in para.runs:
                        self.assertTrue(run.bold)
                        self.assertEqual(run.font.size, Pt(12))

    def test_build_reference_docx_produces_transactional_styles(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            out_path = Path(tmpdir) / "reference.docx"
            subprocess.run(
                [sys.executable, str(BASE_DIR / "build_reference_docx.py"), str(out_path)],
                check=True,
                capture_output=True,
                text=True,
            )
            doc = Document(str(out_path))
            section = doc.sections[0]
            self.assertAlmostEqual(section.left_margin.cm, 2.5, places=1)
            self.assertAlmostEqual(section.right_margin.cm, 2.5, places=1)
            self.assertAlmostEqual(section.top_margin.cm, 2.5, places=1)
            self.assertAlmostEqual(section.bottom_margin.cm, 2.5, places=1)
            self.assertEqual(doc.styles["Normal"].font.size, Pt(12))
            self.assertEqual(doc.styles["Normal"].paragraph_format.line_spacing, 1.0)
            self.assertEqual(doc.styles["Heading 1"].font.size, Pt(14))
            self.assertTrue(doc.styles["Heading 1"].font.bold)
            self.assertFalse(bool(doc.styles["Heading 1"].font.underline))
            self.assertEqual(doc.styles["Heading 2"].font.size, Pt(12))
            self.assertTrue(doc.styles["Heading 2"].font.bold)
            self.assertFalse(bool(doc.styles["Heading 2"].font.underline))

    def test_pair_md_to_docx_argument_and_preflight_checks(self):
        script = BASE_DIR / "pair_md_to_docx.sh"
        res_no_args = subprocess.run(["bash", str(script)], capture_output=True, text=True)
        self.assertEqual(res_no_args.returncode, 1)

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            missing_md = tmp / "missing.md"
            dummy_ref = tmp / "ref.docx"
            dummy_ref.write_bytes(b"placeholder")
            res_missing_md = subprocess.run(
                ["bash", str(script), str(missing_md), str(dummy_ref)],
                capture_output=True,
                text=True,
            )
            self.assertEqual(res_missing_md.returncode, 2)

            real_md = tmp / "sample.md"
            real_md.write_text("# TITLE\n\n| A | B |\n|---|---|\n| 1 | 2 |\n", encoding="utf-8")
            fake_bin = tmp / "bin"
            fake_bin.mkdir()
            dirname_bin = shutil.which("dirname")
            if dirname_bin:
                (fake_bin / "dirname").symlink_to(dirname_bin)
            res_no_pandoc = subprocess.run(
                ["/bin/bash", str(script), str(real_md), str(dummy_ref)],
                env={"PATH": str(fake_bin)},
                capture_output=True,
                text=True,
            )
            self.assertEqual(res_no_pandoc.returncode, 3)
            self.assertIn("pandoc", res_no_pandoc.stderr.lower())


class TestRepoContracts(unittest.TestCase):
    def test_plugin_json_and_version_sync(self):
        plugin = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
        for key in ("name", "version", "description", "repository"):
            self.assertIn(key, plugin)
        version = plugin["version"]
        changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn(f"## [{version}]", changelog)
        self.assertIn(f"v{version} (current)", readme)

    def test_requirements_declares_python_docx(self):
        req = (ROOT / "requirements.txt").read_text(encoding="utf-8")
        self.assertIn("python-docx", req)

    def test_all_skills_and_agents_exist_with_valid_frontmatter(self):
        expected_skills = [
            "gift-deed-draft",
            "exchange-deed-draft",
            "release-deed-draft",
            "private-trust-deed-draft",
            "wakf-deed-draft",
            "easement-deed-draft",
            "partition-deed-draft",
            "settlement-deed-draft",
            "mortgage-deed-draft",
            "title-investigation-report-draft",
        ]
        for skill in expected_skills:
            self.assertTrue((ROOT / "skills" / skill / "SKILL.md").is_file(), f"Missing skill: {skill}")

        for agent in ("reader", "format", "drafter", "verifier", "refiner", "overseer"):
            agent_file = ROOT / "agents" / agent / f"{agent}.md"
            self.assertTrue(agent_file.is_file(), f"Missing agent: {agent}")
            text = agent_file.read_text(encoding="utf-8")
            self.assertTrue(text.startswith("---\n"))
            fm = text.split("---\n", 2)[1]
            self.assertIn(f"name: {agent}", fm)
            self.assertIn("allowed-tools:", fm)
            if agent == "reader":
                self.assertIn("Write", fm)

    def test_toml_commands_valid_if_present(self):
        commands_dir = ROOT / ".gemini" / "commands"
        if not commands_dir.is_dir():
            self.skipTest(".gemini/commands directory not present in this copy")
        for toml_file in sorted(commands_dir.glob("*.toml")):
            tomllib.loads(toml_file.read_text(encoding="utf-8"))

    def test_truthful_privacy_and_legal_accuracy_contracts(self):
        forbidden_privacy_phrases = [
            "cloud LLM vendors never see",
            "never leaves your machine",
            "LLM-blind",
            "zero data egress",
            "underlying AI runtime never holds real values",
            "underlying AI never holds real values",
        ]
        files_to_check = [
            ROOT / "README.md",
            ROOT / "PRIVACY.md",
            ROOT / "NOTICE.md",
            ROOT / "skills" / "_drafting_common" / "SKILL.md",
            *(ROOT / "agents" / a / f"{a}.md" for a in ("reader", "format", "drafter", "verifier", "refiner", "overseer")),
        ]
        for path in files_to_check:
            content = path.read_text(encoding="utf-8")
            for phrase in forbidden_privacy_phrases:
                self.assertNotIn(phrase.lower(), content.lower(), f"False privacy claim '{phrase}' in {path}")

        reader_text = (ROOT / "agents" / "reader" / "reader.md").read_text(encoding="utf-8")
        self.assertIn("deed-facts.md", reader_text)
        self.assertNotIn("case-facts.md", reader_text)

        overseer_text = (ROOT / "agents" / "overseer" / "overseer.md").read_text(encoding="utf-8")
        self.assertIn("<deal-folder>/final-draft.md", overseer_text)
        self.assertNotIn("one sufficient for Mortgage", overseer_text)

        drafter_text = (ROOT / "agents" / "drafter" / "drafter.md").read_text(encoding="utf-8")
        self.assertNotIn("One witness sufficient for: Mortgage", drafter_text)
        # The phrase may appear only inside the "Do NOT use court-pleading conventions" warning.
        for line in drafter_text.splitlines():
            if "MOST RESPECTFULLY SHEWETH" in line:
                self.assertIn("Do NOT use", line)

        for non_mortgage in (
            "exchange-deed-draft",
            "release-deed-draft",
            "private-trust-deed-draft",
            "wakf-deed-draft",
            "easement-deed-draft",
            "partition-deed-draft",
        ):
            skill_text = (ROOT / "skills" / non_mortgage / "SKILL.md").read_text(encoding="utf-8")
            self.assertNotRegex(skill_text, r"ONE witness.*Section 59 TPA|one is sufficient under Section 59 TPA")

        partition_text = (ROOT / "skills" / "partition-deed-draft" / "SKILL.md").read_text(encoding="utf-8")
        self.assertNotIn("Section 7 Indian Stamp Act", partition_text)
        self.assertNotIn("Order 34 CPC", partition_text)
        self.assertIn("Article 45", partition_text)

        tir_text = (ROOT / "skills" / "title-investigation-report-draft" / "SKILL.md").read_text(encoding="utf-8")
        self.assertNotIn("Section 173", tir_text)

        mh_text = (ROOT / "state-config" / "exemplars" / "maharashtra.md").read_text(encoding="utf-8")
        self.assertNotIn("[bench city]", mh_text)
        self.assertIn("Maharashtra Stamp Act 1958", mh_text)

        wb_text = (ROOT / "state-config" / "exemplars" / "west-bengal.md").read_text(encoding="utf-8")
        self.assertNotIn("Hindu Mitakshara law", wb_text)


if __name__ == "__main__":
    unittest.main()
