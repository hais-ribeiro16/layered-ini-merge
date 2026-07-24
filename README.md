# layered-ini-merge

layered-ini-merge merges layered INI files for RPC endpoint settings. Files are read left to right, so later files override earlier keys while sections are combined.

## Quick start

```sh
python -m inimerge.cli base.ini local.ini --out merged.ini
```

After installation, the `inimerge` console script is equivalent.

Example `base.ini`:

```ini
[rpc]
url = http://127.0.0.1:8545
timeout = 5
```

Example `local.ini`:

```ini
[rpc]
timeout = 15
[auth]
token_file = ./token.txt
```

The merged file keeps the `rpc` URL, takes the local timeout, and adds the `auth` section.

## Options

| Flag | Required | Default | Purpose |
| --- | --- | --- | --- |
| `layers` | yes | none | INI files in increasing priority order |
| `--out` | yes | none | destination for the merged INI |
| `--header` | no | `merged by inimerge` | comment line above the output |
| `--quiet` | no | off | hide the summary printed to stderr |

Exit codes:

- `0`: merge completed
- `2`: invalid arguments, missing input, or parse error

## Output rules

- Sections are unioned across every input file.
- Repeated keys use the value from the rightmost file.
- Key names keep their original case.
- Output is written as UTF-8 with `=` delimiters.

## Tests

```sh
python -m unittest discover -s tests -v
```

The test suite uses temporary directories, so it does not touch your real configs.
