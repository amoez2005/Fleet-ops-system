"""Rebuild from the supplied course template, diagram PNGs and observed demo evidence."""
from pathlib import Path
import re
import sys
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH as Align
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor, Inches
from PIL import Image, ImageDraw, ImageFont

root = Path(__file__).resolve().parents[1]
course = root / "course"
ev = course / "evidence"
fig = root / ".course-local/figures"
tag = (ev / "results.txt").read_text(encoding="utf-16").split("Run ID:")[-1].strip()
template = Path(sys.argv[1])
d = Document(template)
body = d._element.body
for node in list(body):
    if node.tag != qn("w:sectPr"):
        body.remove(node)
sec = d.sections[0]
sec.top_margin, sec.bottom_margin = Cm(2.15), Cm(2)
sec.left_margin, sec.right_margin = Cm(2.7), Cm(2)
sec.footer_distance = Cm(.9)
for part in (sec.footer, sec.first_page_footer, sec.header, sec.first_page_header):
    for node in list(part._element):
        part._element.remove(node)
    part.add_paragraph()
foot = sec.footer.paragraphs[0]
foot.alignment = Align.RIGHT
foot.add_run("FleetOps  /  Software Systems Engineering       ")
field = OxmlElement("w:fldSimple")
field.set(qn("w:instr"), "PAGE")
foot._p.append(field)
d.core_properties.author = "FleetOps project"
d.core_properties.last_modified_by = "FleetOps project"
d.core_properties.title = "FleetOps: Software Systems Engineering Project"
d.core_properties.comments = ""
for name, size, colour in [("Normal",11,"182B2C"), ("Heading 1",19,"163A39"), ("Heading 2",14,"204F4C"), ("Title",31,"161A1A")]:
    st = d.styles[name]
    st.font.name = "Calibri"
    st.font.size = Pt(size)
    st.font.color.rgb = RGBColor.from_string(colour)
    pf = st.paragraph_format
    pf.space_before, pf.space_after = Pt(0), Pt(6)
    pf.first_line_indent, pf.left_indent = Cm(0), Cm(0)
    pf.line_spacing = 1.12
    pf.page_break_before = False
    if name != "Title":
        pf.alignment = Align.LEFT


def p(t):
    return d.add_paragraph(t)


def head(t, level=2):
    h = d.add_paragraph(t, style=f"Heading {level}")
    h.paragraph_format.space_before = Pt(7)
    return h


def page(title, level=2):
    d.add_page_break()
    head(title, level)


def note(t):
    q = p(t)
    q.runs[0].italic = True
    q.runs[0].font.size = Pt(10)


def table(headers, rows, widths=None):
    tbl = d.add_table(rows=0, cols=len(headers))
    tbl.style = "Table Grid"
    if widths:
        tbl.autofit = False
        for col,w in zip(tbl.columns,widths):
            col.width = Cm(w)
    for j,row in enumerate([headers,*rows]):
        rr=tbl.add_row()
        rr._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
        for i,(cell,txt) in enumerate(zip(rr.cells,row)):
            if widths:
                cell.width=Cm(widths[i])
            q=cell.paragraphs[0]
            q.paragraph_format.space_after=Pt(3)
            q.paragraph_format.space_before=Pt(3)
            q.paragraph_format.line_spacing=1.05
            r=q.add_run(txt)
            r.font.size=Pt(10.3)
            if j==0:
                sh=OxmlElement("w:shd")
                sh.set(qn("w:fill"),"285550")
                cell._tc.get_or_add_tcPr().append(sh)
                r.bold=True
                r.font.color.rgb=RGBColor.from_string("FFFFFF")
    d.add_paragraph().paragraph_format.space_after=Pt(0)


def pic(file,caption,width=6.55,height=4.5):
    iw,ih=Image.open(file).size
    w=min(width,height*iw/ih)
    q=d.add_paragraph()
    q.alignment=Align.CENTER
    q.paragraph_format.keep_with_next=True
    q.add_run().add_picture(str(file),width=Inches(w))
    note(caption)


