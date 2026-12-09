# FleetOps: lecturer demonstration

Use a fresh Windows checkout, Git, Node 24 (tested: 24.14.0), npm, MySQL Community Server 8.0, and Chrome. No Railway account, Docker, MySQL root password, or live database is required. Internet access is needed for npm and the build-time Google fonts. The GitHub account needs permission to read the repository.

```powershell
git clone --branch course/viko-fleetops-demo https://github.com/amoez2005/Fleet-ops-system.git
cd Fleet-ops-system\land-sea-system
Remove-Item Env:DATABASE_URL,Env:JWT_SECRET -ErrorAction SilentlyContinue
npm.cmd ci
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\course-db.ps1
npm.cmd run db:setup
npm.cmd run lint
npm.cmd run typecheck
npm.cmd run build
$env:HOSTNAME='127.0.0.1'
$env:PORT='3417'
node --env-file=.env .next/standalone/server.js
```

Open **http://localhost:3417**. The first run creates a database on loopback port **33417**, stores generated credentials in the ignored local .env, applies two migrations, and seeds the baseline. If MySQL is installed elsewhere pass `-MySqlBin 'D:\path\to\bin'` to the helper. It refuses to overwrite an existing .env during initial setup. Keep server secrets and database files local. Do not run these commands against an existing production .env. The published demo logins are not suitable for an Internet deployment.

## Five-minute demonstration

| Step | What to do | What to show |
|---|---|---|
| 1 | Sign in as **noah.mercer@landsea.local** (operations). Under Assets create a Truck with a new code, e.g. FH-LAB01. Under Clients create CL-LAB01, East Quay Logistics. | The two new rows remain after reloading. Use new codes on repeat visits. |
| 2 | Under Assignments create Harbour delivery LAB01, choose that client, enter a UTC start, select the truck under linked assets, and create the assignment. | The assignment row shows the correct client and vehicle. |
| 3 | Under Maintenance select the same truck, enter Brake inspection and service/due dates, then Create Maintenance Record. | Point to the asset code and service type on the same row. |
| 4 | Sign out. Sign in as **leah.bennett@landsea.local** (finance). In Invoices select East Quay, issue and later due dates, the Harbour delivery, subtotal 125.40 and tax 26.33. Create the invoice. | Scroll the invoice table horizontally to the actions. Click **PDF**; open the download and show the job and 151.73 total. |
| 5 | Sign out and sign in as **mila.carter@landsea.local** (read-only). Open Assets. | Find the truck; there is no create, edit or delete action. The automated test also demonstrates server-side refusals. |

These three fictional users have the local seed password `Demo12345!`.

## Repeat the acceptance tests

Leave the server running. In a second PowerShell window in the application folder, use Python 3.12 and Chrome:

```powershell
py -3.12 -m venv .course-local\venv
.\.course-local\venv\Scripts\python.exe -m pip install -r course\requirements-test.txt
.\.course-local\venv\Scripts\python.exe course\test_workflow.py
```

Each run creates a fresh fictional client, truck, job, service and invoice. It keeps records for inspection. The tests use separate authenticated browser sessions, check a downloaded PDF, verify 400/403/409 responses and independently query MySQL. Screenshots and invoice from your run are in `.course-local/evidence`. The submitted example is in `course/evidence`.

**Stop:** Ctrl+C in the web server terminal; then `powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\course-db.ps1 -Stop`. To restart, rerun the helper without `-Stop`, then the three hostname/port/server lines. Stop the web server before rebuilding on Windows to avoid a locked standalone directory. To uninstall, stop both processes and remove only this disposable checkout in File Explorer. That permanently removes its local fictional database; export it first if needed. No Windows service was installed or changed.

**Scope:** tests cover the lecturer workflow, not every retained module. External hosting, mobile devices, concurrency/load, backups and production security certification are not verified. Rotate any production credential shared outside its secret store.

## Submitted evidence

Open [the 23-page Word report](FleetOps_Course_Project.docx), [the exported invoice](evidence/invoice.pdf) or [the verification record](verification.md). For optional report regeneration, supply the original course template: from the application folder run `npm.cmd install --prefix .course-local/report @viz-js/viz @resvg/resvg-js`, `node course/figures.mjs`, then `python course/make_report.py "path/to/project_template (2).docx"` with python-docx and Pillow installed. Update the contents field in Word, save and close, then run `python course/finalize_report.py` to remove editor identity. Report generation is not required for running FleetOps.
