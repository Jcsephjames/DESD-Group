"""Regression checks for the single-instance F1 hand-offs."""
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from unittest.mock import patch, MagicMock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src/workers'))
from f1.submit_listing import submit_listing
from f1.request_corrections import request_corrections
from f1.publish_product import publish_listing
from f1.verification import notify_verification_unavailable, verify_certificate
from f1.validate_product import validate_product


class SinglePoolTests(unittest.TestCase):
    def job(self, **variables):
        return {'jobKey': 123, 'customHeaders': {'singlePool': 'true', 'correctionLoop': 'enabled'},
                'variables': {'submissionKey': 'test-1', **variables}}

    def test_submission_and_resubmission_do_not_start_another_process(self):
        for extra in ({}, {'isCorrection': True, 'originalSubmissionKey': 'test-1', 'submissionKey': 'changed'}):
            calls = []
            submit_listing(self.job(**extra), 'camunda', send=lambda *args: calls.append(args))
            self.assertEqual(len(calls), 1)
            self.assertEqual(calls[0][1], 'jobs/123/completion')
            self.assertEqual(calls[0][2]['variables']['submissionKey'], 'test-1')

    def test_correction_variables_reach_the_form(self):
        calls = []
        request_corrections(self.job(validationErrors={'name': 'Required'}), 'camunda', send=lambda *args: calls.append(args))
        self.assertEqual(len(calls), 1)
        values = calls[0][2]['variables']
        self.assertTrue(values['isCorrection'])
        self.assertIn('Required', values['validationErrorSummary'])
        self.assertEqual(values['originalSubmissionKey'], 'test-1')

    def test_older_submission_still_publishes_message(self):
        job = self.job(); job['customHeaders'] = {}
        calls = []
        submit_listing(job, 'camunda', send=lambda *args: calls.append(args))
        self.assertEqual(calls[0][1], 'messages/publication')
        self.assertEqual(calls[0][2]['name'], 'product-submitted')
        self.assertEqual(len(calls), 2)

    def test_publish_saves_and_completes_without_internal_message(self):
        connection = MagicMock()
        cursor = connection.__enter__.return_value.cursor.return_value.__enter__.return_value
        cursor.fetchone.return_value = (42,)
        with patch('f1.publish_product.psycopg.connect', return_value=connection), patch('f1.publish_product.post') as post:
            publish_listing(self.job(detailsValid=True, producerId=1, standardisedProduct={'organic': False}), 'camunda')
        self.assertTrue(cursor.execute.called)
        post.assert_called_once_with('camunda', 'jobs/123/completion', {'variables': {
            'productId': 42, 'publicationStatus': 'published', 'verificationPending': False}})

    def test_outage_notification_keeps_variables_in_same_instance(self):
        with patch('f1.verification.post') as post:
            notify_verification_unavailable(self.job(), 'camunda')
        self.assertEqual(post.call_count, 1)
        self.assertTrue(post.call_args.args[2]['variables']['verificationPending'])

    def test_certificate_outcomes_and_outage(self):
        for valid in (True, False):
            with patch('f1.verification.verification', return_value={'valid': valid, 'reason': 'Rejected'}), patch('f1.verification.post') as post:
                verify_certificate(self.job(standardisedProduct={'certificate_id': 'CERT'}), 'camunda')
            self.assertEqual(post.call_args.args[2]['variables']['certificateValid'], valid)
        with patch('f1.verification.verification', side_effect=OSError), patch('f1.verification.post') as post:
            verify_certificate(self.job(standardisedProduct={'certificate_id': 'CERT'}), 'camunda')
        self.assertEqual(post.call_args.args[2]['errorCode'], 'VERIFICATION_UNAVAILABLE')

    def test_bpmn_structure_and_worker_contracts(self):
        ns = {'b': 'http://www.omg.org/spec/BPMN/20100524/MODEL', 'z': 'http://camunda.org/schema/zeebe/1.0', 'd': 'http://www.omg.org/spec/BPMN/20100524/DI'}
        root = ET.parse(next((ROOT / 'src/camunda/bpmn_files').glob('*f1*.bpmn'))).getroot()
        processes = root.findall('b:process', ns)
        self.assertEqual(len(processes), 1)
        self.assertEqual(len(root.findall('.//b:participant', ns)), 1)
        self.assertFalse(root.findall('.//b:messageFlow', ns))
        process = processes[0]
        nodes = {x.get('id') for x in process if x.tag.rsplit('}', 1)[-1] in ('startEvent', 'endEvent', 'userTask', 'serviceTask', 'exclusiveGateway', 'boundaryEvent', 'intermediateCatchEvent')}
        refs = [r.text for r in process.findall('.//b:flowNodeRef', ns)]
        self.assertCountEqual(refs, nodes)
        self.assertEqual([x.get('name') for x in process.findall('.//b:lane', ns)], ['Producer', 'Marketplace'])
        for f in process.findall('b:sequenceFlow', ns):
            self.assertIn(f.get('sourceRef'), nodes)
            self.assertIn(f.get('targetRef'), nodes)
        ids = {x.get('id') for x in root.iter() if x.get('id')}
        for x in root.findall('.//d:BPMNShape', ns) + root.findall('.//d:BPMNEdge', ns):
            self.assertIn(x.get('bpmnElement'), ids)
        for task in process.findall('b:serviceTask', ns):
            self.assertIsNotNone(task.find(".//z:header[@key='singlePool'][@value='true']", ns))
        self.assertEqual(len(process.findall('b:startEvent', ns)), 1)
        self.assertEqual(len(process.findall('b:endEvent', ns)), 1)


if __name__ == '__main__':
    unittest.main()
