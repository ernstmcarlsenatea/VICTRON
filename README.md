# Skanbatt BLE Driver for Victron Cerbo GX

## Prerequisites
1. Ensure your Cerbo GX is connected to the internet.
2. Ensure you have enabled Superuser (Root) SSH access on your Cerbo GX. 
   *(Settings > General > Superuser Access)*

## Installation Steps
1. Copy this entire folder to your Cerbo GX device using tools like `scp`, `WinSCP`, or a USB stick. For example:
   ```bash
   scp -r ./skanbatt-ble-driver root@<YOUR_CERBO_IP>:/tmp/
   ```

2. SSH into your Cerbo GX:
   ```bash
   ssh root@<YOUR_CERBO_IP>
   ```

3. Navigate to the copied folder:
   ```bash
   cd /tmp/skanbatt-ble-driver
   ```

4. **Discover your battery MAC Address**:
   ```bash
   chmod +x discover.sh
   ./discover.sh
   ```
   Follow the on-screen prompts to find your Skanbatt's MAC address (looks like `XX:XX:XX:XX:XX:XX`).

5. Update your configuration:
   Open the `config.ini` file using `nano`:
   ```bash
   nano config.ini
   ```
   Modify the file to include your exact MAC address and PIN code. 
   **Important Formatting Rules:**
   - Do NOT use quotes around the values.
   - Put the MAC address exactly as discovered (e.g., `12:AB:34:CD:56:EF`).
   - Leave a single space before and after the `=` sign.
   
   *Example of a correctly filled `config.ini`:*
   ```ini
   [Bluetooth]
   MAC_ADDRESS = 12:AB:34:CD:56:EF
   PIN_CODE = 1234
   ```
   Save and exit the editor by pressing `Ctrl+O`, `Enter`, then `Ctrl+X`.

6. Run the installer:
   ```bash
   chmod +x install.sh
   ./install.sh
   ```

## Restarting the Service
If you ever need to change the MAC address later, you can edit the config file located directly on the Victron storage:
```bash
nano /data/etc/skanbatt_ble/config.ini
svc -t /service/dbus-skanbatt-ble   # Restart the service
```

## Debugging
To see if the module is connecting and capturing data, look at the service logs:
```bash
tail -f /var/log/dbus-skanbatt-ble/current
```