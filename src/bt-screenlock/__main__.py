import asyncio
import platform
import subprocess
from bleak import BleakScanner

# Replace with your phone/watch Bluetooth MAC address (or UUID on macOS)
TARGET_DEVICE = "B8:F4:A4:E5:69:73" 

# Signal threshold in dBm (e.g., -75 is roughly 3-5 meters away depending on walls)
RSSI_THRESHOLD = -75  

# How many consecutive weak readings before locking (prevents false triggers)
CONSECUTIVE_MISSES_LIMIT = 3  

def lock_screen():
    os_name = platform.system()
    print("Signal weak! Locking screen...")
    if os_name == "Windows":
        subprocess.run(["rundll32.exe", "user32.dll,LockWorkStation"])
    elif os_name == "Darwin":  # macOS
        subprocess.run(["pmset", "displaysleepnow"])
    elif os_name == "Linux":
        subprocess.run(["loginctl", "lock-session"])

async def monitor_bluetooth():
    weak_count = 0
    print(f"Monitoring {TARGET_DEVICE} (Threshold: {RSSI_THRESHOLD} dBm)...")

    while True:
        # Scan for 2 seconds
        devices = await BleakScanner.discover(timeout=2.0, return_adv=True)
        
        target_found = False
        for address, (device, adv_data) in devices.items():
            if address.upper() == TARGET_DEVICE.upper():
                target_found = True
                rssi = adv_data.rssi
                print(f"Device found | RSSI: {rssi} dBm")
                
                if rssi < RSSI_THRESHOLD:
                    weak_count += 1
                else:
                    weak_count = 0
                break

        # Also count as a miss if the device isn't seen at all during the scan
        if not target_found:
            print("Device not detected in scan.")
            weak_count += 1

        if weak_count >= CONSECUTIVE_MISSES_LIMIT:
            lock_screen()
            weak_count = 0  # Reset after locking
            await asyncio.sleep(10)  # Pause briefly so it doesn't spam lock commands

        await asyncio.sleep(1)

if __name__ == "__main__":
    try:
        asyncio.run(monitor_bluetooth())
    except KeyboardInterrupt:
        print("\nStopped monitoring.")