'''Tests for the layered INI merge engine.'''
from __future__ import annotations

import configparser
import tempfile
import unittest
from pathlib import Path

from inimerge.merger import MergeError, merge_files, read_layers


class MergeFilesTest(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)

    def tearDown(self) -> None:
        self.temp.cleanup()

    def write_layer(self, name: str, text: str) -> Path:
        path = self.root / name
        path.write_text(text, encoding='utf-8')
        return path

    def test_later_layer_overrides_key(self) -> None:
        base = self.write_layer('base.ini', '[rpc]\ntimeout = 5\n')
        local = self.write_layer('local.ini', '[rpc]\ntimeout = 15\n')
        out = self.root / 'merged.ini'

        merge_files([base, local], out)

        parser = configparser.ConfigParser()
        parser.read(out, encoding='utf-8')
        self.assertEqual(parser['rpc']['timeout'], '15')

    def test_sections_are_unioned(self) -> None:
        base = self.write_layer('base.ini', '[rpc]\nurl = http://127.0.0.1:8545\n')
        local = self.write_layer('local.ini', '[auth]\ntoken_file = ./token.txt\n')
        out = self.root / 'merged.ini'

        merge_files([base, local], out)

        parser = configparser.ConfigParser()
        parser.read(out, encoding='utf-8')
        self.assertIn('rpc', parser)
        self.assertIn('auth', parser)
        self.assertEqual(parser['auth']['token_file'], './token.txt')

    def test_key_case_is_preserved(self) -> None:
        base = self.write_layer('base.ini', '[RPC]\nTimeout = 5\n')
        local = self.write_layer('local.ini', '[RPC]\nTimeout = 9\n')
        out = self.root / 'merged.ini'

        merge_files([base, local], out)

        parser = configparser.ConfigParser()
        parser.optionxform = str
        parser.read(out, encoding='utf-8')
        self.assertEqual(parser['RPC']['Timeout'], '9')
        self.assertNotIn('timeout', parser['RPC'])

    def test_missing_layer_raises_merge_error(self) -> None:
        missing = self.root / 'missing.ini'
        with self.assertRaises(MergeError):
            read_layers([missing])

    def test_empty_layer_list_raises_merge_error(self) -> None:
        with self.assertRaises(MergeError):
            read_layers([])


if __name__ == '__main__':
    unittest.main()
