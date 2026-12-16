import json
from urllib.parse import urlsplit

with open("zap-reports/zap-report.json") as file:
    report = json.load(file)

if not report["site"]:
    raise RuntimeError("No scanned sites found in ZAP report")

blocking_findings = []

for site in report["site"]:
    for alert in site["alerts"]:
        name = alert["name"]
        risk = int(alert["riskcode"])
        instances = alert["instances"]

        # Scoped, manually reviewed false-positive exception
        if (
            alert["pluginid"] == "43"
            and instances
            and all(
                urlsplit(instance["uri"]).path == "/greet"
                and instance["param"] == "name"
                and instance["method"] == "GET"
                for instance in instances
            )
        ):
            print(f"ACCEPTED FALSE POSITIVE: {name}")
            continue

        # Block medium and high severity findings
        if risk >= 2:
            blocking_findings.append(name)
            print(f"BLOCKING: {name}")
        else:
            print(f"NON-BLOCKING: {name}")

if blocking_findings:
    print("Security quality gate failed.")
    raise SystemExit(1)

print("Security quality gate passed.")