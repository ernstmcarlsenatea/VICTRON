#!/bin/bash
echo "========================================="
echo " Uninstalling Skanbatt BLE Driver"
echo "========================================="

SERVICE_NAME="dbus-skanbatt-ble"

# Remove service symlink to stop it
echo "Stopping service..."
rm -f /service/$SERVICE_NAME
sleep 1

# Kill lingering processes
killall -9 main.py 2>/dev/null

# Remove service directory entirely
echo "Removing service directory..."
rm -rf /opt/victronenergy/service/$SERVICE_NAME

# Keep config file as a backup, but remove driver files
echo "Removing application files (keeping config.ini backup in /data/etc/skanbatt_ble.bak)..."
cp /data/etc/skanbatt_ble/config.ini /data/etc/skanbatt_ble.bak 2>/dev/null
rm -rf /data/etc/skanbatt_ble

echo "========================================="
echo " Uninstall complete."
echo "========================================="