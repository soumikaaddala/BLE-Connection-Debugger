
import asyncio
from datetime import datetime

from bleak import BleakScanner, BleakClient


ESP32_NAME = "ESP32_BLE_Debugger"

MAX_RETRIES = 20
RETRY_INTERVAL = 3
MONITOR_TIMEOUT = 120


def timestamp():
    return datetime.now().strftime("%H:%M:%S")


async def find_esp32():

    return await BleakScanner.find_device_by_name(
        ESP32_NAME,
        timeout=5
    )


async def automatic_reconnection():

    print("\n======================================")
    print("     BLE AUTOMATIC RECONNECTION")
    print("======================================")

    print("\nSearching for ESP32...")

    device = await find_esp32()

    if device is None:
        print("ESP32 not found!")
        return

    print("ESP32 discovered:", device.address)

    disconnected_event = asyncio.Event()

    # Callback for initial connection loss
    def disconnected_callback(client):

        print("\n[" + timestamp() + "] DISCONNECTION DETECTED")

        disconnected_event.set()

    try:

        print("\nConnecting to ESP32...")

        async with BleakClient(
            device,
            disconnected_callback=disconnected_callback,
            timeout=20
        ) as client:

            if not client.is_connected:
                print("Initial connection failed!")
                return

            print("Initial connection successful!")

            print("\nMonitoring connection...")
            print("Switch OFF your ESP32 now.")

            try:

                await asyncio.wait_for(
                    disconnected_event.wait(),
                    timeout=MONITOR_TIMEOUT
                )

            except asyncio.TimeoutError:

                print("Monitoring timeout: No disconnection detected.")
                return

        # Initial BLE connection has ended here

        print("\nStarting automatic reconnection...")
        print("Switch ON your ESP32 when ready.")

        # Retry connection
        for attempt in range(1, MAX_RETRIES + 1):

            print(
                f"\nRetry {attempt}/{MAX_RETRIES}"
            )

            print("Searching for ESP32...")

            device = await find_esp32()

            if device is None:

                print("ESP32 not available yet.")

            else:

                print("ESP32 found. Attempting connection...")

                try:

                    async with BleakClient(
                        device,
                        timeout=15
                    ) as client:

                        if client.is_connected:

                            print("\nRECONNECTION SUCCESSFUL!")

                            print("Device:", ESP32_NAME)

                            print("Address:", device.address)

                            print("Connection status: Connected")

                            print(
                                "\nAutomatic reconnection completed."
                            )

                            return

                except Exception as error:

                    print("Reconnection attempt failed:", error)

            await asyncio.sleep(RETRY_INTERVAL)

        print("\nRECONNECTION FAILED")

        print("Maximum retry attempts reached.")

    except Exception as error:

        print("\nBLE Error:", error)


if __name__ == "__main__":

    asyncio.run(automatic_reconnection())
