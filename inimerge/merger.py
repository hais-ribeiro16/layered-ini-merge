'''Merge layered INI files with later-file overrides.'''
from __future__ import annotations

import configparser
from pathlib import Path
from typing import Iterable


class MergeError(ValueError):
    '''Raised when a layer cannot be read or parsed.'''


def make_parser() -> configparser.ConfigParser:
    '''Build a parser that preserves key case and accepts duplicate keys.'''
    parser = configparser.ConfigParser(
        interpolation=configparser.BasicInterpolation(),
        strict=False,
        empty_lines_in_values=False,
    )
    parser.optionxform = str
    return parser


def read_layers(paths: Iterable[str | Path]) -> configparser.ConfigParser:
    '''Read every layer in order and return the merged parser.'''
    ordered = [Path(path) for path in paths]
    if not ordered:
        raise MergeError('at least one input layer is required')

    parser = make_parser()
    for path in ordered:
        if not path.exists():
            raise MergeError(f'missing input layer: {path}')
        if not path.is_file():
            raise MergeError(f'input layer is not a file: {path}')
        try:
            with path.open('r', encoding='utf-8') as handle:
                parser.read_file(handle, source=str(path))
        except configparser.Error as exc:
            raise MergeError(f'{path}: {exc}') from exc
        except OSError as exc:
            raise MergeError(f'{path}: {exc}') from exc
    return parser


def merge_files(
    paths: Iterable[str | Path],
    out_path: str | Path,
    *,
    header: str = 'merged by inimerge',
) -> configparser.ConfigParser:
    '''Merge input layers and write the result to out_path.'''
    parser = read_layers(paths)
    target = Path(out_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    try:
        with target.open('w', encoding='utf-8', newline='') as handle:
            if header:
                print(f'# {header}', file=handle)
            parser.write(handle, space_around_delimiters=True)
    except OSError as exc:
        raise MergeError(f'cannot write {target}: {exc}') from exc
    return parser
