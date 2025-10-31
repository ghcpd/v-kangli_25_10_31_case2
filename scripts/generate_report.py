import xml.etree.ElementTree as ET
from pathlib import Path
from datetime import datetime

REPORTS_DIR = Path("reports")
JUNIT_XML = REPORTS_DIR / "junit.xml"
TEMPLATE = REPORTS_DIR / "template.md"
OUTPUT = REPORTS_DIR / "test_report.txt"

DEFAULT_TEMPLATE = """# Test Report\n\nDate: {{date}}\n\nSummary\n-------\n* Total: {{total}}\n* Passed: {{passed}}\n* Failed: {{failed}}\n* Skipped: {{skipped}}\n\nDetails\n-------\n{{details}}\n\n"""


def load_template():
    if TEMPLATE.exists():
        return TEMPLATE.read_text(encoding="utf-8")
    return DEFAULT_TEMPLATE


def parse():
    if not JUNIT_XML.exists():
        return []
    tree = ET.parse(JUNIT_XML)
    root = tree.getroot()
    cases = []
    for tc in root.iter("testcase"):
        name = tc.get("name")
        classname = tc.get("classname")
        status = "passed"
        detail = None
        failure = tc.find("failure")
        skipped = tc.find("skipped")
        error = tc.find("error")
        if failure is not None:
            status = "failed"
            detail = failure.get("message") or failure.text
        elif error is not None:
            status = "error"
            detail = error.get("message") or error.text
        elif skipped is not None:
            status = "skipped"
            detail = skipped.get("message") or skipped.text
        cases.append({
            "name": name,
            "classname": classname,
            "status": status,
            "detail": (detail or "").strip() if detail else ""
        })
    return cases


def render(cases):
    total = len(cases)
    passed = sum(1 for c in cases if c["status"] == "passed")
    failed = sum(1 for c in cases if c["status"] == "failed")
    skipped = sum(1 for c in cases if c["status"] == "skipped")
    tpl = load_template()
    lines = []
    for c in cases:
        line = f"- {c['classname']}.{c['name']}: {c['status']}"
        if c["detail"]:
            line += f" - {c['detail'][:120]}"
        lines.append(line)
    details = "\n".join(lines) if lines else "(no test cases found)"
    out = tpl
    out = out.replace("{{date}}", datetime.utcnow().isoformat() + "Z")
    out = out.replace("{{total}}", str(total))
    out = out.replace("{{passed}}", str(passed))
    out = out.replace("{{failed}}", str(failed))
    out = out.replace("{{skipped}}", str(skipped))
    out = out.replace("{{details}}", details)
    return out


def main():
    cases = parse()
    report = render(cases)
    OUTPUT.write_text(report, encoding="utf-8")
    print(f"Wrote report to {OUTPUT}")


if __name__ == "__main__":
    main()
