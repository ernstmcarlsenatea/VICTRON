#!/bin/bash
# Skanbatt BLE Driver Installer for Victron Venus OS
# Connect via SSH to Cerbo GX and run this script

# Define installation paths
INSTALL_DIR="/data/etc/skanbatt_ble"
SERVICE_NAME="dbus-skanbatt-ble"
SERVICE_DIR="/opt/victronenergy/service/$SERVICE_NAME"

echo "========================================="
echo " Installing Skanbatt BLE Driver"
echo "========================================="

# 1. Install dependencies
echo "[1/5] Installing dependencies..."
opkg update
opkg install python3-pip
# Install bleak for bluetooth communication
python3 -m pip install bleak

# 2. Copy files
echo "[2/5] Setting up directories and copying files..."
# Use script's directory as source
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Remove old installation to ensure a clean install, but only if we are copying from outside!
if [ "$SCRIPT_DIR" != "$INSTALL_DIR" ]; then
    if [ -d "$INSTALL_DIR" ]; then
        echo "Removing existing installation..."
        rm -rf "$INSTALL_DIR"
    fi
    mkdir -p $INSTALL_DIR
    cp -r "$SCRIPT_DIR"/* $INSTALL_DIR/
else
    echo "Running directly from $INSTALL_DIR, skipping file copy."
fi

# 3. Convert line endings using sed
echo "[3/5] Converting file line endings to Unix format..."
for file in $INSTALL_DIR/*.sh $INSTALL_DIR/*.py; do
    if [ -f "$file" ]; then
        sed -i 's/\r$//' "$file"
    fi
done

# 4. Set permissions
echo "[4/5] Setting file permissions..."
chmod +x $INSTALL_DIR/main.py
[ -f $INSTALL_DIR/discover.sh ] && chmod +x $INSTALL_DIR/discover.sh
[ -f $INSTALL_DIR/uninstall.sh ] && chmod +x $INSTALL_DIR/uninstall.sh
[ -f $INSTALL_DIR/restart.sh ] && chmod +x $INSTALL_DIR/restart.sh
[ -f $INSTALL_DIR/status.sh ] && chmod +x $INSTALL_DIR/status.sh

# 5. Create Daemontools service for Venus OS
echo "[5/5] Creating Victron service..."
mkdir -p $SERVICE_DIR/log
# Service run script
cat <<'RUNEOF' > $SERVICE_DIR/run
#!/bin/sh
# Wait for Bluetooth to be ready before starting
echo "Waiting for Bluetooth adapter to be ready..."
for i in $(seq 1 60); do
    if bluetoothctl show | grep -q "Powered: yes"; then
        echo "Bluetooth is ready."
        break
    fi
    sleep 1
done

# First, ensure any old instances are killed to prevent dbus name conflicts
pkill -f "python3 /data/etc/skanbatt_ble/main.py"
# Now, run the main script
exec 2>&1
exec python3 /data/etc/skanbatt_ble/main.py
RUNEOF

# Ensure the generated run script has correct line endings
sed -i 's/\r$//' $SERVICE_DIR/run
chmod +x $SERVICE_DIR/run

# Log run script
cat <<'LOGEOF' > $SERVICE_DIR/log/run
#!/bin/sh
exec 2>&1
exec multilog t s25000 n4 /var/log/dbus-skanbatt-ble
LOGEOF

# Ensure the generated log/run script has correct line endings
sed -i 's/\r$//' $SERVICE_DIR/log/run
chmod +x $SERVICE_DIR/log/run

# 6. Integrate with dbus
echo "[6/6] Starting service..."
# Remove old service link or directory if it exists
rm -rf "/service/$SERVICE_NAME"
# Use -sfn to forcefully create/replace the link and avoid directory traversal
ln -snf $SERVICE_DIR /service/$SERVICE_NAME

# Give daemontools a moment to recognize the new service
sleep 2

# 7. Make service persistent
echo "[7/7] Making service persistent across reboots..."
# Create a script that will be run on boot to re-link the service safely
# We append to it in case the user has other rc.local things
if [ ! -f "/data/rc.local" ]; then
    echo "#!/bin/sh" > /data/rc.local
fi

# Ensure we don't add it multiple times
if ! grep -q "dbus-skanbatt-ble" /data/rc.local; then
    cat <<'RCEOF' >> /data/rc.local
# Skanbatt BLE Start
(
  while [ ! -f /data/etc/skanbatt_ble/main.py ]; do
    sleep 1
  done
  ln -snf /opt/victronenergy/service/dbus-skanbatt-ble /service/dbus-skanbatt-ble
) &
# Skanbatt BLE End
RCEOF
fi
chmod +x /data/rc.local

echo "========================================="
echo "Installation complete!"
echo "To view logs, type: tail -f /var/log/$SERVICE_NAME/current"
echo "========================================="