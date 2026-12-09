"""Check the F2 form and workers agree on the editable listing fields."""

from datetime import date
from decimal import Decimal
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src/workers"))

from f2.fetch_requested_details import FIELDS, fetch_product_details
from f2.submit_stock_updates import PASSTHROUGH_KEYS
from f2.update_product_stock import update_product_stock
from f2.validate_stock_update import validate_stock_update


class ListingUpdateTests(unittest.TestCase):
    def setUp(self):
        self.job = {"jobKey": "123", "variables": {"producerId": 1, "productId": "7"}}
        self.send = Mock()

    def test_form_fields_are_prefilled_from_the_published_product(self):
        form_path = ROOT / "src/camunda/form_files/Update Stock and Seasonal Availability.form"
        form = json.loads(form_path.read_text())
        fields = {field["key"]: field for field in form["components"] if "key" in field}
        self.assertEqual(form["id"], "f2-stock-and-season")
        self.assertEqual(set(fields), set(PASSTHROUGH_KEYS) - {"productId", "isCorrection"})
        self.assertEqual(fields["organic"]["type"], "checkbox")
        self.assertEqual(fields["certificateId"]["conditional"]["hide"], "=organic != true")

        row = {
            "name": "Apples", "description": "Eating apples", "category": "fruit",
            "farm_origin": "Home farm", "price": Decimal("2.50"), "quantity": 12,
            "availability_start": date(2026, 12, 1), "availability_end": date(2026, 12, 31),
            "organic": False,
        }
        with patch("f2.fetch_requested_details.psycopg.connect") as connect:
            cursor = connect.return_value.__enter__.return_value.cursor.return_value.__enter__.return_value
            cursor.fetchone.return_value = tuple(row.get(field) for field in FIELDS)
            fetch_product_details(self.job, "camunda", send=self.send)
        variables = self.send.call_args.args[2]["variables"]
        self.assertEqual(variables["price"], 2.5)
        self.assertEqual(variables["availabilityStartDate"], "2026-12-01")
        self.assertEqual(variables["category"], "fruit")
        self.assertIsNone(variables["harvestDate"])

    def test_valid_edits_are_saved_together_and_optional_fields_can_be_cleared(self):
        self.job["variables"].update(
            productName=" Pears ", description="Freshly picked", category="fruit",
            farmOrigin="New farm", price=3.25, quantity=0,
            availabilityStartDate="2026-12-01", availabilityEndDate="2026-12-31",
            harvestDate=None, bestBeforeDate=None, allergens="", organic=False,
            certificateId="BIO-123",
        )
        validate_stock_update(self.job, "camunda", send=self.send)
        self.job["variables"].update(self.send.call_args.args[2]["variables"])
        with patch("f2.update_product_stock.psycopg.connect") as connect, \
                patch("f2.update_product_stock.post") as complete:
            cursor = connect.return_value.__enter__.return_value.cursor.return_value.__enter__.return_value
            cursor.fetchone.side_effect = [
                ("BIO-123", True), (0, date(2026, 12, 1), date(2026, 12, 31)),
            ]
            update_product_stock(self.job, "camunda")
        self.assertEqual(cursor.execute.call_count, 2)
        self.assertEqual(cursor.execute.call_args_list[0].args[1], (7, 1))
        expected = {
            "name": "Pears", "description": "Freshly picked", "category": "fruit",
            "farm_origin": "New farm", "price": "3.25", "quantity": 0,
            "availability_start": "2026-12-01", "availability_end": "2026-12-31",
            "organic": False,
        }
        self.assertEqual(cursor.execute.call_args.args[1],
                         (*[expected.get(field) for field in FIELDS], "not_required", 7, 1))
        self.assertTrue(complete.call_args.args[2]["variables"]["stockUpdated"])

    def test_rejected_certificate_goes_to_the_correction_loop(self):
        self.job["variables"].update(
            productName="Apples", description="Eating apples", category="fruit",
            farmOrigin="Home farm", price=2.50, quantity=12,
            availabilityStartDate="2026-12-01", availabilityEndDate="2026-12-31",
            organic=True, certificateId="INVALID",
        )
        with patch("f2.validate_stock_update.verification",
                   return_value={"valid": False, "reason": "Enter a valid certificate."}) as verify:
            validate_stock_update(self.job, "camunda", send=self.send)
        verify.assert_called_once()
        result = self.send.call_args.args[2]["variables"]
        self.assertFalse(result["detailsValid"])
        self.assertEqual(result["validationErrors"], {"certificate_id": "Enter a valid certificate."})
        self.assertNotIn("description", result)
        self.assertNotIn("organic", result)
