# Agent rules for `docs/`

Rules for anyone (person or AI agent) who edits the documentation.

## Structure

| Folder | Contents |
|---|---|
| `intent-and-change/` | What the system must do: domain, rules, states, operations |
| `architecture-and-decisions/` | How the system is built and why |
| `evidence-and-evolution/` | Proof: tests, verification, assessment, risks |
| `diagrams/behaviour/` | Use case, state and activity diagrams |
| `diagrams/architecture/` | Context, static, runtime, ownership, sequence and class views |
| `diagrams/design/` | Detailed-design views |

Every diagram folder holds PlantUML sources (`.puml`) and rendered images (`.png`).

### Living and snapshot documents

- **Living:** the root [README.md](../README.md), every document in
  `architecture-and-decisions/` and every diagram in `diagrams/`. They always
  describe the current code. A code change that makes them wrong must update
  them in the same change. They carry no status stamp.
- **Snapshot:** every document in `intent-and-change/`,
  `evidence-and-evolution/` and `TRACEABILITY.md`. The navigation line ends
  with `**Status:** snapshot @ <tag> (<commit>)`, for example
  ``**Status:** snapshot @ C03 (`1799c7b`)``. The stamp is the tag or commit of
  the exercise that created the document; later edits do not change it.
- A snapshot statement that a later change made false is not rewritten. Add a
  line `→ **Superseded:** …` with a link to the document that replaces it.
- Diagrams are living. If the text of a snapshot differs from its diagram,
  the diagram describes the current code.
- `NAVIGATOR.md` and `AGENTS.md` are indexes and rules; they have no stamp.

### Naming

- Snapshot documents: one file per exercise and topic, `C0X-Short-Topic.md`,
  with the first-level heading `# C0X — Title`.
- Living documents: `Short-Topic.md` without an exercise prefix, for example
  `Detailed-Design.md`, with the heading `# Title`.
- Under the heading, each document has one navigation line: links to the
  navigator, the traceability table and the related documents.
- [NAVIGATOR.md](NAVIGATOR.md) is the index of all documents.
- [TRACEABILITY.md](TRACEABILITY.md) links each requirement and rule to code and tests.

## After every change

1. **Update the navigator.** A new, renamed, moved or deleted document or
   diagram must be reflected in [NAVIGATOR.md](NAVIGATOR.md) and in the
   navigation lines of the related documents.
2. **Update traceability.** A new or changed requirement, rule, service
   function or test must be reflected in [TRACEABILITY.md](TRACEABILITY.md).
3. **Update living documents.** If the change affects the test count, the run
   instructions or the current behaviour, update the root `README.md`, the
   affected documents in `architecture-and-decisions/` and the affected
   diagrams. Re-render every changed `.puml` to its `.png`.
4. **Keep every link working.** When a file moves or is renamed, update all
   links to it in `docs/` and in the root `README.md`.
5. **Run the link check** from the repository root. It must print `broken 0`.

```bash
python3 -c "
import os, re
bad = n = 0
for root, dirs, files in os.walk('.'):
    dirs[:] = [d for d in dirs if d not in ('.git', 'venv', '.venv', 'node_modules')]
    for f in files:
        if not f.endswith('.md'):
            continue
        p = os.path.join(root, f)
        t = open(p, encoding='utf-8').read()
        t = re.sub(r'(?s)\`\`\`.*?\`\`\`', '', t)
        refs = re.findall(r'\]\(([^)\s]+)\)', t) + re.findall(r'(?m)^\[[^\]]+\]: (\S+)', t)
        for x in refs:
            if x.startswith(('http', '#', 'mailto:')):
                continue
            n += 1
            if not os.path.exists(os.path.normpath(os.path.join(root, x.split('#')[0]))):
                print('BROKEN', p, x)
                bad += 1
print('links', n, 'broken', bad)
"
```

## Writing style

- **Short and to the point.** One idea per sentence. Cut filler.
- **Descriptive.** Say what something is or does, not only its ID.
- **No obfuscation.** Give every code its name, for example
  `BR-04 (Confirmation policy)`, `OP-03 (Confirm Reservation)` or
  `statická architektura (G2)`. Explain jargon once, or link to where it is
  explained, such as the "Glossary" section in
  [Detailed-Design.md](architecture-and-decisions/Detailed-Design.md).
- **Readable formatting.** Labels are headings or bold, never plain text that
  runs into the next line. Use lists and tables for anything list-like.
- **Language.** All headings and bold labels are in English. Body text is in
  Czech. File names, BR/OP names and code identifiers stay in English.

## Accuracy

- Do not change facts, numbers, commit hashes or test names while rewording.
- Every claim of "verified" or "PASS" needs a test, command output or file
  that exists at the stated commit.
- Mark anything without evidence as `NOT VERIFIED`.
