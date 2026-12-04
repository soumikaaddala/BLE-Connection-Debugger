
import asyncio
from bleak import BleakScanner


async def scan_devices():

    print("Starting BLE scan...")

    devices = await BleakScanner.discover(
        timeout=10,
        return_adv=True
    )

    print("\n========== DISCOVERED DEVICES ==========\n")

    for index, (address, result) in enumerate(
        devices.items(), start=1
    ):

        device, advertisement = result

        print(f"Device Number: {index}")
        print(f"Name: {device.name}")
        print(f"Address: {address}")
        print(f"RSSI: {advertisement.rssi} dBm")
        print("----------------------------------------")


if __name__ == "__main__":
    asyncio.run(scan_devices())
