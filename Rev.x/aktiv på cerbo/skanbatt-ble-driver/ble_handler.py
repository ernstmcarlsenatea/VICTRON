import asyncio
import logging
from bleak import BleakClient

# UUIDs for JBD BMS
READ_UUID = "0000ff01-0000-1000-8000-00805f9b34fb"
WRITE_UUID = "0000ff02-0000-1000-8000-00805f9b34fb"
BASIC_INFO_CMD = [0xDD, 0xA5, 0x03, 0x00, 0xFF, 0xFD, 0x77]
CELL_INFO_CMD = [0xDD, 0xA5, 0x04, 0x00, 0xFF, 0xFC, 0x77]

# Global cache to store data per MAC address
DATA_CACHE = {}

async def read_bms_data(mac_address):
    """
    Connects to the BMS and reads basic and cell info.
    """
    try:
        async with BleakClient(mac_address) as client:
            if not client.is_connected:
                logging.error(f"Failed to connect to {mac_address}")
                return None

            # Subscribe to notifications
            await client.start_notify(READ_UUID, notification_handler)

            # Request basic info
            await client.write_gatt_char(WRITE_UUID, bytearray(BASIC_INFO_CMD))
            await asyncio.sleep(1)  # Wait for notification

            # Request cell info
            await client.write_gatt_char(WRITE_UUID, bytearray(CELL_INFO_CMD))
            await asyncio.sleep(1) # Wait for notification
            
            await client.stop_notify(READ_UUID)

            return parse_bms_data(mac_address)

    except Exception as e:
        logging.error(f"Error reading BMS data from {mac_address}: {e}")
        return None

def notification_handler(sender, data):
    """
    Handles incoming BLE notifications and stores data in cache.
    """
    mac = sender.address
    if mac not in DATA_CACHE:
        DATA_CACHE[mac] = {}
    
    if data[0] == 0xDD and data[1] == 0x03 and len(data) >= 30:
        DATA_CACHE[mac]['basic_info'] = data
    elif data[0] == 0xDD and data[1] == 0x04 and len(data) > 5:
        DATA_CACHE[mac]['cell_info'] = data

def parse_bms_data(mac_address):
    """
    Parses the raw data from the BMS.
    """
    raw_data = DATA_CACHE.get(mac_address, {})
    basic_info = raw_data.get('basic_info')
    cell_info = raw_data.get('cell_info')

    if not basic_info:
        return None

    # Parsing logic based on JBD protocol
    data = {}
    data['voltage'] = int.from_bytes(basic_info[2:4], 'big') / 100.0
    data['current'] = int.from_bytes(basic_info[4:6], 'big', signed=True) / 100.0
    data['soc'] = int.from_bytes(basic_info[23:25], 'big') / 10.0
    data['capacity'] = int.from_bytes(basic_info[6:8], 'big') / 100.0
    data['installed_capacity'] = int.from_bytes(basic_info[8:10], 'big') / 200.0
    data['temperature'] = (int.from_bytes(basic_info[27:29], 'big') - 2731) / 10.0
    
    # Dummy values for other fields for now
    data['time_to_go'] = 3600 # Placeholder
    data['max_charge_current'] = 50.0
    data['max_discharge_current'] = 100.0
    data['max_charge_voltage'] = 14.2
    data['allow_to_charge'] = 1
    data['allow_to_discharge'] = 1

    if cell_info:
        num_cells = cell_info[3]
        voltages = []
        for i in range(num_cells):
            voltage = int.from_bytes(cell_info[4 + i*2 : 6 + i*2], 'big') / 1000.0
            voltages.append(voltage)
        if voltages:
            data['min_cell_voltage'] = min(voltages)
            data['max_cell_voltage'] = max(voltages)
        else:
            data['min_cell_voltage'] = 0
            data['max_cell_voltage'] = 0
    else:
        data['min_cell_voltage'] = 0
        data['max_cell_voltage'] = 0

    return data

def get_latest_data(mac_address):
    """
    Reads from the Skanbatt via Bleak.
    This is now a synchronous wrapper for the async function.
    """
    loop = asyncio.get_event_loop()
    return loop.run_until_complete(read_bms_data(mac_address))
