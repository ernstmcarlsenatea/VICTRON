#!/bin/bash
echo "========================================="
echo " Restarting Skanbatt BLE Driver"
echo "========================================="

SERVICE_NAME="dbus-skanbatt-ble"

if [ -h /service/$SERVICE_NAME ]; then
    svc -t /service/$SERVICE_NAME
    echo "Restart command sent. View status with ./status.sh"
else
    echo "Service is not installed or running. Run ./install.sh first."
fi
