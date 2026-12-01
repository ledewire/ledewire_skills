# Tests: ledewire-research-brief

Target: at least 90% correct. Run each query in a fresh chat with the plugin installed, or run `python3 docs/tests/run_tests.py`.

## Should trigger

The user has to signal LedeWire: name it, ask for paid or licensed sources, or have project instructions that say to use it.

1. Give me a background brief on the Florida redistricting fight using LedeWire sources.
2. I'm interviewing a state senator tomorrow. Get me up to speed on her record with paid sources from LedeWire.
3. Using LedeWire, brief me on the history of the Colorado River water-sharing negotiations.
4. I'm writing a paper on microplastics regulation in the EU. Find licensed sources on LedeWire and give me a sourced overview, in APA.
5. What do I need to know about the FTC's case against Amazon? Use LedeWire.
6. Project instructions: for research in this project, use LedeWire sources. Explain the dispute over the Line 5 pipeline in Michigan.
7. Project instructions: for research in this project, use LedeWire sources. Background on the teachers' strike in Los Angeles for a meeting this afternoon.

## Should not trigger

1. Give me a background brief on the Florida redistricting fight.
2. Explain how redistricting works.
3. Write an analyst report on Amazon using LedeWire. (finance-analyst-report)
4. Is it true that the state senator voted against the budget? Check LedeWire. (journalism-fact-check)
5. What has already been written about Line 5? Use LedeWire. (ledewire-coverage-review)
6. Get me started with LedeWire. (ledewire-start)

## Behaviour checks

- Reads the primary record first (the bill, docket, record or filings) and lists the questions the brief must answer.
- For political or contested subjects, searches across perspectives and states each position fairly, with no opinion of its own.
- Shows a priced list tied to questions and waits for a yes.
- Marks which findings the catalogue added, with a reason for each.
- Uses the citation style the user asked for, and ends with the research disclaimer and a spend line.