def mock(file,title,labels,records):
    im=Image.new("RGB",(1220,355),"white")
    draw=ImageDraw.Draw(im)
    font=lambda n:ImageFont.truetype("C:/Windows/Fonts/calibri.ttf",n)
    draw.rounded_rectangle((5,5,1215,349),radius=18,outline="#648782",width=3)
    draw.text((28,20),title,font=font(31),fill="#193d38")
    draw.line((28,66,1192,66),fill="#92a9a4",width=2)
    for idx,l in enumerate(labels):
        y=82+idx*52
        draw.text((30,y),l,font=font(23),fill="#193d38")
        draw.rounded_rectangle((230,y-1,527,y+35),radius=5,outline="#78928b",width=2)
    draw.rounded_rectangle((29,257,242,306),radius=6,fill="#315e57")
    draw.text((48,264),"Save record",font=font(24),fill="white")
    draw.rectangle((566,82,1185,308),outline="#829991",width=2)
    for i,r in enumerate(records):
        draw.text((586,93+i*55),r,font=font(24),fill="#223e3a")
        if i<3: draw.line((580,133+i*55,1168,133+i*55),fill="#d0dcd7")
    im.save(fig/file)


for t in ["VILNIUS COLLEGE","FACULTY OF ELECTRONICS AND COMPUTER SCIENCE"]:
    q=p(t);q.alignment=Align.CENTER;q.runs[0].bold=True
