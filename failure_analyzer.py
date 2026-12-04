
import json
import os
from datetime import datetime


# -----------------------------------
# CONFIGURATION
# -----------------------------------

INPUT_FILE = "ble_events.jsonl"

JSON_REPORT = "ble_analysis_report.json"

TEXT_REPORT = "ble_analysis_report.txt"


# -----------------------------------
# FAILURE DIAGNOSIS RULES
# -----------------------------------

DIAGNOSIS_RULES = {

    "DEVICE_NOT_FOUND": {
        "failure": "BLE Device Not Found",
        "severity": "MEDIUM",
        "cause": (
            "The ESP32 was not discovered during the BLE scan. "
            "It may be switched off, out of range, or not advertising."
        ),
        "recommendation": (
            "Check ESP32 power, BLE advertising status, "
            "device name and Bluetooth availability."
        )
    },

    "SCAN_ERROR": {
        "failure": "BLE Scanning Error",
        "severity": "MEDIUM",
        "cause": (
            "The BLE scanning operation encountered an error."
        ),
        "recommendation": (
            "Check Bluetooth availability, scanning permissions "
            "and the error message in the log."
        )
    },

    "CONNECTION_FAILED": {
        "failure": "BLE Connection Failure",
        "severity": "HIGH",
        "cause": (
            "The application could not establish a BLE connection."
        ),
        "recommendation": (
            "Check device availability, connection parameters, "
            "signal strength and the detailed connection error."
        )
    },

    "CONNECTION_ERROR": {
        "failure": "BLE Connection Error",
        "severity": "HIGH",
        "cause": (
            "An exception occurred during the BLE connection session."
        ),
        "recommendation": (
            "Inspect the recorded exception and check whether "
            "the device disconnected or the connection was rejected."
        )
    },

    "GATT_DISCOVERY_FAILED": {
        "failure": "GATT Service Discovery Failure",
        "severity": "MEDIUM",
        "cause": (
            "The application could not discover the device's "
            "GATT services."
        ),
        "recommendation": (
            "Check whether the BLE connection is active and "
            "whether the peripheral exposes its GATT services."
        )
    },

    "CHARACTERISTIC_READ_FAILED": {
        "failure": "GATT Characteristic Read Failure",
        "severity": "MEDIUM",
        "cause": (
            "The application could not read the requested "
            "GATT characteristic."
        ),
        "recommendation": (
            "Verify the characteristic UUID, read property, "
            "permissions and device connection."
        )
    },

    "DEVICE_DISCONNECTED": {
        "failure": "Unexpected BLE Disconnection",
        "severity": "MEDIUM",
        "cause": (
            "The BLE connection was interrupted."
        ),
        "recommendation": (
            "Check device power, Bluetooth signal strength, "
            "connection stability and peripheral advertising."
        )
    },

    "RECONNECTION_FAILURE": {
        "failure": "Automatic Reconnection Failure",
        "severity": "HIGH",
        "cause": (
            "The application could not reconnect within "
            "the allowed retry attempts."
        ),
        "recommendation": (
            "Check whether the device is advertising again, "
            "increase the retry window if appropriate, "
            "and verify the reconnection procedure."
        )
    },

    "GATT_OPERATION_FAILURE": {
        "failure": "GATT Operation Failure",
        "severity": "MEDIUM",
        "cause": (
            "A requested GATT operation could not be completed."
        ),
        "recommendation": (
            "Check the service and characteristic UUIDs, "
            "supported operations and permissions."
        )
    }
}


# -----------------------------------
# READ LOG FILE
# -----------------------------------

def read_logs():

    events = []

    if not os.path.exists(INPUT_FILE):

        print("\nERROR: Log file not found!")

        print("Please run log_collector.py first.")

        return events

    with open(
        INPUT_FILE,
        "r",
        encoding="utf-8"
    ) as file:

        for line_number, line in enumerate(file, start=1):

            if not line.strip():
                continue

            try:

                event = json.loads(line)

                if not isinstance(event, dict):
                    raise ValueError("Event must be a JSON object")

                events.append(event)

            except (json.JSONDecodeError, ValueError) as error:

                print(
                    f"Skipping invalid log line {line_number}: {error}"
                )

    return events


# -----------------------------------
# ANALYZE EVENTS
# -----------------------------------

def analyze_events(events):

    findings = []

    for event in events:

        event_name = event.get("event", "UNKNOWN_EVENT")

        details = event.get("details", {})

        if not isinstance(details, dict):
            details = {}

        if event_name in DIAGNOSIS_RULES:

            rule = DIAGNOSIS_RULES[event_name]

            finding = {

                "timestamp": event.get(
                    "timestamp",
                    "Unknown"
                ),

                "event": event_name,

                "failure": rule["failure"],

                "severity": rule["severity"],

                "possible_cause": rule["cause"],

                "recommendation": rule["recommendation"],

                "evidence": details

            }

            findings.append(finding)

    return findings


