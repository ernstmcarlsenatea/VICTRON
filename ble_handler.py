import asyncio
from bleak import BleakClient, BleakScanner

READ_UUID = "0000ffe4-0000-1000-8000-00805f9b34fb"
WRITE_UUID = "f000ffc2-0451-4000-b000-000000000000"
WAKE_UP = [0xDD, 0xA5, 0x00, 0x00, 0xFF, 0xFF, 0x77]
BASIC_INFO = [0xDD, 0xA5, 0x03, 0x00, 0xFF, 0xFD, 0x77]

async def read_bms_data(mac_address):
    try:
        device = await BleakScanner.find_device_by_address(mac_address, timeout=12.0)
        if not device: return None
        async with BleakClient(device, timeout=15.0) as client:
            incoming_ascii = ""
            def notify_handler(sender, data):
                nonlocal incoming_ascii
                incoming_ascii += data.decode('ascii', errors='ignore').replace('\x00', '')
            await client.start_notify(READ_UUID, notify_handler)
            await client.write_gatt_char(WRITE_UUID, bytearray(WAKE_UP), response=False)
            await asyncio.sleep(0.5)
            await client.write_gatt_char(WRITE_UUID, bytearray(BASIC_INFO), response=False)
            await asyncio.sleep(2.0)
            await client.stop_notify(READ_UUID)
            if incoming_ascii: return parse_ascii_bms(incoming_ascii)
            return None
    except Exception: return None

def parse_ascii_bms(raw_text):
    chunks = raw_text.split("^")
    valid_chunk = next((c for c in reversed(chunks) if len(c) >= 56), "")
    if not valid_chunk: return None
    try:
        valid_chunk = ''.join(c for c in valid_chunk if c.upper() in '0123456789ABCDEF')
        raw_bytes = bytes.fromhex(valid_chunk)
        data = {}
        
        data['voltage'] = int.from_bytes(raw_bytes[0:4], 'little', signed=False) / 1000.0
        data['current'] = int.from_bytes(raw_bytes[4:8], 'little', signed=True) / 100.0
        data['soc'] = int.from_bytes(raw_bytes[14:16], 'little', signed=False)
        data['temperature'] = (int.from_bytes(raw_bytes[16:18], 'little', signed=False) - 2731) / 10.0
        
        # User explicitly requested 200Ah base capacity
        data['installed_capacity'] = 200.0
        data['capacity'] = 200.0 * (data['soc'] / 100.0)
        
        cells = []
        if len(raw_bytes) >= 28:
            for i in range(4):
                offset = 20 + (i * 2)
                cv = int.from_bytes(raw_bytes[offset:offset+2], 'little', signed=False) / 1000.0
                if cv > 0.5: cells.append(cv)
        if cells:
            data['min_cell_voltage'] = min(cells)
            data['max_cell_voltage'] = max(cells)
            
        return data
    except Exception: return None
