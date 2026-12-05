# CLI

`python -m flatten` and the `flatten` console script expose the same commands.

Start with `analyze`: it parses source without running the input module.
The report describes candidate call sites, not permission to transform them.
Machine-readable reports may contain local paths. Do not share raw reports
from private projects. For a source syntax error, `analyze --json` exits with
status 1 and writes a diagnostic to stderr, with no JSON on stdout.

Use the other commands only on trusted code and artifacts. Runtime checks
are not a sandbox. The generated output must still pass the owning project's
tests.

Commands:

- `analyze [path] [--format json|html] [--json] [--strict]`
- `trace path --entry module:function [--out obs.json] [--json] [--strict]`
- `plan path --observations obs.json [--out plan.json] [--closed-world] [--json] [--strict]`
- `rewrite path (--observations obs.json | --plan plan.json) --out output.py [--dry-run] [--apply] [--entry module:function] [--cases cases.json] [--skip-verify] [--json] [--strict]`
- `verify original.py rewritten.py --entry module:function [--cases cases.json] [--json] [--strict]`
- `report plan.json [--json] [--strict]`

Use JSON to inspect `analyze` call sites. `--format html` is accepted, but
its report does not list the discovered candidates.

`rewrite` defaults to dry-run unless `--apply` is supplied; explicit
`--dry-run` wins if both flags are present. Verified application requires
both `--entry` and `--cases`; `--skip-verify` writes without checking behavior.

`--strict` is command-specific:

| Command | Effect |
| --- | --- |
| `analyze`, `verify`, `report` | Accepted for compatibility; currently has no effect. |
| `trace` | Exit 2 if any observations are unbound. A requested output file can be written before status 2. |
| `plan` | Exit 2 if any observations are unbound, even if plans exist for the bound subset. A requested plan file can be written before status 2. |
| `rewrite` | A completed dry run exits 0 even with no plans. On the apply path, exit 2 when there are zero rewrite plans; the output can already have been written. |

Check the exit status before consuming an artifact. File creation alone
does not mean a command succeeded or that all observations were bound.

For verification, the cases file is a JSON list of objects, each with an
`args` array and a `kwargs` object, for example `[{"args": [1], "kwargs": {}}]`.
Python source files can be UTF-8 with or without a byte-order mark (BOM).
