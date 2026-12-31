"""Integrity checks for the cleaned tables, figures and source documents.

The package has no analysis code of its own, so these tests guard the files
themselves: every CSV parses, the cleaned tables keep the columns the README
describes, the event panel covers the three cases, and the figures and source
documents are present and not truncated.
"""
from __future__ import annotations

import csv
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TRADE = ROOT / "data" / "processed" / "Cleaned_Trade:macro data controls"
UNGA = ROOT / "data" / "processed" / "Cleaned_UNGA voting and GPR data"
RAW_TRADE = ROOT / "data" / "raw" / "Raw_Trade:macro data controls"
RAW_UNGA = ROOT / "data" / "raw" / "Raw_UNGA Voting & GPR data"
FIGURES = ROOT / "output" / "figures_and_tables"

CASE_IDS = ("IDN-EU-PALMOIL-DS593", "PHL-CHN-BANANAS-2012", "USA-IND-SOLAR-DS456")
COUNTRIES = ("CHN", "IDN", "IND", "PHL", "USA")
# Comtrade downloads kept as received: the header names 47 columns for 48
# fields, so the final field of each row is unnamed. See the README.
RAGGED_EXTRACTS = {"PH banana export to CHN.csv", "TradeData_8_17_2025_23_42_56.csv"}


