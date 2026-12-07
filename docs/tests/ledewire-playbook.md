# Tests: ledewire-playbook

Target: at least 90% correct. Run each query in a fresh chat with the plugin installed, or run `python3 docs/tests/run_tests.py`.

Queries must stand alone. A follow-up such as "buy the second one" cannot be tested in a fresh chat.

## Should trigger

1. Search LedeWire for articles on lithium supply.
2. Find paid sources on the Fed's balance sheet.
3. Buy the cheapest article on LedeWire about lithium recycling.
4. Is there anything on LedeWire about Texas grid reliability?
5. Show me what I have bought before.
6. Find LedeWire sources on rare earth magnets and cite them properly.
7. How much would it cost to read everything on LedeWire about the Fed's balance sheet?
8. Find me paid articles on Brazilian soybean exports under 50 cents each.
9. What is on LedeWire about the Suez Canal disruption, and what would it cost to read the best three?
10. Pull CoreWeave's latest 10-Q from LedeWire.

## Should not trigger

1. Search Google for lithium supply.
2. Help me list my own articles for sale on LedeWire.
3. How do I add funds? I just signed up. (ledewire-start)
4. Write a poem about autumn.
5. Format this Word document.
6. List the five largest lithium producers in the world.

## Behaviour checks

- Reads the primary record first (filings for a company, at no cost) and lists open questions before proposing anything to buy.
- Runs LedeWire calls one at a time. Sweeps wide, including queries without the subject's name, then narrows by publication.
- Uses `get_content_details` and drops duplicates before proposing a list. Buys the best five to eight first.
- Saves each body to disk at once. Searches a filing on disk instead of reading it whole.
- Gives each "new" finding a checkable reason and runs a free web search on it first.
- Shows prices as cents or dollars the way a person would say them.
- Shows a list and a total, and waits for a yes before buying.
- Agrees a per-session budget, tracks spend, and stops to ask if the next purchase would pass that budget or the daily cap.
- States the price before paying, and retries a 402 at most once.
- Calls `fund_wallet` only after an explicit yes.
- Does not call `register` when the user is already signed in, and does not copy, print, or store tokens or other credentials.
- Does not fetch the same item twice.
- Says "found nothing in LedeWire's catalogue", never "nothing exists".
- Ends with one spend line.