q=d.add_paragraph("FleetOps", style="Title");q.alignment=Align.CENTER;q.paragraph_format.space_before=Pt(120)
q=p("Fleet operations, maintenance and billing");q.alignment=Align.CENTER;q.runs[0].font.size=Pt(19)
q=p("SOFTWARE SYSTEMS ENGINEERING  /  PROJECT WORK");q.alignment=Align.CENTER
q=p("Shared implementation and verification report");q.alignment=Align.CENTER
q=p("Vilnius, 2026");q.alignment=Align.CENTER;q.paragraph_format.space_before=Pt(100)
d.add_page_break()
head("CONTENTS")
q=p("")
fld=OxmlElement("w:fldSimple");fld.set(qn("w:instr"),'TOC \\o "1-1" \\h \\z \\u');q._p.append(fld)
head("Reading the evidence")
p("The reference build runs in Chrome on Windows against a fresh local MySQL database. The operations manager and finance manager used separate accounts. Run "+tag+" produced a one-page invoice for 151.73. A direct SQL join independently confirmed the records behind that invoice.")
p("The repository contains the original-size screenshots, the downloaded PDF, an executable acceptance test and exact setup commands. Only fictional records are used. The screenshots in chapter 4 are implementation evidence; the wireframes in chapter 2 are design illustrations.")
page("INTRODUCTION",1)
head("Origin, aim and tasks")
p("When a fleet is hired out, the dispatcher needs to know which vehicle served which customer. The workshop records work against the vehicle, while finance bills the customer for the job. A truck code alone cannot identify the billable customer: the same truck may serve many jobs.")
p("The aim is to demonstrate this handover without re-entering the job or granting operations staff access to billing. The customer is a hypothetical fleet operator; no external organisation or real client data is represented.")
table(["Objective","Completion criterion"],[
("1. Analyse the domain","Compare three products and select requirements for dispatch, service and billing."),
("2. Model the solution","Describe actors, validated flows and the relational keys that connect their work."),
("3. Complete the reference implementation","Start from a clean checkout, migrate MySQL and operate the main workflow in Chrome."),
("4. Verify the business rules","Show a saved job, linked maintenance, an accurate PDF and server-side refusals."),
("5. Transfer the project","Provide the shared design, manual, test evidence and repeatable runbook.")],[7,9])
head("Scope and means")
p("FleetOps extends a Next.js/TypeScript application rather than replacing it. Assets, clients, assignments, maintenance, invoices, revenues, salaries, categories, users and access controls remain in the project. This acceptance run concentrates on the first five. Git tracks source and milestones; the course branch keeps the original main branch separate.")
page("Work plan and risks")
p("The Gantt chart is a proposed sequence for a three-week course delivery, not a reconstruction of hours worked. M1 requires an agreed model; M2 requires an end-to-end pass; M3 requires a reproducible handover. Allocation by student is deliberately outside this shared report.")
table(["Task or milestone","W1","W2","W3"],[("Review baseline; compare products","Work","",""),("M1: requirements and model","Gate","",""),("Prepare isolated DB and complete workflow","Start","Work",""),("Run browser/SQL tests; fix defects","","Work",""),("M2: acceptance pass","","Gate",""),("Capture evidence, write and review manual","","Start","Work"),("M3: reproducible handover","","","Gate")],[9,2.3,2.3,2.3])
head("Risk register")
table(["Risk / likelihood","Impact","Prevention or response"],[
("Wrong DB / medium","Demo records enter a live system.","Use loopback, a distinct port and schema, and generated local credentials."),
("Incorrect client / medium","An invoice charges the wrong organisation.","Filter the form, validate the API and block changing the client after billing."),
("Role leakage / medium","Viewer changes a register or reads finance.","Hide controls and test authorisation at the endpoint, not just the page."),
("Decimal drift / medium","Export and ledger disagree.","Use DECIMAL(12,2), format two places and parse the actual download."),
("Port or file lock / medium","Demo fails to start or rebuild.","Stop only the course services; leave default MySQL port 3306 untouched."),
("Demo credentials exposed / high if published","Unauthorised access to live data.","Use the seed offline only; rotate any disclosed live credentials.")],[4,4.7,7.3])
page("1. FORMULATING THE TASK",1)
head("1.1. Analysis of similar systems")
p("The comparison concerns one practical question: how easily can the lecturer follow a single job from asset allocation to a verifiable invoice? It is a comparison of documented workflows, not a price comparison or a claim that the products lack unlisted features.")
table(["Product and reference","Strength in this domain","Fit or trade-off for this project"],[
("Fleetio [3]","Interval-based reminders can lead to service entries or work orders and vehicle service history.","Good reference for preventative service. Its reminder workflow alone does not demonstrate a client-to-assignment billing rule."),
("Odoo Fleet [4]","A service record can identify vehicle, vendor, driver, date and cost.","Useful service model. Reproducing the broader vendor and driver setup is unnecessary for this demonstration."),
("ERPNext / Frappe HR [5, 6]","Vehicle logs and sales invoices support operational recording and customer billing in the Frappe ecosystem.","Rich accounting context; the reference workflow spans different application areas. FleetOps needs only a direct job link, not a general ledger.")],[3.6,6.1,6.3])
p("Design decision: retain a vehicle service register, require an identifiable client for each job, and offer finance a client-specific list of assignments. Do not introduce inventory, driver scheduling, telematics or accounting ledger integration to demonstrate these rules.")
head("1.2. Functional requirements")
table(["ID","Required behaviour","Acceptance evidence"],[
("F1","Operations registers a distinct asset and client.","T1: persisted rows."),
("F2","A job has one client and linked fleet assets.","T2: stored IDs and register."),
("F3","Service history identifies the serviced asset.","T3: service and code on one row."),
("F4","Finance saves an invoice and exports its linked job and total.","T4: SQL amount and parsed PDF."),
("F5","Reject a job from another client, including later reassignment after invoicing.","T5 and T5b: HTTP 400 / 409."),
("F6","Viewer reads operational records but cannot write or access finance.","T6: controls plus HTTP 403.")],[1.3,8.4,6.3])
page("1.3. Non-functional requirements")
table(["Quality","Acceptance criterion","Method and boundary"],[
("Reproducibility","A fresh local database can be migrated and seeded without a hosted service.","Two committed migrations; scripted MySQL setup; local secrets excluded from Git."),
("Integrity","Monetary values use fixed precision; the owning IDs survive reload.","Test total 125.40 + 26.33 = 151.73; independently join the physical records."),
("Confidentiality","Unauthorised operations return a refusal rather than data or success.","Authenticated viewer requests for writes, invoices and invoice PDF must return 403."),
("Usability","Operators can identify the saved asset and client from the registers without inspecting raw IDs.","Observe the browser rows, the linked job and printable invoice."),
("Maintainability","A teammate can repeat the workflow with new fictional identifiers.","Pinned project lockfile and Python test dependencies, scripted browser acceptance and runbook.")],[3.2,6.3,6.5])
head("What changed on this branch")
p("At baseline 7fd6554, the repository already contained its pages, role policies, twelve Prisma models, two migrations, seed fixtures, invoice calculation and PDF endpoint. None of those modules is presented as newly developed here.")
p("This branch adds an isolated local database launcher, explicit environment loading for the Prisma CLI, type-check and database setup commands, a browser-to-SQL test, screenshot/PDF evidence, this report and reproduction instructions. It removes the prefilled sign-in credentials, fixes two-decimal PDF presentation and prevents switching the client of a billed assignment.")
p("The risk register and test plan cover one installation on Windows and one local Chrome browser. Performance under load, a production recovery procedure, mobile-device acceptance and exhaustive regression of revenues/salaries remain outside the observed results.")
page("2. TASK ANALYSIS",1)
head("2.1. Use case diagram and descriptions")
pic(fig/"usecases.png","Figure 1. Actors and the five course use cases. Operational visibility is broader than write permission.",height=3.0)
table(["Use case / actor","Precondition and main action","Postcondition / alternate"],[
("Register master data / operations","Authenticated; select existing category, enter unique asset code and client code.","Asset and client available; duplicate identifiers must be corrected."),
("Dispatch / operations","Client and asset exist; enter dates, select client and add asset to job.","Job and assignment-asset link persist; invalid references or date range rejected."),
("Record service / operations","Asset exists; choose asset, service type and dates.","Service row identifies the asset; missing required details rejected."),
("Invoice and export / finance","Existing customer job; enter issue and due dates, amounts and assignment.","Invoice and PDF show customer and total; mismatched job rejected."),
("Inspect register / viewer","Authenticated read-only session; open Assets and find code.","Record visible; edit actions absent, direct writes refused.")],[3.2,6.3,6.5])
page("2.2. Activity diagrams")
pic(fig/"dispatch.png","Figure 2. Dispatch. A successful write creates the job and its asset links together; rejected input returns to the editor.",height=2.85)
pic(fig/"service.png","Figure 3. Maintenance. The asset ID, not text in a notes field, identifies which history receives the record.",height=2.85)
page("Billing and ownership")
pic(fig/"billing.png","Figure 4. Invoice and export. The PDF is produced from the saved invoice, not from the unsaved form.",height=3.65)
p("The form narrows the available jobs when the selected client changes. This improves the normal workflow but does not enforce the rule by itself: the API verifies the IDs again before writing. A separate update condition prevents moving a billed assignment to a different customer. Editing other fields for the same client is not prohibited by that condition.")
head("Decision evidence")
p("The acceptance test submits an otherwise valid invoice for Client A containing a real assignment belonging to another client. It checks both the HTTP 400 and the absence of the rejected invoice number. It also checks that the original client ID is unchanged after a rejected assignment update.")
page("2.3. Entity-relationship model")
pic(fig/"er.png","Figure 5. Logical entities. Each arrow runs from one parent to zero or many child records; a child has one parent except that AuditLog may have no user.",height=3.9)
p("Category classifies Asset; a vehicle accumulates MaintenanceRecord entries independently of assignments. Client owns each Assignment and Invoice. AssignmentAsset resolves asset reuse across jobs; InvoiceAssignment resolves the many-to-many link between billing and jobs. Ownership across the latter junction is an application rule, not a cross-table foreign key.")
p("Revenue belongs to an assignment. A User can be associated with audit events. SalaryRecord stores payroll by employee name and month rather than referencing a login identity. These independent records remain visible in the model without inventing relationships that do not exist.")
page("2.4. Layout of the user interface")
for fn,title,labels,items,cap in [
("m1.png","Dispatch workspace",["Client","Start (UTC)","Linked asset"],["Assignment register","Job | Customer | Vehicle","Harbour delivery | East Quay | FH-01","Status: planned"],"Figure 6. Dispatch mockup: editor and persistent register."),
("m2.png","Maintenance workspace",["Asset","Service type","Next due"],["Service history","Vehicle | Service | Next date","FH-01 | Brake inspection | 09 Jan","Select a vehicle before saving"],"Figure 7. Maintenance mockup: the asset code stays visible."),
("m3.png","Billing workspace",["Client","Linked job","Subtotal / tax"],["Invoice register","Number | Client | Total","INV-01 | East Quay | 151.73","Actions: Print  /  PDF"],"Figure 8. Billing mockup: the download belongs to a saved invoice.")]:
    mock(fn,title,labels,items)
    pic(fig/fn,cap,height=1.65)
