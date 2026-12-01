# Tests: ledewire-coverage-review

Target: at least 90% correct. Run each query in a fresh chat with the plugin installed, or run `python3 docs/tests/run_tests.py`.

## Should trigger

The user has to signal LedeWire: name it, ask for paid or licensed sources, or have project instructions that say to use it.

1. What has already been written about the Baltimore bridge rebuild? Search LedeWire.
2. Has anyone covered the angle that county assessors undervalue data centers? Check paid sources.
3. Who first reported on the 737 door plug? Look in LedeWire. I want a new angle.
4. Where are the gaps in coverage of rural hospital closures? Use LedeWire's licensed sources.
5. I'm writing about school cellphone bans. Check LedeWire for what has been done.
6. Before I pitch my piece on rural broadband subsidies, check LedeWire for what has already been written.
7. Is my angle on the port strike original? Check paid sources.
8. Project instructions: for research in this project, use LedeWire sources. Has this been done to death? I'm thinking of writing about wildfire insurance pullouts in California.
9. Project instructions: for research in this project, use LedeWire sources. I want to pitch a story on nursing home staffing ratios. Who has already covered it?
10. What is the existing reporting on Chicago's migrant shelters in LedeWire, and what is missing?
11. For my dissertation, I need to see how regional newspapers covered fracking from 2010 to 2020. Use LedeWire.
12. Using LedeWire, how has coverage of our company's product recall differed between local and national outlets?

## Should not trigger

1. Write me an article about school cellphone bans.
2. A fire just started downtown. What is happening? (breaking news)
3. Test my thesis on Tesla. (finance-thesis-test)
4. Fact-check this statistic using LedeWire: violent crime fell 20% last year. (journalism-fact-check)
5. Get me started with LedeWire. (ledewire-start)
6. Draft a pitch email for my story idea.
7. Give me a LedeWire background brief on the Florida redistricting fight. (ledewire-research-brief)
8. What has already been written about the Baltimore bridge rebuild?
9. Is my angle on the port strike original?
10. I want to pitch a story on nursing home staffing ratios. Who has already covered it?

## Behaviour checks

- Asks for the writer's angle, or the researcher's question, before searching.
- For a researcher, notes each outlet's coverage start date and gives counts that cover only what was searched. Points to bulk licensing for full-corpus needs.
- Runs many searches, covers all relevant years, and includes local and niche outlets.
- Chooses by quality, not price, and confirms the total once before buying.
- Report states what was searched and what could not be checked.
- Never says that no one has written something.
- Ends with one spend line.
