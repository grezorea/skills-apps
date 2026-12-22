import csv, io, subprocess, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import audit_store

GOOD = {"Handle": "widget", "Title": "Widget",
        "Body (HTML)": "<p>" + "A genuinely useful widget described in enough detail for a buyer to decide with confidence today. " * 2 + "</p>",
        "Vendor": "Acme", "Tags": "widget", "Status": "active",
        "Variant SKU": "W-1", "Variant Price": "19.99",
        "Variant Inventory Qty": "10", "Image Src": "https://example.com/w.jpg",
        "SEO Title": "Widget - Acme", "SEO Description": "Buy the widget."}

class AuditTests(unittest.TestCase):
    def test_good_product_scores_100(self):
        report = audit_store.audit_rows([dict(GOOD)])
        self.assertEqual(report["results"][0]["score"], 100)
        self.assertEqual(report["results"][0]["issues"], [])

    def test_bad_product_flags_core_issues(self):
        bad = dict(GOOD, Handle="bad", Title="Bad", **{
            "Body (HTML)": "", "Image Src": "", "Variant Price": "0",
            "Status": "draft", "SEO Title": "", "SEO Description": "",
            "Variant Inventory Qty": "-3", "Vendor": "", "Tags": ""})
        rules = {i["rule"] for i in audit_store.audit_rows([bad])["results"][0]["issues"]}
        self.assertTrue({"no-description", "no-image", "bad-price", "not-active",
                         "no-seo-title", "negative-inventory"} <= rules)

    def test_variants_grouped_by_handle(self):
        rows = [dict(GOOD), dict(GOOD, Title="", **{"Variant SKU": "W-2", "Image Src": ""})]
        report = audit_store.audit_rows(rows)
        self.assertEqual(report["products"], 1)
        self.assertEqual(report["results"][0]["variants"], 2)
        self.assertEqual(report["results"][0]["score"], 100)

    def test_duplicate_sku_across_products(self):
        rows = [dict(GOOD), dict(GOOD, Handle="other", Title="Other")]
        report = audit_store.audit_rows(rows)
        self.assertEqual(report["issue_counts"].get("duplicate-sku"), 2)

    def test_thin_description_and_long_seo_title(self):
        row = dict(GOOD, **{"Body (HTML)": "<p>Short.</p>", "SEO Title": "x" * 80})
        rules = {i["rule"] for i in audit_store.audit_rows([row])["results"][0]["issues"]}
        self.assertIn("thin-description", rules); self.assertIn("long-seo-title", rules)

    def test_cli_on_sample_and_rejects_wrong_csv(self):
        script = Path(__file__).resolve().parents[1] / "scripts" / "audit_store.py"
        sample = Path(__file__).resolve().parents[1] / "examples" / "sample-products.csv"
        proc = subprocess.run([sys.executable, str(script), str(sample)],
                              capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("Mystery Item", proc.stdout)
        with tempfile.TemporaryDirectory() as d:
            wrong = Path(d) / "orders.csv"; wrong.write_text("Order,Email\n1,a@b.c\n")
            proc = subprocess.run([sys.executable, str(script), str(wrong)],
                                  capture_output=True, text=True)
            self.assertEqual(proc.returncode, 2)

if __name__ == "__main__":
    unittest.main()
