# Drift changelog

One entry per observed change in the Claude Code session format. Each entry says how it was detected and which public source confirms it. Unconfirmed observations live under "Unconfirmed" in CATALOGUE.md until a public source appears.

## 2026-12-05 (0.1.0)
- Initial catalogue: 17 record types, 5 system subtypes, 11 attachment types, 5 content blocks, built from the public parsers cited per row.
- Four record types reported by a user census (`api-request`, `api-request-blob`, `atis-latch`, `session-owner`) appear in none of parse-cc, claude-code-log or agentsview. Listed as unconfirmed, not in the schema.
- `version` is optional on `user` entries (Remote Control entries omit it; see claude-code-log #431).

## How to add an entry
Run `python -m sfref --json your-session.jsonl` on your own session, share only the counts and the unknown labels, and open an issue. Never paste session content.
