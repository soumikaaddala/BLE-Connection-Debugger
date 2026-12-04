# BLE Connection Debugger

**A Python-Based Bluetooth Low Energy Connection Debugging and Automated Failure Analysis Tool**

## Overview

BLE Connection Debugger is a Python-based desktop application designed to help developers test, monitor and troubleshoot Bluetooth Low Energy (BLE) communication.

The tool connects to BLE devices, performs connection and GATT testing, monitors unexpected disconnections, simulates communication failure conditions, collects debugging logs and analyzes recorded events to identify potential issues.

It also generates debugging reports containing detected failures, possible causes, severity levels and recommended troubleshooting steps.

An ESP32 development board is used as the BLE test peripheral during development.

## Problem Statement

During the development of BLE-enabled devices, developers may encounter problems such as:

- BLE devices not being discovered.
- Connection establishment failures.
- Unexpected disconnections.
- GATT service and characteristic access failures.
- Reconnection failures.
- Difficulties identifying the possible causes of communication problems.

Manually investigating these problems can take time.

This project aims to simplify BLE debugging by combining connection testing, failure simulation, event logging and automated failure analysis in one desktop application.

## Key Features

### 1. BLE Device Discovery
- Scans for nearby Bluetooth Low Energy devices.
- Retrieves device names and addresses.
- Displays received signal strength (RSSI) when available.

### 2. BLE Connection Management
- Establishes connections with BLE devices.
- Discovers available GATT services.
- Retrieves characteristics and their properties.
- Reads characteristic values.

### 3. Connection and Reconnection Testing
- Performs repeated connection tests.
- Measures connection duration and success rate.
- Detects unexpected disconnections.
- Attempts automatic reconnection when a device becomes available again.

### 4. BLE Failure Simulation
Provides controlled test scenarios, including:
- Device unavailable.
- Connection failure using an invalid address.
- GATT operation failure using an invalid characteristic UUID.
- Reconnection failure when the device is unavailable.

### 5. Bluetooth Log Collection
- Records BLE events and timestamps.
- Stores connection results and error details.
- Generates human-readable and structured event logs.

### 6. Automatic Failure Analysis
- Reads structured BLE event logs.
- Identifies predefined failure events.
- Assigns severity levels.
- Provides possible causes and troubleshooting recommendations.

### 7. PDF Report Generation
- Generates a PDF debugging report.
- Includes test summaries and detected failures.
- Displays severity levels, evidence and recommendations.

### 8. Desktop Dashboard
- Provides a graphical interface using Tkinter.
- Allows developers to launch individual testing and analysis modules.
- Provides access to generated reports and log files.

## Project Architecture

```text
                 BLE CONNECTION DEBUGGER
                           |
                    Desktop Dashboard
                           |
              +------------+------------+
              |                         |
        BLE Testing                Analysis
              |                         |
       Device Discovery          Log Collection
              |                         |
       Connection Manager       Event Log Files
              |                         |
       Connection Testing      Failure Analyzer
              |                         |
       Disconnection Detection  Diagnosis Results
              |                         |
       Automatic Reconnection   PDF Report
              |
       Failure Simulator
              |
             ESP32
```

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main application development |
| Bleak | Bluetooth Low Energy communication |
| ESP32 | BLE test peripheral |
| Arduino IDE | ESP32 firmware development |
| Asyncio | Asynchronous BLE operations |
| Tkinter | Desktop graphical interface |
| JSON | Structured event storage |
| Python Logging | Debugging log generation |
| ReportLab | PDF report generation |

## Hardware Requirements

- ESP32 development board with BLE support.
- USB data cable.
- Windows laptop or computer with Bluetooth support.

## Software Requirements

- Python 3.x
- Arduino IDE
- Visual Studio Code
- Git
- Bluetooth enabled on the computer.

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/soumikaaddala/BLE-Connection-Debugger.git
```

### 2. Navigate to the project directory

```bash
cd BLE-Connection-Debugger
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

### 4. Activate the virtual environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 5. Install dependencies

```bash
pip install bleak reportlab
```

Tkinter is included with standard Windows Python installations.

## ESP32 Configuration

The ESP32 is programmed using Arduino IDE.

The test firmware advertises the following BLE device:

| Parameter | Value |
|---|---|
| Device Name | ESP32_BLE_Debugger |
| Service UUID | 12345678-1234-1234-1234-123456789abc |
| Characteristic UUID | abcd1234-1234-1234-1234-123456789abc |
| Characteristic Property | Read |
| Characteristic Value | ESP32 BLE Test Device |

Upload the BLE firmware to the ESP32 before running the Python connection tests.

## Running the Application

Start the desktop dashboard:

```bash
python dashboard.py
```

The dashboard provides access to the following modules:

| File | Function |
|---|---|
| device_scanner.py | BLE device discovery |
| connection_manager.py | BLE connection and GATT discovery |
| connection_tester.py | Repeated connection testing |
| disconnection_tester.py | Disconnection detection |
| reconnection_tester.py | Automatic reconnection |
| failure_simulator.py | Controlled failure simulation |
| log_collector.py | BLE event logging |
| failure_analyzer.py | Automatic failure analysis |
| pdf_report_generator.py | PDF report generation |
| dashboard.py | Desktop dashboard |

Individual modules can also be executed directly using Python.

## Generated Output Files

| File | Description |
|---|---|
| ble_debugger.log | Human-readable debugging logs |
| ble_events.jsonl | Structured BLE event records |
| ble_analysis_report.json | Structured failure analysis results |
| ble_analysis_report.txt | Text-based analysis report |
| BLE_Debugging_Report.pdf | PDF debugging report |

These files are generated when their respective modules are executed.

## Current Implementation and Limitations

This is an initial prototype developed and tested using an ESP32 BLE peripheral.

- Failure analysis currently uses predefined diagnostic rules.
- Failure simulation uses controlled test conditions.
- Full integration of shared logging across every module is still a planned improvement.
- The current implementation focuses on BLE connection behaviour and GATT communication, rather than comprehensive Bluetooth protocol security testing.
- Diagnostic recommendations indicate possible causes and are not guaranteed root-cause identification.

## Future Enhancements

- Integrate a common logging system across all testing modules.
- Develop more advanced BLE failure detection.
- Add detailed connection stability metrics.
- Improve diagnostic accuracy using intelligent analysis techniques.
- Add interactive charts and testing history to the dashboard.
- Extend testing to additional BLE devices and embedded platforms.

## Project Objective

The objective of BLE Connection Debugger is to simplify Bluetooth Low Energy testing and troubleshooting by providing developers with a unified environment for connection testing, failure detection, debugging log collection and automated diagnostic reporting.

---

**Project:** BLE Connection Debugger  
**Development Language:** Python  
**Hardware Platform:** ESP32  
**Application Type:** Desktop Application
