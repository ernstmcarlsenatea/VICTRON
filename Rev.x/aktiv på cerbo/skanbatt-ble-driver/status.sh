#!/bin/bash
echo "========================================="
echo " Skanbatt BLE Driver Status"
echo "========================================="

SERVICE_NAME="dbus-skanbatt-ble"

if [ -h /service/$SERVICE_NAME ]; then
    echo "Service State:"
    svstat /service/$SERVICE_NAME
    echo "-----------------------------------------"
    echo "Recent Logs (last 15 lines):"
    tail -n 15 /var/log/$SERVICE_NAME/current | tai64nlocal
    echo "========================================="
else
    echo "Service is NOT installed (no symlink found in /service/)."
fi
