# Security

Report a problem privately through **Security → Report a vulnerability** on this repository.

- **Model files cannot run code.** The trees are JSON. Python and the page both check every tree before use: lists of equal length, features that exist, and children that always come after their parent, so walking a tree always ends. `pickle` and `joblib` are not used.
- **The data is pinned.** The download comes from a fixed commit and must match a SHA-256 checksum.
- **Inputs are checked.** `masnaa score` refuses unknown product types, text in number columns, values that are not finite and readings outside physical limits, and names the line and column.
- **The page stays local.** It loads files from its own site only, under a content policy that blocks other scripts and connections, and writes every value as text.

## Limits

This is a decision aid. An alarm means "inspect", never "keep running" or "safe". The model was trained on synthetic data and has not been checked on a real machine. Before use on a line, retrain on that line's history and keep a person in charge of every stop or start.
