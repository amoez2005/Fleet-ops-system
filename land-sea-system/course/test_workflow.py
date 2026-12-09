"""Exercise the built app, not mocked handlers. Run from the application directory."""
import argparse
import re
import uuid
from decimal import Decimal
from pathlib import Path
from urllib.parse import urlsplit

import pymysql
from playwright.sync_api import expect, sync_playwright
from pypdf import PdfReader

BASE = "http://localhost:3417"
parser = argparse.ArgumentParser()
parser.add_argument("--evidence", type=Path, default=Path(".course-local/evidence"))
out = parser.parse_args().evidence
out.mkdir(parents=True, exist_ok=True)
db = urlsplit(next(line.split("=", 1)[1] for line in Path(".env").read_text().splitlines()
                   if line.startswith("DATABASE_URL=")))
if (db.hostname, db.port, db.path) != ("127.0.0.1", 33417, "/fleetops_course_test"):
    raise SystemExit("Use the disposable course database, not a live database.")
tag = uuid.uuid4().hex[:6].upper()
ac, cc, job = f"FH-{tag}", f"CL-{tag}", f"Harbour delivery {tag}"
company, service, number = f"East Quay {tag}", f"Brake inspection {tag}", f"INV-{tag}"


def login(browser, username):
    ctx = browser.new_context(base_url=BASE, viewport={"width": 1480, "height": 960}, timezone_id="UTC")
    page = ctx.new_page()
    page.goto("/login")
    page.get_by_label("Email").fill(username + "@landsea.local")
    page.get_by_label("Password").fill("Demo12345!")
    page.get_by_role("button", name="Sign In").click()
    expect(page).to_have_url(BASE + "/")
    return page


def create(page, resource, unique):
    with page.expect_response(lambda r: r.url.endswith("/api/" + resource) and r.request.method == "POST") as result:
        page.locator("form button[type=submit]").click()
    assert result.value.status == 201, (resource, result.value.status, result.value.text())
    row = page.get_by_role("row").filter(has_text=unique)
    expect(row).to_be_visible(timeout=15000)
    row.scroll_into_view_if_needed()
    page.screenshot(path=out / (resource + ".png"))
    key = {"assets": "assetCode", "clients": "clientCode", "maintenance": "serviceType",
           "assignments": "title", "invoices": "invoiceNo"}[resource]
    return next(record for record in listed(page, resource) if record[key] == unique)


def listed(page, resource):
    res = page.request.get("/api/" + resource)
    assert res.status == 200, resource
    return res.json()


