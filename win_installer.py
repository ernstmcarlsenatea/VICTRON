import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageTk
import sys
import os
import shutil

INSTRUCTIONS = """Skanbatt BLE Driver for Victron Venus OS (Cerbo GX)
© 2026 Ernst M. Carlsen
--------------------------------------------------

DRIVER LOGIC:
This driver connects to Skanbatt BMS systems that use Texas Instruments BLE chips.
It reads standard JBD payload data, which is masked in an ASCII hex wrapper on channel 0000ffe4.
The driver parses the ASCII text, converts it to bytes, and maps Little-Endian Int32 blocks 
to Voltage, Current, SOC, Temperature, and Cell Voltages.
It broadcasts these properties to the Venus OS DBus (com.victronenergy.battery.*) 
making them visible natively in the Cerbo GX and VRM Portal.
It supports multiple batteries by stamping unique /Serial paths for each MAC Address.

SSH INSTALLATION INSTRUCTIONS:
1. Enable SSH on your Cerbo GX (Settings -> Venus OS Large -> SSH on LAN).
2. Use an SCP client (like WinSCP) to transfer the 'skanbatt-ble-driver' folder to '/data/' on the Cerbo GX.
3. Open an SSH terminal (e.g., using Putty) and connect to the Cerbo GX IP.
4. Run the following commands:
   chmod +x /data/skanbatt-ble-driver/install.sh
   /data/skanbatt-ble-driver/install.sh
5. Reboot your Cerbo GX.

Click 'Extract Driver Files' below to save the folder and these instructions to your computer.
"""

def get_resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

def extract_files():
    dest_dir = filedialog.askdirectory(title="Select Folder to Extract Driver Files")
    if not dest_dir:
        return
    
    target_folder = os.path.join(dest_dir, "skanbatt-ble-driver")
    if not os.path.exists(target_folder):
        os.makedirs(target_folder)
        
    src_folder = get_resource_path("skanbatt-ble-driver")
    
    if os.path.exists(src_folder) and os.path.isdir(src_folder):
        # Prevent recursive copy errors if they select the exact same folder somehow
        if os.path.abspath(target_folder).startswith(os.path.abspath(src_folder)):
            messagebox.showerror("Error", "Cannot extract into the source directory.")
            return

        try:
            for item in os.listdir(src_folder):
                s = os.path.join(src_folder, item)
                d = os.path.join(target_folder, item)
                if os.path.isfile(s):
                    shutil.copy2(s, d)
                elif os.path.isdir(s) and item != "skanbatt-ble-driver": # Prevent infinite nesting trap from previous error
                    shutil.copytree(s, d, dirs_exist_ok=True)
            
            with open(os.path.join(dest_dir, "Skanbatt_Instructions.txt"), "w") as f:
                f.write(INSTRUCTIONS)
                
            os.startfile(dest_dir)
            messagebox.showinfo("Success", "Driver files and instructions successfully extracted!")
        except Exception as e:
            messagebox.showerror("Extraction Failed", str(e))
    else:
        # Fallback if running from script without pyinstaller
        # Try local folder
        local_src = os.path.join(os.path.dirname(os.path.abspath(__file__)), "skanbatt-ble-driver")
        if os.path.exists(local_src):
            try:
                for item in os.listdir(local_src):
                    s = os.path.join(local_src, item)
                    d = os.path.join(target_folder, item)
                    if os.path.isfile(s):
                        shutil.copy2(s, d)
                with open(os.path.join(dest_dir, "Skanbatt_Instructions.txt"), "w") as f:
                    f.write(INSTRUCTIONS)
                os.startfile(dest_dir)
                messagebox.showinfo("Success", "Driver files and instructions successfully extracted from local dir!")
            except Exception as e:
                messagebox.showerror("External Fallback Failed", str(e))
        else:
             messagebox.showerror("Error", "Could not locate driver files inside the executable.")


root = tk.Tk()
root.title("Skanbatt BLE Driver Setup")
root.geometry("650x550")

# Setup Window Icon & Logo Display
logo_path = get_resource_path("victron_logo.ico")
if os.path.exists(logo_path):
    try:
        root.iconbitmap(logo_path)
        img = Image.open(logo_path)
        img = img.resize((64, 64), Image.Resampling.LANCZOS)
        logo_img = ImageTk.PhotoImage(img)
        logo_label = tk.Label(root, image=logo_img)
        logo_label.image = logo_img
        logo_label.pack(pady=10)
    except Exception:
        pass

lbl = tk.Label(root, text="Skanbatt Bluetooth BMS Driver for Venus OS", font=("Arial", 14, "bold"))
lbl.pack(pady=5)

copy_lbl = tk.Label(root, text="© 2026 Ernst M. Carlsen", font=("Arial", 10))
copy_lbl.pack()

txt = tk.Text(root, wrap=tk.WORD, bg="#f0f0f0", font=("Consolas", 10))
txt.insert(tk.END, INSTRUCTIONS)
txt.config(state=tk.DISABLED)
txt.pack(padx=20, pady=10, fill=tk.BOTH, expand=True)

btn = tk.Button(root, text="Extract Driver Files & Instructions", command=extract_files, font=("Arial", 12), bg="#4caf50", fg="white", cursor="hand2", padx=10, pady=5)
btn.pack(pady=20)

root.mainloop()
