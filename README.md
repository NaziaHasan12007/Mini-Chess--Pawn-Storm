# Python starter kit

1. `pip install -r requirements.txt` (Python 3.10+).
2. Start the local referee: `referee-local --game gomoku --debug` (see the guide, section 7).
3. Run `python client.py`. It plays random legal moves.

Environment: `REFEREE_URL` (default `http://localhost:7070/api/v1`) and `REFEREE_TOKEN` (default `local`).
For the tournament site set both to the values on your team slip.

**Where your engine goes:** replace `choose_move(turn, budget_ms)` in `client.py`. Stop searching at about 4 s
(iterative deepening). `legal_moves` is only sent in debug practice games, so your engine needs its own move generator.

Guide: see the student guide, section 9.
