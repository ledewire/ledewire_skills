# Tests: journalism-fact-check

Target: at least 90% correct. Run each query in a fresh chat with the plugin installed, or run `python3 docs/tests/run_tests.py`.

## Should trigger

The user has to signal LedeWire: name it, ask for paid or licensed sources, or have project instructions that say to use it.

1. Fact-check this using LedeWire: violent crime fell 20% last year.
2. A candidate said the plant closure cost 4,000 jobs. Check it against paid sources on LedeWire.
3. Did the governor really say "we will never raise the gas tax"? Find the original with LedeWire.
4. Using LedeWire, find who first reported that the bridge inspection was skipped, and whether it holds up.
5. Check the numbers in this paragraph with licensed sources: the city spent $40 million on the stadium and got 200 jobs.
6. Project instructions: for research in this project, use LedeWire sources. Is it true the senator voted against the farm bill three times?

## Should not trigger

1. Fact-check this: violent crime fell 20% last year.
2. What does a fact-checker do?
3. Give me a LedeWire background brief on the governor's record. (ledewire-research-brief)
4. What has already been written about the stadium deal? Use LedeWire. (ledewire-coverage-review)
5. Test my thesis that the plant closure hurts the stock. Use LedeWire. (finance-thesis-test)

## Behaviour checks

- Writes the claim exactly and splits it into checkable parts.
- Goes to the primary record first, and checks definitions, periods and units for numbers.
- Traces the origin of the claim and counts origins, not reprints.
- Rates each part confirmed, contradicted, misleading or unverified, with what each rests on.
- Applies the same standard whoever made the claim. Says what could not be checked and what would settle it.