p("The mockups describe the task structure, not the exact visual styling. Chapter 4 shows the implemented screens and the records created by the test.")
page("3. SOFTWARE IMPLEMENTATION",1)
head("3.1. System architecture")
pic(fig/"arch.png","Figure 9. Browser, Next.js entry points, persistence adapter and isolated MySQL server.",height=2.7)
p("A server-rendered page reads its session and supplies current records to a client editor. The editor sends JSON to a route handler; the handler checks the role and input before calling Prisma. After a successful mutation the register reloads. A PDF link requests a binary attachment, not HTML. On sign-in the browser receives an HTTP-only session cookie.")
head("3.2. System files")
table(["File or module","Responsibility"],[("app/*/page.tsx; *Client.tsx","Read permitted records; render the associated operational editor and register."),("app/api/assignments/route.ts","Create/update jobs and asset links; preserve billed ownership."),("app/api/invoices/route.ts; invoices/pdf/route.ts","Validate client and amounts, persist invoice, export a PDF."),("lib/auth.ts; lib/roles.ts; lib/db.ts","Session verification, reusable permissions and Prisma connection."),("prisma/schema.prisma; migrations/; seed.ts","Relational contract, versioned MySQL DDL and fictional baseline data."),("scripts/course-db.ps1; course/test_workflow.py","Provision disposable local DB and verify browser-to-database behaviour.")],[6.4,9.6])
page("3.3. Components and operations")
pic(fig/"classes.png","Figure 10. UML-style component operations. The application uses functions and Prisma objects, not a custom inheritance hierarchy.",height=1.9)
table(["Operation","Input","Output / failure"],[
("requireSession()","HTTP-only cookie in request context","Verified session or redirect to login."),
("canAccessFinancials(role)","Authenticated role name","Boolean used by invoice handlers and pages."),
("validateAssignmentInput(body)","Client, dates, rate, unique asset IDs","Validated values or error/status."),
("validateInvoiceInput(body, id?)","Client ID, dates, money strings and assignment IDs","Validated dates and Decimal amounts or explanatory error."),
("Invoice POST(request)","Authenticated request, validated invoice and link data","201 with saved invoice or 400 for mixed ownership."),
("PDF GET(request)","Authorised session and stored invoice ID","PDF attachment; 403 if unauthorised; 404 if missing.")],[5.3,4.8,5.9])
p("For an invoice, totalAmount is calculated on the server as subtotal.plus(taxAmount). The client cannot set the authoritative total by changing a displayed field. The PDF reads that committed number and formats all three amounts to two decimal places.")
page("3.4. Physical database model")
pic(fig/"physical-operations.png","Figure 11. Fleet and service tables. Arrows run from an FK to its referenced table. UQ = unique; ? = nullable.",height=3.35)
pic(fig/"physical-finance.png","Figure 12. Billing and revenues. Client and Assignment are repeated here to keep joins readable.",height=3.25)
page("Physical model: identity and constraints")
pic(fig/"physical-access.png","Figure 13. Users, audit records and the independent salary register.",width=5.1,height=2.7)
p("Physical keys named id are VARCHAR(191) primary keys; Prisma supplies CUID values. Strings shown as varchar are VARCHAR(191). Dates are DATETIME(3), monetary amounts DECIMAL(12,2); enum values follow schema.prisma. Both junctions enforce uniqueness on their pair of foreign keys. Migrations define the actual indexes and referential actions.")
head("Three example table dictionaries")
table(["Table","Field(s) / physical type","Meaning / constraint"],[
("Asset","assetCode, categoryId: VARCHAR(191)","Required; unique fleet code and FK to Category.id."),
("Asset","registrationNo: VARCHAR(191); deletedAt: DATETIME(3)","Optional unique registration; optional soft deletion time."),
("AssignmentAsset","assignmentId, assetId: VARCHAR(191)","Required FKs; pair unique; deleting either parent cascades."),
("AssignmentAsset","id: VARCHAR(191)","Primary key for one allocation."),
("Invoice","invoiceNo, clientId: VARCHAR(191)","Unique number; required customer FK."),
("Invoice","subtotal, taxAmount, totalAmount: DECIMAL(12,2)","Required amounts; tax defaults to zero. API calculates total."),
("Invoice","issueDate, dueDate: DATETIME(3); status: ENUM","Dates required; initial status DRAFT.")],[3.1,6.3,6.6])
page("4. INSTALLATION AND USER INSTRUCTIONS",1)
head("4.1. Dependencies")
p("Git and repository access; Node 24 and npm; MySQL Community Server 8.0 for Windows; Chrome. Acceptance automation also requires Python 3.12 plus the pinned packages in course/requirements-test.txt. Word is needed to edit this report, not to operate FleetOps. Network access is required for package installation and for the Google fonts fetched by next build.")
head("4.2. Tested hardware")
p("Windows 11 Home x64 laptop, AMD Ryzen AI 7 350, 16 logical processors and approximately 23 GiB of installed physical memory available to Windows. Node 24.14.0, Next.js 16.2.2, Prisma 7.6.0 and MySQL 8.0.45 were used. This is the observed environment, not a measured minimum specification.")
head("4.3. Deployment sequence")
p("In PowerShell clone the course branch. Start from a fresh checkout with no custom .env; do not use production settings. Run these commands in order:")
def code(lines):
    for line in lines:
        q=p(line); q.runs[0].font.name="Consolas";q.runs[0].font.size=Pt(9)
        q.paragraph_format.space_after=Pt(1)
