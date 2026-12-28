import asyncio
import platform
import subprocess
from bleak import BleakScanner

# Replace with your keyring's static MAC address (or UUID on macOS)
KEYRING_ADDRESS = "B8:F4:A4:E5:69:73" 

# Keyrings have smaller antennas, so signals drop off faster. 
# -80 dBm is usually around 3-4 meters away.
RSSI_THRESHOLD = -80  

# Increase misses limit because keyrings broadcast slower to save battery
CONSECUTIVE_MISSES_LIMIT = 12  

def lock_screen():
    os_name = platform.system()
    print("Keyring out of range! Locking screen...")
    if os_name == "Windows":
        subprocess.run(["rundll32.exe", "user32.dll,LockWorkStation"])
    elif os_name == "Darwin": # macOS
        subprocess.run(["pmset", "displaysleepnow"])
    elif os_name == "Linux":
        subprocess.run(["loginctl", "lock-session"])

async def monitor_keyring():
    weak_count = 0
    print(f"Monitoring keyring {KEYRING_ADDRESS} (Threshold: {RSSI_THRESHOLD} dBm)...")

    while True:
        # Longer 3.5-second scan catches slow-broadcasting keyrings
        devices = await BleakScanner.discover(timeout=3.5, return_adv=True)
        
        keyring_found = False
        for address, (device, adv_data) in devices.items():
            if address.upper() == KEYRING_ADDRESS.upper():
                keyring_found = True
                rssi = adv_data.rssi
                print(f"Keyring detected | RSSI: {rssi} dBm")
                
                if rssi < RSSI_THRESHOLD:
                    weak_count += 1
                else:
                    weak_count = 0
                break

        if not keyring_found:
            print("Keyring signal missed.")
            weak_count += 1

        if weak_count >= CONSECUTIVE_MISSES_LIMIT:
            lock_screen()
            weak_count = 0
            # Wait 15 seconds after locking before scanning again
            await asyncio.sleep(15)

if __name__ == "__main__":
    try:
        asyncio.run(monitor_keyring())
    except KeyboardInterrupt:
        print("\nStopped monitoring.")