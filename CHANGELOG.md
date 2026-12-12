# Changelog

All notable changes to verifair are listed here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow [Semantic Versioning](https://semver.org/spec/v2.0.0.html): a minor version adds features, a patch version only fixes bugs.

Every pull request adds a line under **Unreleased**. A release moves those lines into a new version section.

## [Unreleased]

### Added

- Add a Star on GitHub button to the documentation and static demo.
- Add a Home Screen icon for the documentation site.

- In shared mode, a client address that sends more than 20 invalid API tokens in a minute gets 429 with `Retry-After`, without a database lookup, and so does one that calls `/auth/callback` more than 20 times in a minute, without a call to the sign-in provider. Valid tokens do not count. Set `VERIFAIR_AUTH_FAILURE_LIMIT` and `VERIFAIR_CALLBACK_LIMIT` (`0` turns a limit off); the counts are per process, so add a rate limit at the ingress when you run several replicas.
- Each member may keep 200 images and 200 MB (`VERIFAIR_IMAGE_QUOTA_COUNT`, `VERIFAIR_IMAGE_QUOTA_MB`, `0` turns a limit off); an upload over it gets 413. An upload also deletes that member's images that no report or comment uses and that are older than 24 hours.
- The docs site and its demo count visits with GoatCounter (no cookies; by its documentation, GoatCounter does not store IP addresses). A self-hosted verifair counts nothing; a test checks that the app holds no counting code.
- The README opens with who verifair is for and a one-line command to run it.
- The deployment docs say what verifair logs, including client addresses, query strings and member emails, and that you set how long logs are kept.
- The deployment docs recommend how long to keep the access log and the app log.
- A Privacy page says who runs the website and which services its pages talk to.
- The prompts export (`export-prompts.py`) reads Pi session files: only the prompts you typed, with `/skill:name` prompts shortened to the command and your words, and `@file` arguments shown as `[attachment]` or `[image]` without their path or content.

### Fixed

- Saving your name in local mode checks the page to go back to with the same rules as sign-in and the theme switch.
- The search dialog on the docs site has a name ("Search") that screen readers announce. The docs build fails if a Material upgrade changes the dialog's markup, so the name cannot silently disappear.
- The demo pages have a description for search engines, and the table in the currency rounding demo has a header in its first column.
- In local mode, the API refuses unknown host names (400) when its token is `change-me`, the token from the docs. Before, a malicious website could use DNS rebinding and that public token to read and write reports.
- The docs site gives each page its own description, Open Graph and Twitter card tags, and the home page a clearer title and structured data. The demo animation on the site is an MP4 (1 MB instead of 4 MB), and code comments and the footer have enough contrast.
- The docs home page loads screenshots only when they scroll into view and no longer waits for the diagram library before it shows text: on a phone (Lighthouse, mobile) the first text appears after 2.3 s instead of 7.3 s, and the page weighs 2.3 MB instead of 6.6 MB. Links in running text are underlined, and numbers and built-in names in dark-theme code blocks have enough contrast.

### Changed

- `docker-compose.yml` no longer has a default API token: `docker compose up` stops until `VERIFAIR_API_TOKEN` is set, and the quickstart generates one with `openssl rand -hex 32`. The image trusts `X-Forwarded-*` headers only from `127.0.0.1` by default (before, from any address); behind a proxy, set `FORWARDED_ALLOW_IPS` to its address or CIDR.
- CI now upgrades from the last release and fails if any demo review or comment reads differently afterwards, or if the upgraded database schema differs from a fresh one.
- CI opens the demo reviews in a real browser at phone, laptop and desktop widths and fails when the page scrolls sideways, list cells run into each other, text is cut off, or the status tabs hide the current tab.

## [0.13.0] - 2026-11-20

### Added

- Prompt coaching can export prompts from an OpenCode session (`opencode session export`), as well as Claude Code and Codex. Attached files show as `[image]` or `[attachment]`, never their content. Child (subagent) sessions are refused.

### Changed

- The review skill adds no prompts section when it cannot ask the author which prompts to leave out, for example in a non-interactive run. Before, an agent could decide on its own to share them all.

## [0.12.1] - 2026-11-20

### Fixed

- The status column in review lists is wide enough for "Awaiting implementation", which spilled into the risk column. The title column keeps its width at 1024px.
- The static demo shows list times as the app does ("waiting <1m"), not as a long date that was cut off.
- The status tabs above a review list no longer open scrolled too far right on screens 1024px and wider, which hid the first tabs.
- The report template example now shows 10.00 EUR everywhere. The staging check and its response said 13.33.

## [0.12.0] - 2026-11-19

### Added

- A static demo on the docs site, linked from the top of the README as "Try the demo review": the `scripts/demo.py` reviews, rebuilt on every docs deploy by `scripts/snapshot-demo.sh`. Commenting, signing and verdicts are off there.
- Prompt coaching can export prompts from local Codex rollout sessions as well as Claude Code. It keeps the author preview and selection flow, skips known injected context, and avoids mirrored prompt duplicates.

### Changed

- The demo reviews from `scripts/demo.py` are in different states: one to sign, one waiting for a reviewer, an approved plan waiting for its implementation, one approved at version 2, and a new one by Bob that waits for Alice's review. The static demo shows Alice's inbox.
- `docker compose up` pulls the release image instead of building it, and no longer publishes Postgres on port 5432, so it does not clash with a Postgres already on your machine. To run your checkout, run from source; contributors start a test database with one `docker run` line (see Contributing in the README).
- `AGENTS.md` (also read by Claude Code through `CLAUDE.md`) lists the checks to run before a pull request and the release steps.
- The prompt coaching docs explain how it fits with evals and DSPy: start without any setup, and move repeated advice into reusable prompts that evals can measure.

### Fixed

- The prompt export script runs on Python 3.9, the `python3` that macOS ships. It failed there with a `TypeError`.
- A signer who opens their approved review sees who approved it, instead of "Someone else has to approve it".
- In local mode, a requested reviewer shows under the name they last signed or reviewed with, once they have done either, instead of their id.
- The demo's high-risk review no longer shows the report template's hint lines.

## [0.11.0] - 2026-11-19

### Added

- Kustomize manifests in `deploy/kustomize`: a base, an optional bundled Postgres and an example overlay to copy. The Kubernetes section of `docs/deployment.md` shows how to try it with a port-forward and what to change for a team.
- A prompt in `docs/deployment.md` to paste into your coding agent: it asks whether to run verifair with Docker or on Kubernetes, shows its plan, deploys it and connects itself with the agent skill.
- Prompt coaching, with its own docs page and a demo review: the skill's `export-prompts.py` prints the prompts the author typed in a Claude Code session as a `## Prompts` section. The agent adds it only on request, after the author has read it and dropped what should stay private. Reviewers comment with the **suggestion** label, so it does not block approval.

### Fixed

- The agent skill's links to the API and tracing docs now work in an installed copy and in the copy from `GET /api/skill`. They point to the docs of the skill's own release, so a release also updates them. The skill and `docs/api.md` show how to check a token: `GET /api/skill` answers `200` for a working token, `401` when it is refused, and the command shows `000` when the URL is wrong or the server is down.

## [0.10.1] - 2026-11-14

### Changed

- The report template and the agent skill show evidence blocks under the Verification table: a request and response, notebook output or log lines that prove a row when a link is not enough.

## [0.10.0] - 2026-11-13

### Added

- `scripts/demo.py` loads four demo reviews into a local server, so the quickstart shows a full Inbox right away.
- Mermaid diagrams: a ```` ```mermaid ```` block in a report or plan is drawn as a diagram, with a button that shows its source so it can still be quoted. Mermaid 12.2.0 is served by verifair itself and loads only on pages that have a diagram.
- `POST /api/images` uploads a PNG, JPEG or WebP screenshot (up to 5 MB) and returns a `/images/…` URL to use in a report. A push that uses an unknown `/images/…` path is refused with 422 `images not found`. Deleting a report deletes the images only it used, and images no report has used for 7 days.

### Changed

- New report layout: Intent, Design, Edge cases, Verification, Not verified, Rollback, Security impact, Agent reviews, Judge this, Changes. Design shows a before/after, a diagram and links to runs instead of merge requests. Agent reviews is one row per review round with counts. Judge this comes after the evidence. Changes lists every merge request in merge order. The template, the agent skill and the demo reviews follow it; older reports keep their layout. If you set `VERIFAIR_REQUIRED_SECTIONS` yourself, drop `Links` from it: the new template has no Links section.

## [0.9.1] - 2026-11-09

### Changed

- The Agent tokens page and the Inbox setup box say that verifair runs no AI itself and that people who only review need no token.
- The README demo shows the full loop: agent publishes, author signs, reviewer comments, agent replies with version 2, author signs again, reviewer approves.

## [0.9.0] - 2026-11-07

### Fixed

- Accessibility fixes from an audit. Input borders and a few grey texts are darker so they are easier to see. The section numbers on a review page are easier to read. Links inside a paragraph are underlined. The sidebar and token page headings follow the page order. The review page has no second page banner, and the review summary and your review bar are named regions. The theme buttons are a named group. Code blocks that scroll can be reached with the keyboard.
- Keyboard and screen reader users no longer lose their place after posting a comment or reply, resolving or reopening a thread, cancelling a comment form, signing or unsigning, or withdrawing a verdict. Focus moves to the new message or the new status.

### Changed

- On the delete page, "Delete permanently" stays disabled until the typed id matches. The server still checks the id.
- On phones the members table is compact: name and email on top, then role, status and actions.
- The API explorer pages (`/docs` and `/redoc`) follow your theme: dark when you chose dark, or when your system is dark and you chose system.
- Docs, README feature list, screenshots and the demo GIF match the current app.

## [0.8.0] - 2026-11-07

### Security

- Images on other sites in a report are shown as a link ("Image from <host>: <alt text>") instead of being loaded, so opening a report no longer tells another site who opened it, and an agent cannot make reviewers' browsers call arbitrary addresses. The content security policy now allows images only from verifair itself and `data:`.

### Changed

- Text written by an agent is labelled in notifications. The review email's excerpt is headed "Judge this (written by the agent, not checked by verifair)", and Slack comment messages from the agent say "(agent)" after the name.

## [0.7.0] - 2026-11-07

### Security

- Comment anchoring no longer slows down sharply on huge, repetitive sections, so an agent-written report cannot stall the pages that show it. When the exact quoted context is gone after an edit, only the first 200 matches of the quote are compared, so in very repetitive text a moved comment can land on an earlier match.
- Local mode refuses web pages on dotted hostnames other than the one in `VERIFAIR_BASE_URL` (400 `Unknown host`), which blocks DNS-rebinding attacks from websites you visit. The API and health checks are not affected.
- The comment label matcher no longer backtracks on long runs of spaces.
- The API explorer pages (`/docs`, `/redoc`) load pinned Swagger UI 5.34.1 and ReDoc 2.5.4 with integrity hashes, and no longer load Google Fonts.
- The content security policy adds `base-uri 'none'` and `form-action 'self'`.

### Changed

- The API explorer and `openapi.json` show the real version and only the API and health endpoints.
- The **Docs** and **GitHub** links open in a new tab.
- Each sent email is logged (`email sent report=… recipients=N`, without addresses).

### Fixed

- The "Connect your coding agent" banner returns when every token of a member is revoked.

## [0.6.1] - 2026-11-06

### Fixed

- A heading inside a plan or report overlapped itself when it wrapped on a phone.
- On phones the verdict bar took about a quarter of the screen. The summary box is now one line that grows when you tap it, and is hidden when you cannot give a verdict.
- On phones the new agent token was cut off in its box; it now wraps so you can see all of it.
- Small buttons, comment label chips and "comment" links are at least 32px tall on phones.
- The project name in the phone breadcrumb is no longer squeezed to a few letters.
- The disabled **Approve** button is easier to read.
- After a refused sign-in, the button says **Sign in with another account** (or **Try again** after an error) instead of a plain "Sign in" next to "Trying again will not help".

## [0.6.0] - 2026-11-06

### Added

- Each version tag creates a GitHub release, with this changelog's section as its notes.

### Changed

- The theme switch is now a small icon control (monitor, sun, moon) next to **Sign out**, with a tooltip and a screen-reader label on each option.

## [0.5.0] - 2026-11-06

### Added

- A **System / Light / Dark** theme switch at the bottom of the sidebar. The choice is saved per browser; System follows the operating system.

## [0.4.0] - 2026-11-06

### Added

- [Conventional Comments](https://conventionalcomments.org) labels: buttons above the comment box add `praise:`, `nitpick:`, `suggestion:`, `issue:`, `question:`, `thought:`, `todo:`, `chore:` or `note:` to the comment. `issue` and `todo` make it blocking, the others non-blocking. Threads show the label as a badge; it is stored as plain text, so agents read it as is.

## [0.3.0] - 2026-11-06

### Added

- **Unapprove** and **Withdraw request**: after you approve or request changes, that button turns into its undo and removes your verdict on the version.
- **Unsign**: the signer or an admin can unsign the current version while nobody has given a verdict on it.
- Withdrawing a verdict posts to Slack, like giving one.
- **Docs** and **GitHub** links at the bottom of the sidebar.

### Changed

- Clearer dividers, spacing and numbered headings between the sections of a review.
- In a plan-first review, the plan's approval and signature can no longer be undone once the implementation is attached.

### Fixed

- After approving, the **Approve** button stayed active and could record the same verdict again.
- The API explorer at `/docs` and `/redoc` was blank, because the content security policy blocked its scripts.

## [0.2.0] - 2026-11-06

### Changed

- The skill is installed with [`npx skills`](https://github.com/vercel-labs/skills), pinned to the server's version, so it works for Claude Code, Codex, Cursor and other agents. `GET /api/skill` stays as a fallback without Node.js.
- Clearer navigation: **Assigned to me** (you are the reviewer), **Created by me** (you are the author) and **All reviews**. The app now says "review" for the document everywhere.

## [0.1.3] - 2026-11-06

### Added

- **Archive** and **Restore** a review: it leaves the Inbox, lists and sidebar but stays readable at its link. The owner, requested reviewers and admins can do it, also through the API (`POST /api/reports/{id}/archive` and `/restore`). An **Archived** tab finds archived reviews again.
- **Archive project** (admins): archives every review in a project.
- **Delete permanently** (admins): removes a review and everything on it, after typing its id.

## [0.1.2] - 2026-11-06

### Added

- Onboarding: the first-run page and the Agent tokens page show how to install the skill (`GET /api/skill`), and members without a token see a "Connect your coding agent" banner.
- A welcome email when an admin adds a member.
- The new token is filled into the `export` lines right after you create it.
- Optional open sign-up (`VERIFAIR_OPEN_SIGNUP=true`): anyone from the allowed domains becomes a member on first sign-in. Off by default.

## [0.1.1] - 2026-11-06

### Fixed

- Resolve, Reopen and Mark blocking now work without JavaScript.
- A blank comment shows "The comment is empty" instead of a vague error.
- Pages are no longer cached by browsers or proxies (`Cache-Control: no-store`), and HTTPS deployments send `Strict-Transport-Security`.

## [0.1.0] - 2026-11-05

### Added

- First release. Coding agents publish change reports through a JSON API; people sign them, comment on any text, and approve or request changes, with versions, blocking threads and an Inbox grouped by whose turn it is.
- Plan-first reviews, optional execution traces, local and shared mode with Google or OpenID Connect sign-in, members, admins and per-member agent tokens, optional Slack messages and review emails.
- Docker image at `ghcr.io/romanzdk/verifair` and the `verifair-review` agent skill.

[Unreleased]: https://github.com/romanzdk/verifair/compare/v0.13.0...HEAD
[0.13.0]: https://github.com/romanzdk/verifair/compare/v0.12.1...v0.13.0
[0.12.1]: https://github.com/romanzdk/verifair/compare/v0.12.0...v0.12.1
[0.12.0]: https://github.com/romanzdk/verifair/compare/v0.11.0...v0.12.0
[0.11.0]: https://github.com/romanzdk/verifair/compare/v0.10.1...v0.11.0
[0.10.1]: https://github.com/romanzdk/verifair/compare/v0.10.0...v0.10.1
[0.10.0]: https://github.com/romanzdk/verifair/compare/v0.9.1...v0.10.0
[0.9.1]: https://github.com/romanzdk/verifair/compare/v0.9.0...v0.9.1
[0.9.0]: https://github.com/romanzdk/verifair/compare/v0.8.0...v0.9.0
[0.8.0]: https://github.com/romanzdk/verifair/compare/v0.7.0...v0.8.0
[0.7.0]: https://github.com/romanzdk/verifair/compare/v0.6.1...v0.7.0
[0.6.1]: https://github.com/romanzdk/verifair/compare/v0.6.0...v0.6.1
[0.6.0]: https://github.com/romanzdk/verifair/compare/v0.5.0...v0.6.0
[0.5.0]: https://github.com/romanzdk/verifair/compare/v0.4.0...v0.5.0
[0.4.0]: https://github.com/romanzdk/verifair/compare/v0.3.0...v0.4.0
[0.3.0]: https://github.com/romanzdk/verifair/compare/v0.2.0...v0.3.0
[0.2.0]: https://github.com/romanzdk/verifair/compare/v0.1.3...v0.2.0
[0.1.3]: https://github.com/romanzdk/verifair/compare/v0.1.2...v0.1.3
[0.1.2]: https://github.com/romanzdk/verifair/compare/v0.1.1...v0.1.2
[0.1.1]: https://github.com/romanzdk/verifair/compare/v0.1.0...v0.1.1
[0.1.0]: https://github.com/romanzdk/verifair/releases/tag/v0.1.0
