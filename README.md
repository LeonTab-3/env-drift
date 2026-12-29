# env-drift

> Warns when Claude adds an environment variable that is missing from .env.example.

A small [Claude Code](https://code.claude.com) plugin. Requires `python3` on your PATH.

## Install
```
/plugin marketplace add LeonTab-3/env-drift
/plugin install env-drift@env-drift
```

## The problem
The code works on your machine, then breaks for everyone else because a new variable never made it into `.env.example`.

## What it does
After each code edit it compares the variables used in that file (JS/TS, Python, Go, Java, Kotlin) with your `.env.example`, `.env.sample` or `.env.template` and tells Claude what is missing.

It never opens your real `.env`, makes no network calls, and stays silent in projects without an example file.

## Development
```
python3 -m unittest discover -s tests
claude plugin validate .
```
Issues and pull requests are welcome.

## License
MIT
