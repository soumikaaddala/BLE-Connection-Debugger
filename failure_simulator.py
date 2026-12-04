
import asyncio
from datetime import datetime

from bleak import BleakScanner, BleakClient


ESP32_NAME = "ESP32_BLE_Debugger"

# A UUID that does not exist in our ESP32 firmware
INVALID_UUID = "aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee"


def log(message):

    timestamp = datetime.now().strftime("%H:%M:%S")

    print(f"[{timestamp}] {message}")


async def find_device(name, timeout=5):

    return await BleakScanner.find_device_by_name(
        name,
        timeout=timeout
    )


# TEST 1: Device unavailable
async def test_device_unavailable():

    print("\n--- TEST 1: DEVICE UNAVAILABLE ---")

    log("Searching for a deliberately unavailable device...")

    device = await find_device(
        "BLE_DEVICE_NOT_AVAILABLE",
        timeout=5
    )

    if device is None:

        log("FAILURE DETECTED: Device not found.")

        log("Diagnosis: Device is unavailable or not advertising.")

    else:

        log("Unexpectedly discovered the test device.")


# TEST 2: Connection failure
async def test_connection_failure():

    print("\n--- TEST 2: CONNECTION FAILURE ---")

    log("Searching for ESP32...")

    device = await find_device(ESP32_NAME)

    if device is None:

        log("FAILURE DETECTED: ESP32 not found.")

        return

    log("ESP32 discovered.")

    # Use a deliberately invalid BLE address for a connection attempt.
    invalid_address = "00:00:00:00:00:00"

    log("Attempting connection to an invalid address...")

    try:

        async with BleakClient(
            invalid_address,
            timeout=8
        ) as client:

            log("Unexpected connection success.")

    except Exception as error:

        log("CONNECTION FAILURE DETECTED")

        log(f"Error: {error}")

        log("Diagnosis: Connection could not be established.")


# TEST 3: GATT operation failure
async def test_gatt_failure():

    print("\n--- TEST 3: GATT OPERATION FAILURE ---")

    device = await find_device(ESP32_NAME)

    if device is None:

        log("ESP32 not found.")

        return

    try:

        async with BleakClient(
            device,
            timeout=20
        ) as client:

            if not client.is_connected:

                log("Connection failed.")

                return

            log("ESP32 connected successfully.")

            log("Trying to read an invalid characteristic...")

            try:

                value = await client.read_gatt_char(
                    INVALID_UUID
                )

                log(f"Unexpected response: {value}")

            except Exception as error:

                log("GATT OPERATION FAILURE DETECTED")

                log(f"Error: {error}")

                log("Diagnosis: Requested characteristic is unavailable.")

    except Exception as error:

        log(f"BLE connection error: {error}")


# TEST 4: Reconnection failure
async def test_reconnection_failure():

    print("\n--- TEST 4: RECONNECTION FAILURE ---")

    log("Checking ESP32 availability...")

    device = await find_device(ESP32_NAME)

    if device is not None:

        log("ESP32 is currently advertising.")

        log("Switch OFF your ESP32 now.")

        input("Press Enter after switching OFF the ESP32...")

    else:

        log("ESP32 is already unavailable.")

    max_retries = 5

    for attempt in range(1, max_retries + 1):

        log(f"Reconnection attempt {attempt}/{max_retries}")

        device = await find_device(
            ESP32_NAME,
            timeout=3
        )

        if device is None:

            log("Device unavailable.")

        else:

            try:

                async with BleakClient(
                    device,
                    timeout=10
                ) as client:

                    if client.is_connected:

                        log("Reconnection successful!")

                        return

            except Exception as error:

                log(f"Connection error: {error}")

        await asyncio.sleep(2)

    log("RECONNECTION FAILURE DETECTED")

    log("Diagnosis: Maximum retry attempts reached.")


# Main menu
async def main():

    while True:

        print("\n======================================")
        print("       BLE FAILURE SIMULATOR")
        print("======================================")

        print("1. Device unavailable test")
        print("2. Connection failure test")
        print("3. GATT operation failure test")
        print("4. Reconnection failure test")
        print("5. Exit")

        choice = input("\nSelect a test: ").strip()

        if choice == "1":

            await test_device_unavailable()

        elif choice == "2":

            await test_connection_failure()

        elif choice == "3":

            await test_gatt_failure()

        elif choice == "4":

            await test_reconnection_failure()

        elif choice == "5":

            print("Exiting simulator.")

            break

        else:

            print("Invalid selection.")

        input("\nPress Enter to return to menu...")


if __name__ == "__main__":

    asyncio.run(main())
