import sys
from cx_Freeze import setup, Executable

build_exe_options = {
    "packages": ["os", "tkinter", "shutil", "PIL"],
    "include_files": ["skanbatt-ble-driver", "victron_logo.ico"]
}

bdist_msi_options = {
    "add_to_path": False,
    "initial_target_dir": r"[ProgramFilesFolder]\Skanbatt BLE Driver Setup",
}

base = "gui" if sys.platform == "win32" else None

setup(
    name="Skanbatt BLE Driver",
    version="1.0",
    description="Installer for Venus OS BLE Driver",
    options={"build_exe": build_exe_options, "bdist_msi": bdist_msi_options},
    executables=[Executable("win_installer.py", base=base, icon="victron_logo.ico", target_name="Skanbatt-Setup.exe")]
)
