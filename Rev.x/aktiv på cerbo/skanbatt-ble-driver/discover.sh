#!/bin/bash
echo "========================================="
echo " Bluetooth Discovery Tool for Skanbatt   "
echo "========================================="
echo "Scanning for Bluetooth devices for 15 seconds..."
echo "Look for devices named 'Skanbatt', 'JBD-xxx' or similar."
echo ""
echo "Starting scan..."

# Start scanning in the background
bluetoothctl scan on &
SCAN_PID=$!

# Wait for 15 seconds to gather devices
sleep 15

# Kill the scan process
kill -9 $SCAN_PID > /dev/null 2>&1
bluetoothctl scan off > /dev/null 2>&1

echo ""
echo "========================================="
echo " Discovered Devices: "
echo "========================================="
bluetoothctl devices
echo "========================================="
echo ""
echo "Find your battery in the list above."
echo "Copy the MAC address (format XX:XX:XX:XX:XX:XX)."
echo "Then, open the config.ini file and paste it there:"
echo ""
echo "  nano config.ini"
echo ""
echo "After configuring, run ./install.sh (or restart the service if already installed)"