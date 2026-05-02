import sys
import os
import dbus
import signal
import configparser
import logging
import threading
from gi.repository import GLib
from dbus.mainloop.glib import DBusGMainLoop

sys.path.insert(1, os.path.join(os.path.dirname(__file__), 'ext', 'velib_python'))
sys.path.insert(1, '/opt/victronenergy/dbus-systemcalc-py/ext/velib_python')

from vedbus import VeDbusService
import ble_handler

logging.basicConfig(level=logging.INFO)

class DbusSkanbattService:
    def __init__(self, mac_address, dbus_id):
        self.mac = mac_address
        self._dbusservice = self._create_dbus_service(f'com.victronenergy.battery.skanbatt_{dbus_id}')

        self._dbusservice.add_path('/Mgmt/Connection', f'BLE {self.mac}')
        
        # Give them safe, wide Device Instances (e.g., 15 and 16) to avoid system conflicts
        self._dbusservice.add_path('/DeviceInstance', dbus_id + 15)
        self._dbusservice.add_path('/ProductId', 0xFFFF)
        self._dbusservice.add_path('/ProductName', f'Skanbatt {self.mac}')
        self._dbusservice.add_path('/CustomName', f'Skanbatt {self.mac}')
        
        # CRITICAL: This explicitly prevents Venus OS from hiding the second battery!
        self._dbusservice.add_path('/Serial', self.mac)
        self._dbusservice.add_path('/Connected', 1)

        self._dbusservice.add_path('/Dc/0/Voltage', 0, gettextcallback=self._gettext)
        self._dbusservice.add_path('/Dc/0/Current', 0, gettextcallback=self._gettext)
        self._dbusservice.add_path('/Dc/0/Power', 0, gettextcallback=self._gettext)
        self._dbusservice.add_path('/Dc/0/Temperature', 20.0, gettextcallback=self._gettext)

        self._dbusservice.add_path('/Soc', 0, gettextcallback=self._gettext)
        self._dbusservice.add_path('/Capacity', 0, gettextcallback=self._gettext)
        self._dbusservice.add_path('/InstalledCapacity', 200, gettextcallback=self._gettext)

        self._dbusservice.add_path('/System/MinCellVoltage', 0, gettextcallback=self._gettext)
        self._dbusservice.add_path('/System/MaxCellVoltage', 0, gettextcallback=self._gettext)

        self._dbusservice.register()

    def _create_dbus_service(self, service_name):
        return VeDbusService(service_name, bus=dbus.bus.BusConnection(os.environ.get('DBUS_SYSTEM_BUS_ADDRESS', "unix:path=/var/run/dbus/system_bus_socket")), register=False)

    def _gettext(self, path, value):
        if value is None: return "---"
        if 'Voltage' in path: return f"{value:.2f} V"
        if 'Current' in path: return f"{value:.2f} A"
        if 'Power' in path: return f"{value:.2f} W"
        if 'Temperature' in path: return f"{value:.1f} °C"
        if 'Soc' in path: return f"{value:.1f} %"
        return str(value)

    def apply_data(self, data):
        if not data: return False
        self._dbusservice['/Dc/0/Voltage'] = data.get('voltage', 0)
        self._dbusservice['/Dc/0/Current'] = data.get('current', 0)
        self._dbusservice['/Dc/0/Power'] = data.get('voltage', 0) * data.get('current', 0)
        self._dbusservice['/Dc/0/Temperature'] = data.get('temperature', 20.0)
        self._dbusservice['/Soc'] = data.get('soc', 0)
        self._dbusservice['/Capacity'] = data.get('capacity', 0)
        self._dbusservice['/InstalledCapacity'] = data.get('installed_capacity', 200)
        self._dbusservice['/System/MinCellVoltage'] = data.get('min_cell_voltage', 3.2)
        self._dbusservice['/System/MaxCellVoltage'] = data.get('max_cell_voltage', 3.3)
        return False

def ble_worker_loop(services):
    import asyncio
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    async def run_polling():
        while True:
            for i, svc in enumerate(services):
                if i > 0: await asyncio.sleep(5)
                try:
                    data = await ble_handler.read_bms_data(svc.mac)
                    if data: GLib.idle_add(svc.apply_data, data)
                except Exception: pass
            await asyncio.sleep(15)
    loop.run_until_complete(run_polling())

if __name__ == "__main__":
    config = configparser.ConfigParser()
    config.read(os.path.join(os.path.dirname(__file__), 'config.ini'))
    mac_list = [m.strip() for m in config.get('Bluetooth', 'MAC_ADDRESS', fallback='').split(',') if m.strip()]
    if not mac_list: sys.exit(1)

    DBusGMainLoop(set_as_default=True)
    services = [DbusSkanbattService(mac, i) for i, mac in enumerate(mac_list)]
    
    worker = threading.Thread(target=ble_worker_loop, args=(services,), daemon=True)
    worker.start()
    
    mainloop = GLib.MainLoop()
    signal.signal(signal.SIGTERM, lambda s,f: mainloop.quit())
    try: mainloop.run()
    except KeyboardInterrupt: pass
