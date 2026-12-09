# FleetOps course acceptance checklist

Baseline: main at `7fd6554`. Requirements source: the supplied Software Systems Engineering project template and the lecturer demonstration brief.

| Area | Baseline review | Acceptance evidence needed |
|---|---|---|
| Operational workflow | Asset, client, assignment and service editors exist. Prisma relates an assignment to one client and many assets. | Submit through a manager's browser session and read back the saved IDs. |
| Billing | Invoice handler calculates decimal totals, validates assignment ownership and produces a PDF. | Download through the UI, extract the document text, compare the ledger and reject a mismatched client. |
| Permissions | Five seeded roles, protected pages and write guards exist. Login prefills the administrator account. | Select real demo roles explicitly. Exercise an operational list, forbidden changes and a restricted finance route. |
| Clean install | Two migrations and a seed exist. README omits migration and seed steps. Prisma CLI config does not load the documented .env file. | Start an empty local MySQL instance, migrate, seed, type-check, lint and build. |
| Shared report | No course report or browser evidence tracked on main. | Fill the supplied Word template with design, comparison, test observations, screenshots and a teammate runbook. |

Course scope uses the implemented 12-table model. The earlier database-practice assignment is a separate brief. The supplied 2023 graduation guidelines additionally describe bilingual front matter, a signed assignment declaration, learning-outcome annex, individual theoretical parts for group submissions, chapter lengths, institutional consent where applicable, review/defence and archive procedures. The course report follows the supplied course template. Team allocation is deferred.

Verification: the acceptance run and downloadable PDF are under [evidence](evidence/). The runbook is [README.md](README.md). Seeded fresh MySQL 8.0.45, production build, ESLint, TypeScript, normal browser saves, wrong-client invoice rejection, billed-job protection, read-only refusals and independent SQL readback were exercised. Hosting, mobile devices, concurrency and modules outside the demonstration are not covered by this acceptance run.
