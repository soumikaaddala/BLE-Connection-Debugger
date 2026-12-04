
import asyncio
from bleak import BleakScanner, BleakClient


ESP32_NAME = "ESP32_BLE_Debugger"


async def connect_to_esp32():

    print("\n====================================")
    print("       BLE CONNECTION MANAGER")
    print("====================================")

    # STEP 1: Discover ESP32

    print("\n[1] Searching for ESP32...")

    devices = await BleakScanner.discover(
        timeout=10,
        return_adv=True
    )

    esp32 = None

    for device, advertisement in devices.values():

        name = device.name or advertisement.local_name

        if name == ESP32_NAME:
            esp32 = device
            break

    if esp32 is None:
        print("ESP32 not found!")
        print("Check whether ESP32 is advertising.")
        return

    print("ESP32 discovered!")
    print("Device Name:", esp32.name)
    print("Address:", esp32.address)

    # STEP 2: Connect to ESP32

    print("\n[2] Connecting to ESP32...")

    try:

        async with BleakClient(
            esp32,
            timeout=20
        ) as client:

            if client.is_connected:

                print("Connection successful!")

                # STEP 3: Discover GATT services

                print("\n[3] Discovering GATT services...")

                services = client.services

                for service in services:

                    print("\nService UUID:", service.uuid)

                    # STEP 4: Discover characteristics

                    for characteristic in service.characteristics:

                        print(
                            "Characteristic UUID:",
                            characteristic.uuid
                        )

                        print(
                            "Properties:",
                            characteristic.properties
                        )

                        # STEP 5: Read characteristic

                        if "read" in characteristic.properties:

                            value = await client.read_gatt_char(
                                characteristic.uuid
                            )

                            print(
                                "Characteristic Value:",
                                value.decode(
                                    "utf-8",
                                    errors="replace"
                                )
                            )

                print("\nAll connection tests completed!")

            else:
                print("Connection failed!")

    except Exception as error:

        print("\nBLE Connection Error:", error)


if __name__ == "__main__":
    asyncio.run(connect_to_esp32())