# -----------------------------------
# GENERATE SUMMARY
# -----------------------------------

def generate_summary(events, findings):

    severity_counts = {
        "HIGH": 0,
        "MEDIUM": 0,
        "LOW": 0
    }

    for finding in findings:

        severity = finding["severity"]

        if severity in severity_counts:

            severity_counts[severity] += 1

    successful_connections = sum(
        1 for event in events
        if event.get("event") == "CONNECTION_SUCCESS"
    )

    failed_connections = sum(
        1 for event in events
        if event.get("event") in [
            "CONNECTION_FAILED",
            "CONNECTION_ERROR"
        ]
    )

    return {

        "analysis_time": datetime.now().isoformat(
            timespec="seconds"
        ),

        "total_events": len(events),

        "total_findings": len(findings),

        "successful_connections": successful_connections,

        "failed_connections": failed_connections,

        "severity_summary": severity_counts

    }


# -----------------------------------
# SAVE JSON REPORT
# -----------------------------------

def save_json_report(summary, findings):

    report = {

        "summary": summary,

        "findings": findings

    }

    with open(
        JSON_REPORT,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            report,
            file,
            indent=4
        )

    print("\nJSON report saved:", JSON_REPORT)


# -----------------------------------
# SAVE TEXT REPORT
# -----------------------------------

def save_text_report(summary, findings):

    with open(
        TEXT_REPORT,
        "w",
        encoding="utf-8"
    ) as file:

        file.write("BLE AUTOMATIC FAILURE ANALYSIS REPORT\n")

        file.write("=" * 45 + "\n\n")

        file.write(
            f"Analysis Time: {summary['analysis_time']}\n"
        )

        file.write(
            f"Total Events: {summary['total_events']}\n"
        )

        file.write(
            f"Total Findings: {summary['total_findings']}\n"
        )

        file.write(
            f"Successful Connections: "
            f"{summary['successful_connections']}\n"
        )

        file.write(
            f"Failed Connections: "
            f"{summary['failed_connections']}\n\n"
        )

        file.write("SEVERITY SUMMARY\n")

        file.write("-" * 30 + "\n")

        for severity, count in summary["severity_summary"].items():

            file.write(f"{severity}: {count}\n")

        file.write("\nDETECTED FAILURES\n")

        file.write("=" * 45 + "\n")

        if not findings:

            file.write(
                "\nNo recognized failures were found in the logs.\n"
            )

        for index, finding in enumerate(findings, start=1):

            file.write(f"\nFinding {index}\n")

            file.write("-" * 30 + "\n")

            file.write(
                f"Time: {finding['timestamp']}\n"
            )

            file.write(
                f"Failure: {finding['failure']}\n"
            )

            file.write(
                f"Severity: {finding['severity']}\n"
            )

            file.write(
                f"Possible Cause: {finding['possible_cause']}\n"
            )

            file.write(
                f"Recommendation: {finding['recommendation']}\n"
            )

            file.write(
                f"Evidence: {json.dumps(finding['evidence'])}\n"
            )

    print("Text report saved:", TEXT_REPORT)


# -----------------------------------
# DISPLAY RESULTS
# -----------------------------------

def display_results(summary, findings):

    print("\n======================================")

    print("     BLE FAILURE ANALYSIS RESULTS")

    print("======================================")

    print("\nTotal events:", summary["total_events"])

    print("Total findings:", summary["total_findings"])

    print(
        "Successful connections:",
        summary["successful_connections"]
    )

    print(
        "Failed connections:",
        summary["failed_connections"]
    )

    print("\nSeverity Summary:")

    for severity, count in summary["severity_summary"].items():

        print(f"{severity}: {count}")

    if not findings:

        print("\nNo recognized failures detected.")

    for index, finding in enumerate(findings, start=1):

        print(f"\n--- Finding {index} ---")

        print("Failure:", finding["failure"])

        print("Severity:", finding["severity"])

        print("Possible cause:", finding["possible_cause"])

        print("Recommendation:", finding["recommendation"])

        print("Evidence:", finding["evidence"])


# -----------------------------------
# MAIN PROGRAM
# -----------------------------------

def main():

    print("\n======================================")

    print("     BLE AUTOMATIC FAILURE ANALYZER")

    print("======================================")

    print("\nReading BLE event logs...")

    events = read_logs()

    if not events:

        print("\nNo valid events available for analysis.")

        return

    print("Events loaded:", len(events))

    print("\nAnalyzing events...")

    findings = analyze_events(events)

    summary = generate_summary(
        events,
        findings
    )

    display_results(
        summary,
        findings
    )

    save_json_report(
        summary,
        findings
    )

    save_text_report(
        summary,
        findings
    )

    print("\nAnalysis completed successfully!")


if __name__ == "__main__":

    main()

