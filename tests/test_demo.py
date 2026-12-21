import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from agent import Catalog, offline_plan, execute, condition, matches
from ingest import build, extract, number, bounds

class DemoTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.path = ROOT / "catalog/catalog.xlsx"
        cls.catalog = Catalog(cls.path)
        cls.queries = json.loads((ROOT / "docs/queries.json").read_text())

    def test_catalog_and_provenance(self):
        wb = load_workbook(self.path, read_only=True, data_only=True)
        rows = list(wb["Catalog"].values)
        self.assertEqual(len(rows) - 1, 20)
        for row in rows[1:]:
            for field, value in zip(rows[0], row):
                if value is not None:
                    self.assertIn((row[0], field), self.catalog.sources)
        self.assertGreater(wb["Facts"].max_row, 400)
        wb.close()

    def test_numeric_and_modes(self):
        c = self.catalog
        self.assertEqual(c.cell("Jetson AGX Orin 64GB", "Bandwidth GB/s")[0], 204.8)
        self.assertEqual(c.cell("Jetson Orin NX 16GB", "Base max power W")[0], 25)
        self.assertEqual(c.cell("Jetson Orin NX 16GB", "Super TOPS")[0], 157)
        self.assertIsNone(c.cell("IGX T5000", "TOPS")[0])
        self.assertEqual(c.cell("IGX T5000", "FP4 TFLOPS")[0], 2070)
        self.assertEqual(c.cell("Jetson Nano", "Tensor cores")[0], 0)
        self.assertIsNone(c.cell("Jetson Nano", "TOPS")[0])
        self.assertEqual(number("2,048"), 2048)

    def test_overview_and_optional_interfaces(self):
        c = self.catalog
        self.assertEqual(c.cell("Blox - MX1010-1", "PoE")[0], "Yes")
        self.assertIsNone(c.cell("Blox - MX1010-1", "PoE ports")[0])
        result = execute(offline_plan("Find systems with PoE", c), c)
        self.assertIn("Blox - MX1010-1", result)
        self.assertEqual(c.cell("NRU-120S", "Product class")[0], "Partner system")
        self.assertEqual(c.cell("IGX T5000", "Ethernet overview")[0], "4x 25GbE")
        self.assertEqual(c.cell("Jetson AGX Thor T5000", "Ethernet max speed")[0], "25GbE")
        self.assertEqual(c.cell("IGX Thor Developer Kit Mini", "Wireless standard")[0], "Wi-Fi 6E")
        self.assertEqual(c.cell("IGX Orin 700", "Power W max")[0], 125)
        self.assertIsNone(c.cell("IGX Orin 700", "Power W min")[0])
        self.assertIsNone(c.cell("IGX Orin 700", "Lifecycle")[0])
        self.assertIn("2033", c.cell("IGX Orin 700", "Available until")[0])
        self.assertIsNone(c.cell("IGX Orin 700", "AI basis")[0])
        self.assertNotIn("External TOPS context", c.products["IGX Orin 700"])
        self.assertIsNone(c.cell("IGX Orin 700", "AI basis")[0])

    def test_catalog_normalizations(self):
        c = self.catalog
        self.assertEqual(c.cell("IGX Orin 700", "Ethernet max speed")[0], "100GbE")
        self.assertEqual(c.cell("IGX Orin 700", "Ethernet overview")[0], "2x 100GbE (ConnectX-7)")
        self.assertEqual(c.cell("Jetson AGX Thor T5000", "PCIe generation")[0], 5)
        self.assertEqual(c.cell("Blox - MX1010-1", "M.2 slot")[0], "Yes")
        self.assertEqual(c.cell("IGX Thor Developer Kit Mini", "WiFi/Bluetooth")[0], "Yes (Wi-Fi 6E)")
        self.assertEqual(c.cell("reComputer Industrial J2012", "PoE")[0], "Optional")
        self.assertIn("PoE opt", c.cell("reComputer Industrial J2012", "Overview")[0])
        self.assertIn("$249", c.cell("Jetson Orin Nano Super Developer Kit", "Overview")[0])
        self.assertIn("Vecow_EAC_2100", c.cell("EAC-2100", "Overview")[1][0])
        self.assertTrue(all(row.get("Overview") for row in c.products.values()))

    def test_range_bounds_and_basis(self):
        c = self.catalog
        self.assertEqual(bounds("7.5–15 W", "W"), (7.5, 15))
        self.assertEqual(bounds("up to 125 W without dGPU", "W"), (None, 125))
        self.assertEqual(bounds("unknown", "W"), (None, None))
        self.assertEqual(c.cell("NRU-120S", "Power input V min")[0], 8)
        self.assertEqual(c.cell("NRU-120S", "Power input V max")[0], 35)
        self.assertIn("dense", c.cell("NRU-120S", "AI basis")[0])
        self.assertNotIn("dense", c.cell("Jetson AGX Xavier 32GB", "AI basis")[0])
        self.assertFalse(matches(25, "lt", 25))
        self.assertTrue(matches(25, "lte", 25))
        plan = offline_plan("Find products with power under 25 W", c)
        self.assertEqual(plan["filters"][0]["op"], "lt")

    def test_five_queries(self):
        answers = [execute(offline_plan(q, self.catalog), self.catalog) for q in self.queries]
        self.assertIn("-25", answers[0])
        self.assertIn("Depends on power mode", answers[0])
        self.assertIn("275", answers[1])
        self.assertIn("600", answers[1])
        self.assertIn("Do not compare these figures directly", answers[1])
        self.assertIn("5 documented match", answers[2])
        self.assertIn("WARNING: EOL", answers[2])
        self.assertIn("PoE: Optional", answers[2])
        self.assertIn("EAC-2100", answers[3])
        self.assertIn("p. 2", answers[3])
        self.assertIn("price, lead time not stated", answers[4])
        for a in answers:
            self.assertNotIn("source unavailable", a)

    def test_unknown_constraints_rejected(self):
        for q in ["Find modules with at least 16 GB memory and waterproof.",
                  "Recommend a fanless railway system with 4 GMSL inputs under $500."]:
            self.assertEqual(offline_plan(q, self.catalog)["action"], "unsupported")

    def test_missing_excluded_and_invalid_plan(self):
        answer = execute({"action": "filter", "filters": [condition("Memory GB", "gte", 10000)]}, self.catalog)
        self.assertIn("No products", answer)
        with self.assertRaises(ValueError):
            execute({"action": "lookup", "products": ["invented"], "fields": ["Memory GB"]}, self.catalog)
        with self.assertRaises(ValueError):
            execute({"action": "filter", "filters": [condition("unknown", "gte", 1)]}, self.catalog)

    @unittest.skipUnless(os.environ.get("DATASHEETS"), "Set DATASHEETS to verify source PDFs")
    def test_rebuild_and_page_references(self):
        from pypdf import PdfReader
        source = Path(os.environ["DATASHEETS"])
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "rebuilt.xlsx"
            build(source, out)
            a = load_workbook(self.path, read_only=True, data_only=True)
            b = load_workbook(out, read_only=True, data_only=True)
            for sheet in a.sheetnames:
                self.assertEqual(list(a[sheet].values), list(b[sheet].values))
            pages = {p.name: len(PdfReader(str(p)).pages) for p in source.glob("*.pdf")}
            for product, field, value, pdf, page, attr, transform in list(b["Provenance"].values)[1:]:
                self.assertIn(pdf, pages)
                self.assertTrue(1 <= page <= pages[pdf], (product, field, pdf, page))
            a.close()
            b.close()

if __name__ == "__main__":
    unittest.main()
