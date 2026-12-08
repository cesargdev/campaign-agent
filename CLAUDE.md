# Campaign Agent

A public portfolio project for learning AI engineering hands-on.
Learning the concepts is the point, not just getting working code.
Each stage's spec lives in a GitHub issue (Stage 1 is #1, later stages are #2-#5); read the current stage's issue with `gh issue view <n>` before starting a step, and build only what that stage asks for.

## How I want to work

- Work through the build order in the current stage's issue. Do ONE step per session unless I say otherwise, then stop.
- Before writing code for a step, explain the concepts it involves in plain language: what it is, why it exists, what problem it solves, and how it would show up in an interview. Keep it short and concrete, and use this project as the example.
- Then show me the plan for the step (files, what each does) and wait for my OK before writing.
- Keep diffs small. After each meaningful piece, explain what you wrote and why, and point out the one or two lines that matter most.
- When there's a real design choice, give me your recommendation and the trade-off in a sentence or two. Don't list every option.
- At the end of the step, give me 3 short questions on the concepts explained at the start of the step (not build details), and a 3-5 line summary I can keep as notes.
- Save each step's explanations (concepts, plan, design choices, what we built, the check questions and the summary) to `notes/stage-<n>/<step>-<name>.md`, for interview review later. `notes/` is git-ignored.
- I can get overwhelmed, so prefer fewer, deeper explanations over long walls of text.

## Engineering standards

- Python 3.11+, uv (pinned lockfile), ruff for lint and format, mypy, pytest with the LLM mocked. Everything must pass before a step is done.
- Commits: small and meaningful, plain imperative messages in the style already in the repo (`git log`), no prefixes, no co-author lines. Commit when a step is done and verified, then push.
- No secrets in the repo; config through `.env` with a `.env.example`.
- When a step is done, tick its checkbox in the stage's issue.
