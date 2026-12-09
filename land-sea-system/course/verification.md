# Verification record

Environment: local Windows 11 Home, Node 24.14.0, Next.js 16.2.2, Prisma 7.6.0, MySQL Community Server 8.0.45, Python 3.12 and Chrome. No hosted database or production credentials used.

| Check | Observed result |
|---|---|
| Clean install | Locked npm install and Prisma generation succeeded. An empty loopback MySQL schema accepted both migrations; seed completed. |
| Static checks | ESLint exit 0. Next route type generation and TypeScript no-emit check exit 0. |
| Release build | Next production compilation, prerender and standalone asset copy exit 0. Standalone server answered the test browser on port 3417. |
| Original evidence run | Run 5AE0EB: all 8 reported checks passed; see screenshots, PDF and terminal output in evidence/. |
| Separate checkout rehearsal | Independently cloned the course branch, installed dependencies and created another empty MySQL instance. Rebuilt and ran the browser suite again: run 734A81, 8/8 checks passed, PDF one page, total 151.73, database join matched. |
| Stop/restart | Stopped the private MySQL process, restarted using its existing data directory; database records retained. Default Windows MySQL service was not changed. |
| Report | Contents updated in Word; all 23 pages rendered using Word's page view and reviewed. Verified the sample invoice PDF text and visually inspected its rendered page. |

During the rehearsal, MySQL briefly held the bootstrap file after opening the TCP port. The helper now retries file removal. Next also initially selected a parent lockfile when the rehearsal checkout was nested. The final configuration explicitly sets both the Turbopack and standalone tracing root to the application folder. The repeated workflow ran from the resulting production bundle.

Coverage boundaries: no load/concurrency test, production deployment, mobile device run, or claim of exhaustive regression coverage for historical modules.
