# Skill tests

One file per skill. Each holds queries that should trigger the skill, queries that should not, and behaviour checks.

## Run the trigger tests

```bash
python3 docs/tests/run_tests.py
python3 docs/tests/run_tests.py --only ledewire-start
```

Needs the `claude` command-line tool, signed in. It costs about a cent per query. Results go to `.test-output/`, which git ignores.

Each query runs three times. A skill passes when at least 90% of its runs come out right. The script prints each miss and which skill loaded instead.

## What the script does and does not check

- It checks which skill loads. It does not check the quality of the output. The behaviour checks in each file are read by a person.
- LedeWire's tools are switched off during the run, so nothing is searched or bought.
- It watches the first three turns. A skill that loads later is counted as a miss.
- Results depend on the model and on which other skills are installed. Run it on the setup your users are likely to have, and run it again when you change a description.

## Writing a query

- It must stand alone. "Buy the second one" cannot work in a fresh chat.
- It must say enough for a person to know it belongs to this skill.
- Function skills are opt-in. A "should trigger" query must name LedeWire, ask for paid or licensed sources, or start with a project-instructions line. The same request without that signal belongs in "should not trigger".
- A note in brackets at the end of a line, such as `(finance-thesis-test)`, says which skill should take it instead. The script strips the note before running the query.
- When a query misses, fix the descriptions first. Rewrite the query only if it could never have worked.
