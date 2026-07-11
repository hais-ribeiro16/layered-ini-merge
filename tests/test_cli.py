'''Tests for the inimerge command line wrapper.'''
from __future__ import annotations

import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from inimerge.cli import main


class CliTest(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)

    def tearDown(self) -> None:
        self.temp.cleanup()

    def write(self, name: str, text: str) -> Path:
        path = self.root / name
        path.write_text(text, encoding='utf-8')
        return path

    def test_main_writes_merged_file(self) -> None:
        base = self.write('base.ini', '[rpc]\ntimeout = 5\n')
        local = self.write('local.ini', '[rpc]\ntimeout = 15\n')
        out = self.root / 'merged.ini'

        code = main([str(base), str(local), '--out', str(out), '--quiet'])

        self.assertEqual(code, 0)
        text = out.read_text(encoding='utf-8')
        self.assertIn('# merged by inimerge', text)
        self.assertIn('timeout = 15', text)

    def test_custom_header_is_written(self) -> None:
        base = self.write('base.ini', '[rpc]\nurl = http://127.0.0.1:8545\n')
        out = self.root / 'merged.ini'

        code = main([str(base), '--out', str(out), '--header', 'rpc merge'])

        self.assertEqual(code, 0)
        self.assertTrue(out.read_text(encoding='utf-8').startswith('# rpc merge\n'))

    def test_missing_layer_returns_two(self) -> None:
        missing = self.root / 'missing.ini'
        out = self.root / 'merged.ini'
        stderr = io.StringIO()

        with contextlib.redirect_stderr(stderr):
            code = main([str(missing), '--out', str(out), '--quiet'])

        self.assertEqual(code, 2)
        self.assertIn('inimerge: missing input layer', stderr.getvalue())
        self.assertFalse(out.exists())


if __name__ == '__main__':
    unittest.main()