def read_csv(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        rows = list(reader)
        return list(reader.fieldnames or []), rows


class TestCsvFiles(unittest.TestCase):
    def test_every_csv_parses_with_consistent_rows(self) -> None:
        paths = sorted((ROOT / "data").rglob("*.csv"))
        self.assertGreater(len(paths), 30)
        for path in paths:
            with path.open(encoding="utf-8-sig", newline="") as handle:
                rows = list(csv.reader(handle))
            self.assertGreaterEqual(len(rows), 2, path.name)
            width = len(rows[0])
            self.assertGreater(width, 1, path.name)
            data_widths = {len(row) for row in rows[1:]}
            self.assertEqual(len(data_widths), 1, path.name)
            data_width = data_widths.pop()
            if path.name in RAGGED_EXTRACTS:
                self.assertEqual(data_width, width + 1, path.name)
            else:
                self.assertEqual(data_width, width, path.name)


class TestCleanedTradeTables(unittest.TestCase):
    def test_trade_clean_columns_and_cases(self) -> None:
        header, rows = read_csv(TRADE / "trade_clean.csv")
        self.assertEqual(
            header,
            [
                "reporter_iso3",
                "partner_iso3",
                "hs_code",
                "product",
                "period",
                "trade_flow",
                "value_usd",
                "quantity",
                "unit",
                "source_file",
            ],
        )
        self.assertGreater(len(rows), 1000)
        self.assertTrue(set(row["trade_flow"] for row in rows) <= {"export", "import"})
        products = {row["product"] for row in rows}
        self.assertIn("Bananas", products)
        self.assertIn("Palm Oil", products)
        hs_codes = Counter(row["hs_code"] for row in rows)
        self.assertEqual(hs_codes["803"], 107)
        self.assertIn("1511", hs_codes)

    def test_macro_clean_columns_and_countries(self) -> None:
        header, rows = read_csv(TRADE / "macro_clean.csv")
        self.assertEqual(
            header,
            [
                "country_iso3",
                "period",
                "gdp_growth_yoy",
                "cpi_yoy",
                "fx_usd",
                "policy_uncertainty",
                "source_file",
            ],
        )
        self.assertGreater(len(rows), 500)
        self.assertTrue(set(row["country_iso3"] for row in rows) <= {"", "IND"})
        self.assertTrue(any(row["policy_uncertainty"] for row in rows))

    def test_palm_oil_and_banana_extracts_are_present(self) -> None:
        for name in (
            "palm_oil_controls.csv",
            "PH banana export to CHN.csv",
            "Comtrade_tidy___EUU_imports_from_IDN__HS1511___USD.csv",
            "EUU_IDN_HS1511___annual_USD__aggregates_.csv",
        ):
            header, rows = read_csv(TRADE / name)
            self.assertGreater(len(rows), 0, name)
            self.assertGreater(len(header), 1, name)


class TestEventPanel(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.header, cls.rows = read_csv(UNGA / "master_events_geopolitics_panel.csv")

    def test_columns_and_case_coverage(self) -> None:
        self.assertEqual(
            self.header,
            [
                "case_id",
                "ds_code",
                "complainant_iso3",
                "respondent_iso3",
                "product",
                "topic",
                "event_type",
                "event_date",
                "event_qtr",
                "venue",
                "report_url",
                "enforcement_strength",
                "settlement_text",
                "notes",
                "year",
                "event_qtr_start",
                "complainant_agree_usa_strict",
                "complainant_agree_chn_strict",
                "respondent_agree_usa_strict",
                "respondent_agree_chn_strict",
                "gpr_complainant",
                "gpr_respondent",
                "gpr_spread",
            ],
        )
        self.assertEqual(len(self.rows), 20)
        self.assertEqual(set(row["case_id"] for row in self.rows), set(CASE_IDS))

    def test_every_event_has_a_type_date_and_venue(self) -> None:
        for row in self.rows:
            self.assertTrue(row["event_type"].strip(), row["case_id"])
            self.assertTrue(row["venue"].strip(), row["case_id"])
            self.assertRegex(row["event_date"], r"^\d{4}-\d{2}-\d{2}$", row["case_id"])
            self.assertTrue(row["event_qtr"].strip(), row["case_id"])

    def test_dispute_numbers_stay_within_their_case(self) -> None:
        codes = {row["case_id"]: set() for row in self.rows}
        for row in self.rows:
            codes[row["case_id"]].add(row["ds_code"])
        self.assertEqual(codes["IDN-EU-PALMOIL-DS593"], {"DS593"})
        self.assertEqual(codes["USA-IND-SOLAR-DS456"], {"DS456"})
        self.assertEqual(codes["PHL-CHN-BANANAS-2012"], {""})
        for row in self.rows:
            if row["case_id"] == "PHL-CHN-BANANAS-2012":
                self.assertEqual(row["venue"], "Bilateral/AdHoc")


class TestGeopoliticalRiskAndVotingTables(unittest.TestCase):
    def test_quarterly_gpr_series_covers_five_countries(self) -> None:
        header, rows = read_csv(UNGA / "gpr_quarterly_IDN_IND_PHL_CHN_USA.csv")
        self.assertEqual(header, ["country_iso3", "quarter_start", "gprh_raw_q"])
        self.assertEqual(Counter(row["country_iso3"] for row in rows), {c: 484 for c in COUNTRIES})
        quarters = sorted({row["quarter_start"] for row in rows})
        self.assertEqual(len(quarters), 484)
        self.assertTrue(all(q[5:7] in {"01", "04", "07", "10"} and q[8:] == "01" for q in quarters))

    def test_monthly_gpr_series_has_twelve_months_per_year(self) -> None:
        header, rows = read_csv(UNGA / "gpr_monthly_IDN_IND_PHL_CHN_USA.csv")
        self.assertEqual(header, ["country_iso3", "date", "gprh_raw"])
        self.assertEqual(set(row["country_iso3"] for row in rows), set(COUNTRIES))
        self.assertEqual(len(rows), 5 * 12 * 121)

    def test_unga_alignment_and_crosswalk(self) -> None:
        header, rows = read_csv(UNGA / "unga_alignment_annual (1).csv")
        self.assertIn("agree_usa_strict", header)
        self.assertIn("agree_chn_strict", header)
        self.assertGreater(len(rows), 100)
        header, rows = read_csv(UNGA / "crosswalk_ARES_to_voteid_FINAL.csv")
        self.assertEqual(header, ["resolution_code", "res_key", "vote_id", "vote_date"])
        self.assertGreater(len(rows), 1000)


class TestOutputsAndSources(unittest.TestCase):
    def test_figures_are_png_files(self) -> None:
        figures = sorted(FIGURES.glob("*.png"))
        self.assertGreaterEqual(len(figures), 13)
        for figure in figures:
            with figure.open("rb") as handle:
                signature = handle.read(8)
            self.assertEqual(signature, b"\x89PNG\r\n\x1a\n", figure.name)
            self.assertGreater(figure.stat().st_size, 5000, figure.name)

    def test_slide_deck_is_a_powerpoint_file(self) -> None:
        deck = ROOT / "presentation_slides" / "VIID Slides.pptx"
        self.assertTrue(deck.is_file())
        with deck.open("rb") as handle:
            self.assertEqual(handle.read(2), b"PK")

    def test_source_reports_and_gpr_code_are_present(self) -> None:
        for name in (
            "WTO _ dispute settlement - the disputes - DS593_ European Union - Certain Measures Concerning Palm Oil and Oil Palm Crop-Based Biofuels.pdf",
            "panel report EU-Indonesia palm oil.pdf",
            "Panel report India-US WTO.pdf",
            "india-certain-measures-relating-to-solar-cells-and-solar-modules-india-solar-cells-span-ds456.pdf",
            "caldara-iacoviello-2022-measuring-geopolitical-risk.pdf",
        ):
            path = RAW_UNGA / name
            self.assertTrue(path.is_file(), name)
            with path.open("rb") as handle:
                self.assertEqual(handle.read(5), b"%PDF-", name)
            self.assertGreater(path.stat().st_size, 10000, name)
        for name in ("run_replication_country_gpr.do", "run_figures_tables.do"):
            self.assertTrue((RAW_UNGA / name).is_file(), name)
        self.assertTrue((RAW_TRADE / "TradeData.json").is_file())

    def test_no_empty_data_files(self) -> None:
        empty = [
            path
            for path in ROOT.rglob("*")
            if path.is_file() and ".git" not in path.parts and path.name != ".gitkeep" and path.stat().st_size == 0
        ]
        self.assertEqual(empty, [])


if __name__ == "__main__":
    unittest.main()