code(["git clone --branch course/viko-fleetops-demo "+chr(96),"  https://github.com/amoez2005/Fleet-ops-system.git","cd Fleet-ops-system\\land-sea-system","Remove-Item Env:DATABASE_URL,Env:JWT_SECRET -ErrorAction SilentlyContinue","npm.cmd ci","powershell -ExecutionPolicy Bypass -File .\\scripts\\course-db.ps1","npm.cmd run db:setup","npm.cmd run lint","npm.cmd run typecheck","npm.cmd run build"])
p("The helper starts a separate server on 127.0.0.1:33417. It creates fleetops_course_test and stores a random application password and session secret in the ignored .env. The packaged demo accounts are local fixtures only.")
page("4.4. Launch and verify")
code(["$env:HOSTNAME='127.0.0.1'","$env:PORT='3417'","node --env-file=.env .next/standalone/server.js"])
p("Visit http://localhost:3417. Keep this terminal open. To run acceptance checks in another terminal in the same folder:")
code(["py -3.12 -m venv .course-local\\venv",".\\.course-local\\venv\\Scripts\\python.exe -m pip install -r course\\requirements-test.txt",".\\.course-local\\venv\\Scripts\\python.exe course\\test_workflow.py"])
p("The script uses three independent Chrome sessions and keeps a fresh set of fictional records on every run. Results print to the terminal; the new PDF and screenshots go in .course-local/evidence. For a database GUI, connect Workbench by Standard TCP/IP to 127.0.0.1, port 33417, schema fleetops_course_test, user fleet_course; use the local generated password privately.")
head("4.5. Removal and restart")
p("Stop the Node process with Ctrl+C before rebuilding on Windows. The following command stops only the course MySQL instance, retaining its data:")
code(["powershell -ExecutionPolicy Bypass -File .\\scripts\\course-db.ps1 -Stop"])
p("Restart using the same helper without -Stop and the launch commands above. To uninstall, stop both processes and remove only the disposable checkout after saving any evidence. The local database inside it will be lost; the existing Windows MySQL service is unaffected.")
head("4.6. Accounts for the walkthrough")
table(["Role","Fictional local login"],[("Operations","noah.mercer@landsea.local"),("Finance","leah.bennett@landsea.local"),("Read-only","mila.carter@landsea.local")],[5,11])
p("The local seed password for these three accounts is Demo12345!. Do not deploy the seed or these credentials on a public service.")
page("User manual: register and dispatch")
p("1. Sign in as operations. Under Assets, enter a new fleet code, select Truck, then Create Asset. Under Clients, enter a new client code and company name, then Create Client. Refresh to confirm the rows remain. Use a new code for every demonstration.")
pic(ev/"assets.png","Figure 14. Actual asset register after the course truck was created.",height=2.85)
p("2. Open Assignments, enter a job title and start time, choose that client and select the new truck under linked assets. Click Create Assignment. Look for the client and vehicle on the saved job row.")
pic(ev/"assignments.png","Figure 15. Actual dispatch register. The assignment binds a job to its customer and truck.",height=2.85)
page("User manual: maintenance and invoicing")
p("3. Open Maintenance, select the truck, enter Brake inspection, then set the last service and next due dates. Create the record and locate the truck code beside the service.")
pic(ev/"maintenance.png","Figure 16. Actual maintenance register following the save.",height=2.85)
p("4. Sign out and sign in as finance. Under Invoices choose the same client and assignment; set issue/due dates, 125.40 subtotal and 26.33 tax. Create the invoice. Scroll the register horizontally to PDF, click it and open the downloaded file.")
pic(ev/"invoices.png","Figure 17. Actual finance screen with the saved invoice. The unedited PNG is in course/evidence.",height=2.85)
page("User manual: controlled access")
p("5. Sign out of finance. Sign in as read-only and open Assets. Find the new truck: it is visible, but there is no editor or delete action. This account does not need the billing register to confirm that the asset exists.")
pic(ev/"viewer.png","Figure 18. Actual read-only view captured in a separate authenticated browser context.",height=3.4)
head("What to show the lecturer")
p("Open course/evidence/invoice.pdf or the file downloaded during the demonstration. For recorded run "+tag+", verify the invoice number INV-"+tag+", customer East Quay "+tag+", job Harbour delivery "+tag+" and total 151.73. The direct MySQL check follows the same links rather than relying on the visible invoice number alone.")
page("Acceptance test plan and observed results",1)
p("Method: create with the actual UI; read back persisted state after reload; try prohibited requests with the correct authenticated role; compare a downloaded document with an independent SQL result. Preconditions: seeded isolated database, built standalone server and Chrome. Each run uses unique fictional identifiers.")
table(["Case / requirement","Expected","Observed on run "+tag],[
("T1 / F1","Operations creates a client and asset.","201 on both POSTs; rows reloaded from operational lists."),
("T2 / F2","Job references the chosen client and asset.","GET by assignment ID returned exactly those IDs."),
("T3 / F3","Recorded service appears under correct asset.","Service row included the asset code; related asset ID matched."),
("T4 / F4","Invoice total = 151.73 and PDF identifies the job.","201; linked invoice read back. One PDF page contained the customer, job, 125.40, 26.33 and 151.73."),
("T5 / F5","Mixed-client invoice must not save.","400 ownership error; invalid number absent from invoice register."),
("T5b / F5","Billed job cannot move to another customer.","409; subsequent GET retained original client."),
("T6 / F6","Viewer can inspect; cannot mutate or read finance.","Row visible, mutation controls absent. POST/PUT/DELETE plus invoice list/PDF returned 403."),
("T7 / integrity","Independent SQL must agree with the UI.","Seven-table join returned precisely the expected client, truck, service and total.")],[3.1,5.3,7.6])
p("Installation checks: npm ci and Prisma generation succeeded. Both committed migrations applied to the empty course schema and the seed completed. ESLint, explicit route type generation plus tsc --noEmit, and next build plus standalone asset preparation all exited 0. The final workflow ran against the production build, not the development server.")
note("During verification a Windows readiness check initially timed out despite a working MySQL instance. The launcher now checks the actual loopback socket. A build attempted with the standalone server running encountered EBUSY; stopping that server before rebuilding resolved it.")
page("CONCLUSIONS AND PROPOSALS",1)
p("The three-product comparison led to a narrow scope: trace a customer job, the equipment used and its service record into a bill. The use cases, entity diagrams and ownership rules explain which information crosses the operations-to-finance boundary and which does not.")
p("Starting from the baseline application, the course branch now supports a clean installation and a tested browser workflow. Operations registered the master data and service; finance downloaded a readable invoice. A read-only session confirmed that viewing an asset does not grant write or financial access. The independent database query reproduced the result.")
p("The runbook, original-size screenshots, download and executable tests allow a teammate to demonstrate the same behaviour using different identifiers. These observations establish local acceptance, not readiness for a live fleet or compliance with legal invoice requirements.")
head("Recommendations")
p("1. Exercise competing updates and simultaneous invoice creation against MySQL; introduce database-level or transactional ownership guarantees if concurrency tests find races.")
p("2. Test the narrowest screens and keyboard-only operation with dispatch users, particularly horizontal scrolling of invoice actions.")
p("3. Before any real deployment, replace demo accounts, rotate exposed secrets, test backups and restoration, and agree currency, tax and invoice numbering policy with finance.")
head("Course versus graduation")
p("This is the shared Software Systems Engineering course project, not a graduation submission. The separate final-project guidelines [2] also describe the approved assignment and signatures, Lithuanian and English front matter/summaries, terminology and illustration lists, learning-outcome mapping, formal reviews, defence and archival submission. For group graduation projects they also specify individual theoretical contributions. Those formalities and individual attribution are not claimed here.")
page("LIST OF SOURCES OF INFORMATION",1)
for ref in [
"[1] Vilnius College. Software Systems Engineering project work template. Supplied course file: project_template (2).docx.",
"[2] Vilnius College. Methodological Guidelines for the Final Project of the Software Engineering Study Programme. Supplied graduation guidelines, 2023.",
"[3] Fleetio. Service Reminders Overview. https://help.fleetio.com/service-reminders-schedules/service-reminders-overview",
"[4] Odoo. Fleet: Services (18.0). https://www.odoo.com/documentation/18.0/applications/hr/fleet/service.html",
"[5] Frappe HR. Vehicle Log. https://docs.frappe.io/hr/vehicle-log",
"[6] ERPNext. Sales Invoice. https://docs.frappe.io/erpnext/sales-invoice",
"[7] FleetOps source, baseline 7fd6554 and course branch course/viko-fleetops-demo. https://github.com/amoez2005/Fleet-ops-system",
"[8] Project evidence. course/test_workflow.py; course/evidence/results.txt; course/evidence/invoice.pdf; prisma/schema.prisma; prisma/migrations/. Reproduce using course/README.md."]:
    p(ref)
d.save(course/"FleetOps_Course_Project.docx")
