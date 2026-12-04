
import asyncio
import json
import logging
from datetime import datetime

from bleak import BleakScanner, BleakClient


# -----------------------------------
# BLE DEVICE CONFIGURATION
# -----------------------------------

ESP32_NAME = "ESP32_BLE_Debugger"

CHARACTERISTIC_UUID = (
    "abcd1234-1234-1234-1234-123456789abc"
)

LOG_FILE = "ble_debugger.log"
JSON_LOG_FILE = "ble_events.jsonl"


# -----------------------------------
# LOGGING SETUP
# -----------------------------------

logger = logging.getLogger("BLE_Debugger")
logger.setLevel(logging.INFO)

logger.handlers.clear()

file_handler = logging.FileHandler(
    LOG_FILE,
    encoding="utf-8"
)

formatter = logging.Formatter(
    "%(asctime)s | %(levelname)s | %(message)s"
)

file_handler.setFormatter(formatter)
logger.addHandler(file_handler)


def log_event(event_name, details=None, level="INFO"):

    timestamp = datetime.now().isoformat(timespec="seconds")

    event_data = {
        "timestamp": timestamp,
        "event": event_name,
        "details": details or {}
    }

    # Save structured JSON event
    with open(
        JSON_LOG_FILE,
        "a",
        encoding="utf-8"
    ) as file:

        file.write(json.dumps(event_data) + "\n")

    # Save readable text log
    message = json.dumps(details or {})

    if level == "ERROR":
        logger.error(f"{event_name} | {message}")

    elif level == "WARNING":
        logger.warning(f"{event_name} | {message}")

    else:
        logger.info(f"{event_name} | {message}")

    print(f"[{timestamp}] {event_name}: {message}")


# -----------------------------------
# BLE DEVICE DISCOVERY
# -----------------------------------

async def discover_device():

    log_event(
        "SCAN_STARTED",
        {"device_name": ESP32_NAME}
    )

    try:

        device = await BleakScanner.find_device_by_name(
            ESP32_NAME,
            timeout=10
        )

        if device is None:

            log_event(
                "DEVICE_NOT_FOUND",
                {"device_name": ESP32_NAME},
                "WARNING"
            )

            return None

        log_event(
            "DEVICE_DISCOVERED",
            {
                "name": device.name,
                "address": device.address
            }
        )

        return device

    except Exception as error:

        log_event(
            "SCAN_ERROR",
            {"error": str(error)},
            "ERROR"
        )

        return None


# -----------------------------------
# CONNECTION AND GATT TESTING
# -----------------------------------

async def collect_ble_logs():

    print("\n======================================")
    print("       BLE LOG COLLECTOR")
    print("======================================")

    log_event("SESSION_STARTED")

    device = await discover_device()

    if device is None:

        log_event("SESSION_ENDED", {"result": "Device not found"})

        return

    disconnected_event = asyncio.Event()

    def disconnected_callback(client):

        log_event(
            "DEVICE_DISCONNECTED",
            {
                "device_name": ESP32_NAME,
                "address": device.address
            },
            "WARNING"
        )

        disconnected_event.set()

    try:

        log_event(
            "CONNECTION_ATTEMPT",
            {"address": device.address}
        )

        start_time = datetime.now()

        async with BleakClient(
            device,
            disconnected_callback=disconnected_callback,
            timeout=20
        ) as client:

            if not client.is_connected:

                log_event(
                    "CONNECTION_FAILED",
                    {"reason": "Client did not connect"},
                    "ERROR"
                )

                return

            connection_time = (
                datetime.now() - start_time
            ).total_seconds()

            log_event(
                "CONNECTION_SUCCESS",
                {
                    "device_name": ESP32_NAME,
                    "address": device.address,
                    "connection_time_seconds": round(
                        connection_time, 3
                    )
                }
            )

            # GATT service discovery
            try:

                services = list(client.services)

                log_event(
                    "GATT_DISCOVERY_SUCCESS",
                    {
                        "service_count": len(services)
                    }
                )

                for service in services:

                    log_event(
                        "GATT_SERVICE_FOUND",
                        {
                            "service_uuid": service.uuid
                        }
                    )

            except Exception as error:

                log_event(
                    "GATT_DISCOVERY_FAILED",
                    {"error": str(error)},
                    "ERROR"
                )

            # Read the ESP32 characteristic
            try:

                log_event(
                    "CHARACTERISTIC_READ_STARTED",
                    {"uuid": CHARACTERISTIC_UUID}
                )

                value = await client.read_gatt_char(
                    CHARACTERISTIC_UUID
                )

                decoded_value = value.decode(
                    "utf-8",
                    errors="replace"
                )

                log_event(
                    "CHARACTERISTIC_READ_SUCCESS",
                    {
                        "uuid": CHARACTERISTIC_UUID,
                        "value": decoded_value
                    }
                )

            except Exception as error:

                log_event(
                    "CHARACTERISTIC_READ_FAILED",
                    {
                        "uuid": CHARACTERISTIC_UUID,
                        "error": str(error)
                    },
                    "ERROR"
                )

            # Monitor for disconnection
            log_event(
                "DISCONNECTION_MONITOR_STARTED",
                {"monitor_seconds": 60}
            )

            print("\nSwitch OFF your ESP32 to test disconnection logging.")

            try:

                await asyncio.wait_for(
                    disconnected_event.wait(),
                    timeout=60
                )

            except asyncio.TimeoutError:

                log_event(
                    "MONITOR_TIMEOUT",
                    {"message": "No disconnection detected"},
                    "WARNING"
                )

        log_event("CONNECTION_SESSION_FINISHED")

    except Exception as error:

        log_event(
            "CONNECTION_ERROR",
            {"error": str(error)},
            "ERROR"
        )

    finally:

        log_event("SESSION_ENDED")


# -----------------------------------
# MAIN
# -----------------------------------

if __name__ == "__main__":

    try:

        asyncio.run(collect_ble_logs())

    except KeyboardInterrupt:

        log_event(
            "SESSION_INTERRUPTED",
            {"reason": "User stopped the program"},
            "WARNING"
        )

    print("\nLog collection finished.")

    print("Text log:", LOG_FILE)

    print("JSON log:", JSON_LOG_FILE)
