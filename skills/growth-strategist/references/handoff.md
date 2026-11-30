# Handoff packet

Each step in a chain ends with one packet. The next step reads the packet instead of the whole conversation, so nothing is re-asked and nothing is re-derived. The final answer is built only from the packets.

## Format

Plain Markdown, so it works in every host and can be pasted between chats.

```text
### HANDOFF · step <n>/<total> · <from-skill> → <to-skill>
- request: <the user's question, in their words>
- route: <R-number and name from routing.md>
- context: <file path> · checked for <task> · <blocking count> blocking, <warning count> warnings
- definitions_used: conversion = <…> · revenue = <stage>, <gross/net>, <before/after returns> · <currency> · <timezone>
- data_seen: <file or export name> (<rows / period>) · <next file> …
- findings:
  - F<n> [confirmed by data | supported (partial data) | hypothesis — verify with X] <one sentence> — evidence: <number with formula, or source ID such as R-014>
- numbers: <name> = <value> (<formula>) · …
- open_gaps:
  - <what is missing> · blocks <what> · cheapest fix: <how>
- conflicts: <definition A vs definition B → which one was used and why> | none
- ask_next: <the one question the next skill must answer>
- do_not_redo: <work already done that the next step must reuse, not repeat>
- confidence: <high | medium | low> because <one reason>
```

## Rules

1. **One packet per step**, written at the end of the step, ≤ 25 lines. Longer detail stays in the step's own output.
2. **Numbers carry their formula** or their source row. No number appears in a packet that isn't in the data, the context file, or computed from them.
3. **Labels travel.** A finding keeps its label (`confirmed by data` · `supported (partial data)` · `hypothesis — verify with X`) through every later step. A later step may upgrade a label only with new evidence, and must say which.
4. **Definitions are fixed at step 0.** Later steps use `definitions_used` from the first packet. If a step meets a different definition (a report counting placed orders when revenue counts delivered), it writes it under `conflicts` and converts, never mixes.
5. **`ask_next` is a question, not a task list.** It narrows the next skill to what this request needs.
6. **Gaps don't stop the chain.** They move forward in `open_gaps` and end up in the final answer's confidence limits.
7. **Quotes keep their IDs** (`R-014`, `INT-3 @12:40`, `CHAT-22`).

## Final combined output (built from all packets)

```text
## <one-line verdict in the user's language>

### Evidence
- <finding> [label] — <number with formula or source ID>   (from step n)

### What it means
<3–6 sentences connecting the findings; correlation vs cause stated plainly>

### Confidence limits
- <gap or assumption> → <how it could change the answer> → <cheapest way to close it>

### Next step (this week)
<ONE action, owner if known, the metric and the decision rule:
 If <metric> ≥ <pass> by <date> → <do>. If < <fail> → <do>. In between → <one change>, rerun once.>

<sub>Chain: <skill> → <skill> → … · context: <file> · host: <Claude Code | Claude.ai | manual mode></sub>
```

The final output is **one** answer. Don't paste the packets to the user unless they ask; offer them as an appendix.
