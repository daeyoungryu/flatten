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
- `rewrite path (--observations obs.json | --plan plan.json) --out output.py [--dry-run | --apply] [--entry module:function] [--cases cases.json] [--skip-verify] [--json] [--strict]`
- `verify original.py rewritten.py --entry module:function [--cases cases.json] [--json] [--strict]`
- `report plan.json [--json] [--strict]`

`rewrite` defaults to dry-run unless `--apply` is supplied. Applied rewrites
require both `--entry` and `--cases` for verification unless `--skip-verify` is explicit.

`--strict` turns unsafe or unbound evidence into a non-zero exit where the
command can detect it. JSON output is intended for automation; text output is
for review.

For verification, the cases file is a JSON list of objects, each with an
`args` array and a `kwargs` object, for example `[{"args": [1], "kwargs": {}}]`.
Python source files can be UTF-8 with or without a byte-order mark (BOM).
