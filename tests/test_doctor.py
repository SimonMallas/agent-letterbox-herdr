import importlib.util
import json
import os
import sys
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

base = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('doctor', base / 'lib/doctor/doctor.py')
d = importlib.util.module_from_spec(spec)
spec.loader.exec_module(d)
EDITION = 'herdr'

class Registration(unittest.TestCase):
    def test_live_stale_unavailable(self):
        with tempfile.TemporaryDirectory() as box:
            os.environ.pop('LETTERBOX_' + EDITION.upper() + '_REGISTRY', None)
            if EDITION == 'tmux':
                row, env = 'a\t%1\ts\tdate\n', {'TMUX': 'yes', 'TMUX_PANE': '%1'}
                good, missing = '%1\n%2\n', '%2\n'
            elif EDITION == 'zellij':
                row, env = 'a\t1\ts\tdate\n', {'ZELLIJ_PANE_ID': '1', 'ZELLIJ_SESSION_NAME': 's'}
                good, missing = 'terminal_1 terminal title\n', 'terminal_2 terminal title\n'
            elif EDITION == 'herdr':
                row, env = 'a\tp1\t/socket\tdate\n', {'HERDR_ENV': '1', 'HERDR_PANE_ID': 'p1', 'HERDR_SOCKET_PATH': '/socket'}
                good, missing = json.dumps({'result': {'panes': [{'pane_id': 'p1'}]}}), json.dumps({'result': {'panes': [{'pane_id': 'p2'}]}})
            else:
                block = 'block:11111111-1111-1111-1111-111111111111'
                row, env = 'a\t' + block + '\ts\tdate\n', {'REX_BLOCK': block, 'REX_BIN_PATH': '/fake/rex'}
                good = missing = None
            Path(box, EDITION + '-agents.tsv').write_text(row)
            with patch.dict(os.environ, env, clear=True):
                if EDITION == 'rex':
                    for code, want in [(0, 'ok'), (3, 'stale'), (4, 'unknown')]:
                        with patch.object(d.subprocess, 'run', return_value=type('Result', (), {'returncode': code})()):
                            self.assertIn(want, d.registration(box, 'a'))
                else:
                    for output, want in [(good, 'ok'), (missing, 'stale'), (None, 'unknown')]:
                        with patch.object(d, 'run', return_value=output):
                            self.assertIn(want, d.registration(box, 'a'))
                with patch.dict(os.environ, {}, clear=True):
                    self.assertIn('unknown', d.registration(box, 'a'))

class CheckRegistrationOutputTests(unittest.TestCase):
    def output(self, mode, result):
        from contextlib import redirect_stdout
        from io import StringIO
        out = StringIO()
        with patch.object(sys, 'argv', ['doctor.py', mode, '/scratch/box', 'agent']), \
                patch.object(d, 'registration', return_value=result), \
                patch.object(d, 'bridge', return_value='unknown'), \
                patch.object(d, 'desk', return_value='unknown'), redirect_stdout(out):
            d.main()
        return out.getvalue()

    def test_check_quiet_for_unknown_but_keeps_actionable_and_doctor_output(self):
        for reason in ('caller unavailable', 'registration unreadable', 'diagnostic unavailable'):
            result = 'unknown (' + reason + ')'
            self.assertEqual(self.output('check', result), '')
            self.assertIn('registration: ' + result, self.output('doctor', result))
        self.assertEqual(self.output('check', 'ok'), '')
        for state in ('not registered', 'stale', 'mismatch'):
            self.assertIn('registration: ' + state, self.output('check', state))


if __name__ == '__main__':
    unittest.main()
