
import asyncio
import time

from bleak import BleakScanner, BleakClient


# Configuration
ESP32_NAME = "ESP32_BLE_Debugger"
TOTAL_TESTS = 5
CONNECTION_TIMEOUT = 20


# Find ESP32
async def find_esp32():

    print("Searching for ESP32...")

    device = await BleakScanner.find_device_by_name(
        ESP32_NAME,
        timeout=10
    )

    return device


# Run connection tests
async def run_connection_tests():

    print("\n======================================")
    print("       BLE CONNECTION TESTER")
    print("======================================")

    results = []

    connection_times = []

    for attempt in range(1, TOTAL_TESTS + 1):

        print(f"\nTest {attempt}/{TOTAL_TESTS}")

        # Discover ESP32
        device = await find_esp32()

        if device is None:

            print("ESP32 not found!")

            results.append(False)

            continue

        print("ESP32 discovered!")
        print("Address:", device.address)

        # Attempt connection
        start_time = time.perf_counter()

        try:

            async with BleakClient(
                device,
                timeout=CONNECTION_TIMEOUT
            ) as client:

                duration = time.perf_counter() - start_time

                if client.is_connected:

                    print("\nConnection: SUCCESS")

                    print(
                        f"Connection time: {duration:.2f} seconds"
                    )

                    connection_times.append(duration)

                    # Discover GATT services
                    print("\nDiscovering GATT services...")

                    services = client.services

                    service_count = sum(
                        1 for service in services
                    )

                    print(
                        "GATT services discovered:",
                        service_count
                    )

                    # Display services and characteristics
                    for service in services:

                        print("\nService UUID:", service.uuid)

                        for characteristic in service.characteristics:

                            print(
                                "Characteristic UUID:",
                                characteristic.uuid
                            )

                            print(
                                "Properties:",
                                characteristic.properties
                            )

                    results.append(True)

                else:

                    print("Connection: FAILED")

                    results.append(False)

        except Exception as error:

            print("\nConnection: FAILED")
            print("Error:", error)

            results.append(False)

        print("\nDisconnected from ESP32.")

        # Delay before next test
        if attempt < TOTAL_TESTS:
            await asyncio.sleep(2)

    # Generate summary
    successful = sum(results)

    failed = len(results) - successful

    success_rate = (
        successful / len(results)
    ) * 100

    print("\n======================================")
    print("          TEST SUMMARY")
    print("======================================")

    print("Total tests:", len(results))

    print("Successful:", successful)

    print("Failed:", failed)

    print(f"Success rate: {success_rate:.1f}%")

    if connection_times:

        average_time = (
            sum(connection_times) / len(connection_times)
        )

        print(
            f"Average connection time: {average_time:.2f} seconds"
        )

    if failed == 0:

        print("\nRESULT: All connection tests passed!")

    else:

        print("\nRESULT: Some connection tests failed.")


# Main execution
if __name__ == "__main__":

    asyncio.run(run_connection_tests())
