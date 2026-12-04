
import asyncio
import time
from datetime import datetime

from bleak import BleakScanner, BleakClient


ESP32_NAME = "ESP32_BLE_Debugger"
TEST_DURATION = 60


async def find_esp32():

    print("\nSearching for ESP32...")

    device = await BleakScanner.find_device_by_name(
        ESP32_NAME,
        timeout=10
    )

    return device


async def monitor_disconnection():

    print("\n======================================")
    print("    BLE DISCONNECTION DETECTOR")
    print("======================================")

    device = await find_esp32()

    if device is None:
        print("ESP32 not found!")
        return

    print("\nESP32 discovered!")
    print("Address:", device.address)

    # Event used to detect connection loss
    disconnected_event = asyncio.Event()

    # Store disconnection information
    disconnection_details = {
        "detected": False,
        "time": None
    }

    # Callback executed when BLE disconnects
    def disconnected_callback(client):

        if not disconnected_event.is_set():

            disconnection_details["detected"] = True

            disconnection_details["time"] = (
                datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            )

            print("\n!!! DISCONNECTION DETECTED !!!")

            print(
                "Timestamp:",
                disconnection_details["time"]
            )

            disconnected_event.set()

    try:

        print("\nConnecting to ESP32...")

        async with BleakClient(
            device,
            disconnected_callback=disconnected_callback,
            timeout=20
        ) as client:

            if not client.is_connected:

                print("Connection failed!")
                return

            print("\nConnection successful!")

            print("\nMonitoring BLE connection...")
            print("Switch OFF or unplug the ESP32 now.")

            start_time = time.perf_counter()

            try:

                await asyncio.wait_for(
                    disconnected_event.wait(),
                    timeout=TEST_DURATION
                )

            except asyncio.TimeoutError:

                print("\nMonitoring time completed.")

            elapsed = time.perf_counter() - start_time

            if disconnection_details["detected"]:

                print("\n========== TEST RESULT ==========")

                print("Status: UNEXPECTED DISCONNECTION")

                print(
                    "Disconnection time:",
                    disconnection_details["time"]
                )

                print(
                    f"Connected for: {elapsed:.2f} seconds"
                )

            else:

                print("\n========== TEST RESULT ==========")

                if client.is_connected:

                    print("Status: CONNECTION STABLE")
                    print("No disconnection detected.")

                else:

                    print(
                        "Status: DISCONNECTED - "
                        "EVENT NOT CAPTURED"
                    )

    except Exception as error:

        print("\nBLE testing error:", error)


if __name__ == "__main__":

    asyncio.run(monitor_disconnection())
