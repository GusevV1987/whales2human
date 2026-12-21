"""Local source rules, escaping and snapshot integrity. No network calls."""

import csv
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import build, parse, sources, GH


def use(n, terms):
    return f"| 2026-12-20 | person · [proposal]({GH}{n}) | question | {terms} |\n"


class SourceTests(unittest.TestCase):
    def test_stereo_and_new_archive_aliases(self):
        self.assertEqual(sources(421, use(421, "S2BM")), (["bombyx"], 1, ["S2BM"]))
        self.assertEqual(sources(455, use(455, "S2BM S279A"))[0], ["cces", "bombyx"])
        self.assertEqual(sources(450, use(450, "S424M"))[0], ["martinique"])
        self.assertEqual(sources(450, use(450, "peerj.19614"))[0], ["martinique"])
        self.assertEqual(sources(456, use(456, "S63W"))[0], ["watkins"])
        self.assertEqual(sources(441, use(441, "S441A"))[0], ["drift21"])
        self.assertEqual(sources(424, use(424, "S2BMa, S424Ma"))[0], ["other"])

    def test_no_transitive_mentions(self):
        a = use(50, "S19A") + "## S19A Retag\nOriginal CSV.\n\nAlso mentioned by S58B."
        b = use(51, "S424M. No BOMBYX audio used.") + "## S424M Martinique\n"
        c = (
            use(52, "S58B")
            + "## S58B Spectra\nCompare with [S19A](#s19a-retagged-deployment).\n"
        )
        self.assertEqual(sources(50, a)[0], ["S19A"])
        self.assertEqual(sources(51, b)[0], ["martinique"])
        self.assertEqual(sources(52, c)[0], ["spectra"])
        self.assertEqual(
            sources(321, use(321, "S2B SP1 S8D"))[2], ["S2B", "S8D", "SP1"]
        )
        self.assertEqual(sources(52, use(52, "S397G"))[0], ["gulfClicks"])
        line = "2026-12-20 · @owner · [#323](https://github.com/org/name/pull/323) · S19A S58B"
        self.assertEqual(sources(323, line)[:2], (["S19A", "spectra"], 1))

    def test_combined_caribbean_is_not_a_watkins_cut(self):
        self.assertEqual(sources(28, use(28, "S28V"))[0], ["caribbean"])
        self.assertEqual(
            sources(72, use(72, "S14") + "## S14 Eastern Caribbean codas\n")[0],
            ["caribbean"],
        )
        self.assertEqual(
            sources(3, use(3, "S14") + "## S14 Retagged data\n17b37605e56a21fb96")[0],
            ["S19A"],
        )

    def test_exact_owner(self):
        ledger = (
            "# Sources\n"
            + use(42, "S01 #4")
            + use(4, "S05 (see " + GH + "42)")
            + "## S06 Depth\n"
        )
        self.assertEqual(sources(4, ledger), (["S05"], 1, ["S05"]))
        self.assertEqual(sources(42, ledger), (["S01"], 1, ["S01"]))
        self.assertEqual(sources(5, ledger), (["other"], 0, []))

    def test_table_labels_do_not_count_as_source_ids(self):
        self.assertEqual(
            sources(64, use(64, "Table S1, S05 and S64D")),
            (["S05", "drone"], 1, ["S05", "S64D"]),
        )
        self.assertEqual(sources(188, use(188, "S188G"))[0], ["guadeloupe"])
        self.assertEqual(sources(185, use(185, "S185B"))[0], ["bahamas"])

    def test_cc_file(self):
        self.assertEqual(sources(279, use(279, "S279A"))[0], ["cces"])
        self.assertEqual(sources(340, use(340, "public access"))[0], ["other"])
        self.assertEqual(
            sources(6, use(6, "S44") + "## S44 NOAA 10.25921/dyh7-sb91")[0], ["cces"]
        )

    def test_shared_metadata_separate_surveys(self):
        leaf = "## S285A Adrift markers\nAllDetections_wGPS.csv"
        self.assertEqual(
            sources(285, use(285, "S285P S285A") + leaf)[0], ["pascal", "adrift"]
        )
        self.assertEqual(
            sources(279, use(279, "S279A S285A") + leaf)[0], ["cces", "adrift"]
        )
        self.assertEqual(sources(123, use(123, "S285A") + leaf)[0], ["adrift"])

    def test_ambiguous_key(self):
        a = use(15, "S23") + "## S23 Watkins database\n"
        b = (
            use(15, "S23")
            + "## S23 Norway sonar states\n https://doi.org/10.5061/dryad.241m4"
        )
        self.assertEqual(sources(15, a)[0], ["watkins"])
        self.assertEqual(sources(15, b)[0], ["feeding"])

    def test_rich_text(self):
        a = (
            "~~~text\n"
            + use(20, "S01")
            + "~~~\n"
            + use(20, "[S13](#s13-abc)")
            + "## S13 Marking\n 17b37605e56a21fb96\n## S23\n5014421"
        )
        self.assertEqual(sources(20, a), (["S19A"], 1, ["S13"]))
        self.assertEqual(
            sources(20, use(20, "S160W") + use(20, "S174G"))[:2],
            (["norway19", "gulf"], 2),
        )

    def test_record_guards(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            snap = root / "snapshots" / "2026-12-20T165512Z.jsonl"
            snap.parent.mkdir()
            row = dict(
                number=45,
                title="</a><script>alert(1)</script>",
                html_url=GH + "45",
                head="a" * 40,
                state="open",
                merged_at=None,
                draft=False,
            )
            snap.write_text(json.dumps(row) + "\n")
            self.assertEqual(parse(snap)[0]["hash"], "")
            build(snap, root)
            out = (root / "evidence-map.html").read_text()
            self.assertNotIn("<script>alert", out)
            self.assertIn("Ledger unavailable", out)
            self.assertIn("&lt;script&gt;", out)
            self.assertNotIn("@@", out)
            with (root / "coverage.csv").open() as fh:
                self.assertEqual(len(list(csv.DictReader(fh))), 1)
            snap.write_text((json.dumps(row) + "\n") * 2)
            with self.assertRaises(ValueError):
                parse(snap)
            for key, bad in [
                ("number", -10),
                ("head", "../local"),
                ("html_url", "javascript:alert(1)"),
                ("state", "unknown"),
            ]:
                snap.write_text(json.dumps({**row, key: bad}) + "\n")
                with self.assertRaises(ValueError):
                    parse(snap)


if __name__ == "__main__":
    unittest.main()
