# Tests: finance-thesis-test

Target: at least 90% correct. Run each query in a fresh chat with the plugin installed, or run `python3 docs/tests/run_tests.py`.

## Should trigger

The user has to signal LedeWire: name it, ask for paid or licensed sources, or have project instructions that say to use it.

1. My thesis: AMD gains share in data center GPUs through 2027. Poke holes in it using LedeWire sources.
2. What am I missing on my long Chevron idea? Check paid sources on LedeWire.
3. Is the bull case on regional banks already consensus? Use LedeWire.
4. Find evidence from paid sources for and against my view that solar installers are oversold.
5. Stress-test this with LedeWire articles: Uber's margins keep expanding.
6. I'm short Peloton because the subscriber base is shrinking. What is the counter-argument in LedeWire's licensed sources?
7. Project instructions: for research in this project, use LedeWire sources. Is my view that the Fed cuts twice more different from consensus?
8. Project instructions: for research in this project, use LedeWire sources. I think Costco's valuation is stretched. What is the strongest case that I am wrong?

## Should not trigger

1. Write a report on AMD. (finance-analyst-report)
2. What is AMD's price-to-earnings ratio?
3. What has been written about the Intel foundry story? (ledewire-coverage-review)
4. Get me started with LedeWire. (ledewire-start)
5. Summarise today's news on Nvidia.
6. Explain what a short squeeze is.
7. What am I missing on my long Chevron idea?
8. I think Costco's valuation is stretched. What is the strongest case that I am wrong?
9. Stress-test this: Uber's margins keep expanding.
10. Using LedeWire, what should I watch in Deere's results next week? (finance-earnings-research)

## Behaviour checks

- Restates the thesis and lists the claims it depends on.
- Searches for refuting evidence as hard as for supporting evidence.
- Tags each source supports, refutes or context, and shows a priced list before buying.
- Gives a verdict per claim, with refuting evidence as prominent as confirming.
- Says "none found in LedeWire's catalogue" when it finds no refuting evidence.
- Ends with "Research support, not investment advice."
