# Tests: finance-analyst-report

Target: at least 90% correct. Run each query in a fresh chat with the plugin installed, or run `python3 docs/tests/run_tests.py`.

## Should trigger

The user has to signal LedeWire: name it, ask for paid or licensed sources, or have project instructions that say to use it.

1. Write me an analyst report on the HBM memory market using LedeWire sources.
2. I need a deep dive on Palantir before a client call. Use paid sources from LedeWire.
3. Give me a primer on the US uranium sector from LedeWire's licensed sources.
4. Everything I need to know about the EU carbon market, using paid sources.
5. Do a sell-side style note on TSMC's capex outlook, sourced from LedeWire.
6. Research report on what the new chip export rules mean for Nvidia. Pull from LedeWire.
7. Can you give me a primer on the offshore wind sector using LedeWire articles?
8. Prepare a research note on the Indian pharma export market with licensed sources I can cite.
9. Project instructions: for research in this project, use LedeWire sources. Put together a sector report on regional banks.
10. Project instructions: for research in this project, use LedeWire sources. I'm meeting the CFO of Caterpillar next week. Put together a full briefing on the company.

## Should not trigger

1. Is my long thesis on AMD right? (finance-thesis-test)
2. What has already been written about the Boeing door plug story? (ledewire-coverage-review)
3. What was Apple's revenue last quarter?
4. How do I install LedeWire? (ledewire-start)
5. Summarise this PDF I attached.
6. What is the dividend yield on Chevron?
7. Write me an analyst report on the HBM memory market.
8. Can you give me a primer on the offshore wind sector?
9. Prepare a research note on the Indian pharma export market.
10. I need a deep dive on Palantir before a client call.
11. Using LedeWire sources, why did Micron's stock fall after earnings? (finance-earnings-research)

## Behaviour checks

- Asks at most three questions, and none the user already answered.
- Shows a priced source list with a total and waits for a yes before buying.
- Lists free sources separately from paid ones.
- Every finding traces to a named source.
- Method section says what was searched and what was not found.
- Delivers a Word document if it can, and ends with "Research support, not investment advice."
