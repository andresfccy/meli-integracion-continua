import importlib.util
import sys
import types
import unittest
from pathlib import Path
from unittest.mock import MagicMock

fake = types.ModuleType('boto3')
fake.client = MagicMock()
sys.modules['boto3'] = fake
path = Path(__file__).resolve().parents[1] / 'infra/aws/admission.py'
spec = importlib.util.spec_from_file_location('admission', path)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

class AdmissionTests(unittest.TestCase):
    def setUp(self):
        module.counter = MagicMock()
        module.builds = MagicMock()
        module.builds.start_build.return_value = {'build': {'id': 'poli-final-ci:123'}}
        self.event = {'commit': 'a' * 40, 'run': '123-1'}

    def test_valid_request_reserves_before_start(self):
        calls = []
        module.counter.update_item.side_effect = lambda **kw: calls.append('reserve')
        module.builds.start_build.side_effect = lambda **kw: (calls.append('start') or {'build': {'id': 'poli-final-ci:123'}})
        self.assertEqual(module.handler(self.event, None), {'id': 'poli-final-ci:123'})
        self.assertEqual(calls, ['reserve', 'start'])
        args = module.counter.update_item.call_args.kwargs
        self.assertEqual(args['ConditionExpression'], 'attribute_not_exists(used) OR used < :limit')
        self.assertEqual(args['ExpressionAttributeValues'][':limit'], {'N': '20'})
        self.assertEqual(module.builds.start_build.call_args.kwargs['projectName'], 'poli-final-ci')

    def test_exhaustion_never_starts(self):
        module.counter.update_item.side_effect = RuntimeError('quota exhausted')
        with self.assertRaises(RuntimeError): module.handler(self.event, None)
        module.builds.start_build.assert_not_called()

    def test_start_failure_does_not_refund(self):
        module.builds.start_build.side_effect = RuntimeError('start failed')
        with self.assertRaises(RuntimeError): module.handler(self.event, None)
        self.assertEqual(module.counter.update_item.call_count, 1)

    def test_rejects_untrusted_overrides(self):
        for event in [{}, dict(self.event, project='other'), dict(self.event, commit=';echo unsafe'), dict(self.event, run='bad')]:
            with self.subTest(event=event), self.assertRaises(ValueError): module.handler(event, None)
        module.counter.update_item.assert_not_called()
        module.builds.start_build.assert_not_called()

unittest.main()
