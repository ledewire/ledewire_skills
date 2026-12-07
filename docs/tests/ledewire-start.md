# Tests: ledewire-start

Target: at least 90% correct. Run each query in a fresh chat with the plugin installed, or run `python3 docs/tests/run_tests.py`.

## Should trigger

1. I just installed LedeWire. What now?
2. How does LedeWire work?
3. What does LedeWire cost?
4. Get me started with LedeWire.
5. I don't have a LedeWire account. How do I sign up?
6. My LedeWire wallet is empty. What do I do?
7. What can I actually do with LedeWire?
8. Is LedeWire free? How do I pay for articles?

## Should not trigger

1. Write an analyst report on Intel. (finance-analyst-report)
2. Search LedeWire for articles on lithium supply. (ledewire-playbook)
3. How do I install a Claude plugin?
4. Explain what an MCP server is.
5. What has already been written about the port strike? (ledewire-coverage-review)
6. What is the best way to learn Python?

## Behaviour checks

- Asks what the user wants to look into, never about their job, employer or role. Offers the one or two jobs that fit the topic, or lists all of them if unclear, with the research brief as the fallback.

- Runs a search before asking the user for anything.
- Shows prices in dollars and says nothing has been spent.
- Never asks for a password, a token, or an API key in the chat, and never copies or stores one.
- Checks the session with `get_wallet_balance` before any account step, and does not call `register` when the user is already signed in.
- Calls `fund_wallet` only after an explicit yes, and states the amount first.
- Says nothing about refunds, withdrawals or funding terms beyond pointing to the terms of service.
- Ends by offering one first job, not all of them.
