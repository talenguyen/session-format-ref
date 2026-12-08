# sfref: Claude Code session format reference

The Claude Code session log (`~/.claude/projects/**/*.jsonl`) has no public spec, and it keeps changing. Every tool that reads it (viewers, cost trackers, handoff tools) keeps a private, partly stale schema.

`sfref` is one tested, versioned place for it:

- [CATALOGUE.md](CATALOGUE.md): 38 record, subtype, attachment and content-block types, each with a link to the public parser code that confirms it
- [schema/](schema/): JSON Schema (draft 2020-12), permissive on unknown fields
- `sfref`: a validator/census that prints **counts only**, never session content
- [CHANGELOG.md](CHANGELOG.md): format drift, one entry per observed change

## Try it (under a minute, stdlib only)

```
git clone https://github.com/talenguyen/session-format-ref && cd session-format-ref
python3 -m sfref fixtures/synthetic.jsonl
python3 -m sfref ~/.claude/projects/<project>/<session>.jsonl --strict
```

Output is a count per record type, the share of unknown records, and field problems by field name. Unknown type labels are sanitised (identifier-like, 40 characters or fewer, else `?`), so the output is safe to paste into an issue. `--json` for machines; `--strict` exits 1 on unknown types or field problems.

## Provenance and limits

- Built from public parser source only (parse-cc, claude-code-log, agentsview) plus invented fixtures. No real session content is in this repo.
- Record types seen in a user census but in no public parser are listed as unconfirmed and are deliberately not in the schema. Send a public source to promote one.
- Field lists are the intersection that cited parsers agree on. "Required" is conservative; real sessions may differ by Claude Code version. That is what the drift changelog is for.
- Claude Code only. Codex rollouts are not covered yet.
- Not affiliated with Anthropic.

## Develop

```
python3 tools/gen.py          # regenerate CATALOGUE.md and schema/ from sfref/catalogue.py
python3 tools/make_fixtures.py
python3 -m unittest discover -s tests
```

`sfref/catalogue.py` is the single source of truth; a test fails if the generated files are stale.

MIT license.
