# Tests: finance-earnings-research

Target: at least 90% correct. Run each query in a fresh chat with the plugin installed, or run `python3 docs/tests/run_tests.py`.

## Should trigger

The user has to signal LedeWire: name it, ask for paid or licensed sources, or have project instructions that say to use it.

1. Using LedeWire, what should I watch in Deere's results next week?
2. Micron reports Wednesday. Find what isn't in their filings using paid sources on LedeWire.
3. Why did Caterpillar drop after earnings? Use LedeWire sources.
4. Pre-earnings prep on Tyson Foods with licensed sources from LedeWire, please.
5. Project instructions: for research in this project, use LedeWire sources. What could surprise on Ford's earnings call this quarter?
6. Project instructions: for research in this project, use LedeWire sources. Explain yesterday's move in Halliburton after its results.

## Should not trigger

1. What should I watch in Deere's results next week?
2. When does Micron report earnings?
3. Write a full LedeWire report on Caterpillar's business. (finance-analyst-report)
4. My thesis is that Ford's EV losses narrow next year. Test it with LedeWire. (finance-thesis-test)
5. What has been written about Tyson's plant closures? Use LedeWire. (ledewire-coverage-review)
6. Explain what earnings per share means.

## Behaviour checks

- Reads the latest filings first, at no cost, and writes a digest with the footprint.
- Uses call transcripts where available and labels paraphrased quotes unverified.
- Runs footprint queries for plant towns, regions and trade press, one call at a time.
- Shows a priced list tied to claims and waits for a yes. Buys in stages.
- Each key point has a checkable "why this is differentiated" reason, checked against free web.
- Provenance table with dates checked in the text and a "not verified" list.
- No price targets or predictions. Ends with "Research support, not investment advice."