with sync_playwright() as pw:
    browser = pw.chromium.launch(channel="chrome")
    op = login(browser, "noah.mercer")
    op.goto("/assets")
    op.get_by_placeholder("e.g. TR-002").fill(ac)
    op.locator("form select").first.select_option(label="Truck")
    op.get_by_placeholder("e.g. Volvo").fill("Volvo")
    asset = create(op, "assets", ac)
    op.goto("/clients")
    op.get_by_placeholder("e.g. CL-002").fill(cc)
    op.get_by_placeholder("e.g. XYZ Logistics Ltd.").fill(company)
    client = create(op, "clients", cc)
    print("PASS 1: Operations created the asset and client in the browser.", flush=True)

    op.goto("/assignments")
    op.get_by_placeholder("Optional assignment title").fill(job)
    op.locator("form select").first.select_option(client["id"])
    op.locator("input[type=datetime-local]").first.fill("2026-12-10T09:00")
    op.locator("form select").last.select_option(asset["id"])
    assignment = create(op, "assignments", job)
    saved = listed(op, "assignments?id=" + assignment["id"])
    assert saved["clientId"] == client["id"] and [a["assetId"] for a in saved["assets"]] == [asset["id"]]
    print("PASS 2: Saved job reloads with the correct client and asset.", flush=True)

    op.goto("/maintenance")
    op.locator("form select").first.select_option(asset["id"])
    op.get_by_placeholder("e.g. Oil Change").fill(service)
    op.locator("input[type=datetime-local]").first.fill("2026-12-09T10:00")
    op.locator("input[type=datetime-local]").nth(1).fill("2027-01-09T10:00")
    maintenance = create(op, "maintenance", service)
    assert listed(op, "maintenance?id=" + maintenance["id"])["asset"]["id"] == asset["id"]
    expect(op.get_by_role("row").filter(has_text=service)).to_contain_text(ac)
    print("PASS 3: Maintenance register displays the service against the new asset.", flush=True)

    fin = login(browser, "leah.bennett")
    fin.goto("/invoices")
    fin.locator("form select").first.select_option(client["id"])
    fin.locator("input[type=datetime-local]").first.fill("2026-12-10T12:00")
    fin.locator("input[type=datetime-local]").nth(1).fill("2027-01-10T12:00")
    fin.locator("form select").nth(1).select_option(assignment["id"])
    fin.get_by_placeholder("e.g. 100000").fill("125.40")
    fin.get_by_placeholder("e.g. 15000").fill("26.33")
    fin.get_by_placeholder("e.g. INV-2026-0002").fill(number)
    invoice = create(fin, "invoices", number)
    saved = listed(fin, "invoices?id=" + invoice["id"])
    assert saved["clientId"] == client["id"] and saved["assignments"][0]["assignmentId"] == assignment["id"]
    assert Decimal(saved["totalAmount"]) == Decimal("151.73")
    with fin.expect_download() as downloading:
        fin.get_by_role("row").filter(has_text=number).get_by_role("link", name="PDF", exact=True).click()
    downloading.value.save_as(out / "invoice.pdf")
    pages = PdfReader(out / "invoice.pdf").pages
    contents = " ".join(page.extract_text() for page in pages)
    assert all(value in contents for value in (number, company, job, "125.40", "151.73", "26.33")), contents
    print(f"PASS 4: Invoice {number}; total 151.73; downloaded PDF parsed ({len(pages)} page).", flush=True)

    other = next(a for a in listed(fin, "assignments") if a["clientId"] != client["id"])
    payload = dict(invoiceNo="BAD-" + tag, clientId=client["id"], assignmentIds=[other["id"]],
                   issueDate="2026-12-10", dueDate="2027-01-10", subtotal="125.40", taxAmount="26.33")
    reject = fin.request.post("/api/invoices", data=payload)
    assert reject.status == 400 and "belong" in reject.json()["error"]
    assert not any(i["invoiceNo"] == payload["invoiceNo"] for i in listed(fin, "invoices"))
    print("PASS 5: Cross-client invoice rejected (400); invalid invoice absent.", flush=True)
    change = op.request.put("/api/assignments?id=" + assignment["id"],
                            data=dict(clientId=other["clientId"], startDate="2026-12-10", assetIds=[asset["id"]]))
    assert change.status == 409 and listed(op, "assignments?id=" + assignment["id"])["clientId"] == client["id"]
    print("PASS 5b: Invoiced job cannot move to another client (409).", flush=True)

    viewer = login(browser, "mila.carter")
    viewer.goto("/assets")
    expect(viewer.get_by_role("row").filter(has_text=ac)).to_be_visible()
    expect(viewer.get_by_role("button", name=re.compile("Create Asset|Edit|Delete"))).to_have_count(0)
    viewer.screenshot(path=out / "viewer.png")
    for method in ("POST", "PUT", "DELETE"):
        assert viewer.request.fetch("/api/assets?id=" + asset["id"], method=method,
                                    data={"assetCode": "DENIED-" + tag}).status == 403
    assert viewer.request.get("/api/invoices").status == 403
    assert viewer.request.get("/api/invoices/pdf?id=" + invoice["id"]).status == 403
    assert listed(viewer, "assets?id=" + asset["id"])["assetCode"] == ac
    print("PASS 6: Viewer sees asset; no mutation controls; write and billing APIs deny access.", flush=True)
    browser.close()

with pymysql.connect(host=db.hostname, port=db.port, user=db.username, password=db.password,
                     database=db.path[1:]) as sql, sql.cursor() as cur:
    cur.execute("""SELECT c.clientCode,a.assetCode,m.serviceType,i.totalAmount
        FROM Invoice i JOIN Client c ON c.id=i.clientId
        JOIN InvoiceAssignment ia ON ia.invoiceId=i.id
        JOIN Assignment j ON j.id=ia.assignmentId AND j.clientId=c.id
        JOIN AssignmentAsset ja ON ja.assignmentId=j.id JOIN Asset a ON a.id=ja.assetId
        JOIN MaintenanceRecord m ON m.assetId=a.id WHERE i.invoiceNo=%s""", (number,))
    assert cur.fetchall() == ((cc, ac, service, Decimal("151.73")),)
print("PASS 7: Independent MySQL join confirms persisted workflow. Run ID:", tag)
