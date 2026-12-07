# Campaign Agent

A multi-agent marketing campaign assistant, built to learn agent orchestration, guardrails and integrations by doing them properly.

A marketer describes a campaign in chat, for example:

> Find lapsed customers likely to respond to a winter sale and draft a campaign under $5,000.

The system then:

1. asks clarifying questions (goal, audience, budget, channel, dates) and turns the answers into a structured brief,
2. builds an audience segment from first-party customer and order data,
3. matches the segment to suitable products,
4. drafts personalized campaign copy,
5. checks the copy against brand and compliance rules, and
6. presents a campaign plan, with budget pacing and estimated reach, CTR and ROAS, for human approval before anything launches to a mock ad platform.

All data is synthetic.
No real customer data is used anywhere in this project.

## Status

Planning.
The specs for each stage live in GitHub issues, and each stage is meant to be complete and demoable on its own.

## Roadmap

1. [Multi-agent workflow](https://github.com/cesargdev/campaign-agent/issues/1): LangGraph orchestrator, specialist agents, Postgres and pgvector
2. [Concrete guardrails](https://github.com/cesargdev/campaign-agent/issues/2): read-only database role, text-to-SQL safety, budget caps, step limits, PII handling
3. [An MCP server with OAuth](https://github.com/cesargdev/campaign-agent/issues/3): authorization code with PKCE, client credentials, API keys, scopes
4. [Event-driven and resilient](https://github.com/cesargdev/campaign-agent/issues/4): event-triggered workers, 429 handling, circuit breaker, idempotency, caching
5. [Sandboxing and evals](https://github.com/cesargdev/campaign-agent/issues/5): a sandboxed analyst agent and an eval suite running in CI

## Running locally

You need [uv](https://docs.astral.sh/uv/) and Docker.

```sh
make install   # install Python and the locked dependencies
make up        # create .env from .env.example if missing, start Postgres, run migrations
make check     # lint, type check and test (needs Postgres running)
make down      # stop Postgres

make migration m="Describe the change"   # generate a migration after editing db/schema.py
```

## License

MIT
