'''Command line entry point for layered INI merging.'''
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .merger import MergeError, merge_files


def build_parser() -> argparse.ArgumentParser:
    '''Create the argument parser for the inimerge command.'''
    parser = argparse.ArgumentParser(
        prog='inimerge',
        description='Merge layered INI files; later files override earlier keys.',
    )
    parser.add_argument(
        'layers',
        nargs='+',
        metavar='FILE',
        help='INI files in increasing priority order',
    )
    parser.add_argument(
        '--out',
        required=True,
        type=Path,
        help='write the merged INI to this path',
    )
    parser.add_argument(
        '--header',
        default='merged by inimerge',
        help='comment line written above the merged output',
    )
    parser.add_argument(
        '--quiet',
        action='store_true',
        help='suppress the summary printed to stderr',
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    '''Run the merger and return a process exit code.'''
    args = build_parser().parse_args(argv)
    try:
        merged = merge_files(args.layers, args.out, header=args.header)
    except MergeError as exc:
        print(f'inimerge: {exc}', file=sys.stderr)
        return 2

    if not args.quiet:
        sections = len(merged.sections())
        print(f'inimerge: wrote {args.out} ({sections} sections)', file=sys.stderr)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
