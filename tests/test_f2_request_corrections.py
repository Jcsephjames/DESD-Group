"""Checks for Request Corrections in the uploaded single-pool F2 model."""

import json
import sys
import unittest
import xml.etree.ElementTree as ET
from copy import deepcopy
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src/workers"))

import runner
from f2.request_corrections import request_corrections

MODEL = ROOT / "src/camunda/bpmn_files/Product and Seasonal Availability Management (f2) single pool.bpmn"
NS = {"b": "http://www.omg.org/spec/BPMN/20100524/MODEL", "z": "http://camunda.org/schema/zeebe/1.0"}


def stock_job(**variables):
    return {"jobKey": "123", "type": "request-stock-corrections", "retries": 3,
            "processDefinitionId": "Process_F2SinglePool", "elementId": "Task_RequestCorrections",
            "variables": variables}


class RequestCorrectionsTests(unittest.TestCase):
    def test_registration_matches_the_uploaded_model_and_correction_form(self):
        process = ET.parse(MODEL).find("b:process[@id='Process_F2SinglePool']", NS)
        task = process.find("b:serviceTask[@id='Task_RequestCorrections']", NS)
        self.assertEqual(task.get("name"), "Request Corrections")
        job_type = task.find(".//z:taskDefinition", NS).get("type")
        self.assertIs(runner.HANDLERS[job_type], request_corrections)
        self.assertIsNot(runner.HANDLERS["request-corrections"], request_corrections)

        flow = process.find("b:sequenceFlow[@id='Flow_Invalid']", NS)
        self.assertEqual(flow.get("targetRef"), task.get("id"))
        flow = process.find("b:sequenceFlow[@sourceRef='Task_RequestCorrections']", NS)
        correct = process.find(f"b:userTask[@id='{flow.get('targetRef')}']", NS)
        form_id = correct.find(".//z:formDefinition", NS).get("formId")
        form = json.loads((ROOT / "src/camunda/form_files/Update Stock and Seasonal Availability.form").read_text())
        self.assertEqual(form_id, form["id"])
        self.assertIn("{{stockUpdateError}}", [c.get("text") for c in form["components"]])
        resubmit = process.find("b:sequenceFlow[@sourceRef='Task_Correct']", NS)
        self.assertEqual(resubmit.get("targetRef"), "Task_Submit")

    def test_runner_polls_for_only_the_two_feedback_variables_and_dispatches(self):
        job = stock_job(stockUpdateError="Choose a published product.")
        with patch.object(runner, "HANDLERS", {job["type"]: runner.HANDLERS[job["type"]]}), \
             patch.object(runner, "post", side_effect=[{"jobs": [job]}, KeyboardInterrupt]) as activate, \
             patch("f2.request_corrections.post") as complete:
            with self.assertRaises(KeyboardInterrupt):
                runner.run("camunda")
        url, path, payload = activate.call_args_list[0].args
        self.assertEqual((url, path), ("camunda", "jobs/activation"))
        self.assertEqual(payload["type"], "request-stock-corrections")
        self.assertEqual(payload["worker"], "request corrections")
        self.assertCountEqual(payload["fetchVariable"], ["validationErrors", "stockUpdateError"])
        complete.assert_called_once_with("camunda", "jobs/123/completion", {
            "variables": {"stockUpdateError": "Choose a published product."}})

    def test_current_errors_replace_old_feedback_without_changing_stock(self):
        reasons = ["Quantity cannot be negative.", "End date must be on or after start date."]
        job = stock_job(validationErrors=dict(zip(["quantity", "availability_end"], reasons)),
                        stockUpdateError="Earlier error", quantity=0, productId="7")
        original = deepcopy(job)
        with patch("f2.request_corrections.post") as complete:
            request_corrections(job, "camunda")
        complete.assert_called_once_with("camunda", "jobs/123/completion", {
            "variables": {"stockUpdateError": "\n".join(reasons)}})
        self.assertEqual(job, original)

    def test_missing_feedback_still_gives_the_producer_an_instruction(self):
        with patch("f2.request_corrections.post") as complete:
            request_corrections(stock_job(stockUpdateError=" "), "camunda")
        message = complete.call_args.args[2]["variables"]["stockUpdateError"]
        self.assertIn("stock quantity", message)
        self.assertIn("availability dates", message)

    def test_jobs_for_other_models_tasks_or_types_are_not_completed(self):
        for key, value in [("processDefinitionId", "F2_UpdateProductStock"),
                           ("elementId", "Task_Validate"), ("type", "request-corrections")]:
            with self.subTest(key=key), patch("f2.request_corrections.post") as complete:
                with self.assertRaises(ValueError):
                    request_corrections({**stock_job(), key: value}, "camunda")
                complete.assert_not_called()


if __name__ == "__main__":
    unittest.main()
