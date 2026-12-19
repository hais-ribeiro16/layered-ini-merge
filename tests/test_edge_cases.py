'''Edge case tests for layered INI merging.'''
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from inimerge.merger import MergeError, merge_files


class DuplicateKeyTest(unittest.TestCase):
    def test_last_duplicate_in_layer_wins(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            base = root / 'base.ini'
            base.write_text('[rpc]\ntimeout = 5\ntimeout = 8\n', encoding='utf-8')
            out = root / 'merged.ini'

            merge_files([base], out)

            text = out.read_text(encoding='utf-8')
            self.assertIn('timeout = 8', text)
            self.assertNotIn('timeout = 5', text)

    def test_empty_layer_list_raises(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / 'merged.ini'
            with self.assertRaises(MergeError):
                merge_files([], out)


if __name__ == '__main__':
    unittest.main()
