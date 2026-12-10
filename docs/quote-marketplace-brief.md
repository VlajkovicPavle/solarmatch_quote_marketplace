# Take-Home Assignment: SolarMatch Quote Marketplace

*EnergySage Engineering — Technical interview · Round 2 take-home*

> **Status: Frozen.** This Markdown copy preserves the assignment from `quote-marketplace-brief.pdf`.

## The Story

SolarMatch connects homeowners who want solar panels with installers who compete for the job. A homeowner describes their home once, receives several quotes, compares them side by side and accepts one.

Today this happens over email and phone calls. Offers arrive in different formats and are hard to compare, homeowners do not want to hand their address to five companies before choosing one, and installers never know whether they are still in the running.

## What We Need

Build the web application — backend and frontend — that runs this marketplace.

A homeowner can:

- Register and log in.
- Create a project for their home: street address, ZIP code, state, average monthly electric bill, roof type (asphalt shingle, metal, tile or flat) and an optional note.
- Compare the quotes on a project side by side, sorted by total price, price per watt or warranty.
- Accept one quote.

An installer can:

- Register and log in.
- Browse open projects, filtered by state.
- Submit quotes on a project — more than one if they want to offer alternatives. A quote has a system size (kW), total price, solar panel manufacturer, number of solar panels, warranty (years), estimated annual production (kWh) and an optional message.
- Edit or withdraw a quote while it is still pending, and follow the status of all their quotes.

Some things must always hold, no matter how the application is used:

- People see only what is theirs. Homeowners see their own projects and the quotes on them. Installers see their own quotes.
- The address is protected. An installer sees only the ZIP code and state of a project — never the street address — until their quote is accepted.
- One winner. Accepting a quote closes the project and declines every other pending quote on it, including the ones from other installers. A project never ends up with two accepted quotes, and a closed project takes no new quotes.
- Price per watt comes from the backend: total price / (system size in kW × 1,000), rounded to 2 decimal places. $21,000 for 7.5 kW is $2.80/W.
- Money is exact, and values that make no sense — a 0 kW system, a negative price — are refused with a clear error.

## What Matters to Us

- The rules hold when someone skips the user interface and calls the backend directly.
- A project always ends up in the right state, even when two things happen at once.
- A new page or a new field is a small, safe change.
- The code is easy to read.

## What Is Up to You

Everything about how. The data model, the shape of the API, how login works, the layout of the pages, how edge cases behave — these are your decisions, and they are what we want to talk about. Where this brief is silent or ambiguous, choose something reasonable and write the choice down in the README. You can also ask us.

## Technical Constraints

- Backend: Python 3.11+ (FastAPI, Flask or Django). State your choice in the README.
- Database: PostgreSQL, or a locally running DynamoDB. Enforce what you can in the database (constraints, conditional writes), not only in application code.
- Frontend: a Vue 3 single-page app with Vite, Vue Router and the Composition API. Pinia and TypeScript are recommended. Any component library (or none) is fine — we look at structure and behaviour, not visual polish.
- Login: session cookies or tokens, your choice. Passwords are hashed with a proper algorithm.
- Runs with one command: `docker compose up` starts the database, the backend and the frontend.
- We do not provide any data: create your own, and make one more command load it, including a demo user for each role, so we can log in and click around straight away and you have something to show when you present your work.
- Tests: a small number of backend tests (pytest, against a real database) for the rules above, and at least two frontend tests (Vitest). We prefer five tests that cover the tricky cases over fifty that cover getters.
- Lint and type checks pass with the tools of your choice. Say how to run them.
- No secrets in the repository — use an `.env.example`.
- AI assistants are allowed. You must be able to explain and change every line you submit — the tests included.

Not expected: deployment, real email, payments, password reset, file uploads, an admin area, a polished visual design, or more than these two roles.

## What to Deliver

1. A Git repository (GitHub/GitLab/Bitbucket link, or a zip with its history) with the backend, the frontend and the `docker-compose.yml`.
2. A `README.md` with: how to run, test and lint; the demo logins; the decisions you made and their trade-offs; what you left out or would change; roughly how long you spent; and what you used AI assistants for.
3. A `TEST_PLAN.md`, one page at most: what you would test next and why, which flows deserve an end-to-end test, and what you would check by hand before a release. A short list beats an essay.
4. Optional: screenshots of the application in the repository, so the main pages can be seen without running it.

## Time Expectation

This assignment is designed to take about 8 hours, and you have 7 calendar days to submit. Please do not spend more than that. A smaller scope that works and that you understand beats a bigger one that does not. If you run out of time, stop, and say in the README what is missing.

## Live Session (90 minutes)

After you submit, we will meet for a 90-minute call.

- ~15 minutes — you show the application as both roles and walk us through how it is built.
- ~20 minutes — we ask about the decisions you made in the code. We will pick one or two of your tests and ask what each one proves and what would make it fail.
- ~25 minutes — we talk about how you would extend it with a new feature.
- ~20 minutes — we ask you to change or add something in your running code. You will not know the change in advance, but it will be a natural next step for the product. Use your normal tools; we care about how you work, not about memorisation.

Have the project running locally and your editor ready to share before the call.

Good luck — and if anything is unclear, ask. That is also something we value.
