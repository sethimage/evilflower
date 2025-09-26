#!/usr/bin/env python3

import os
import sys
import subprocess
import argparse
from pathlib import Path


class Colors:
    RED = '\033[0;31m'
    GREEN = '\033[0;32m'
    YELLOW = '\033[1;33m'
    NC = '\033[0m'  # No Color


def run_command(cmd, capture_output=False, check=True):
    """Run a shell command and return the result."""
    try:
        result = subprocess.run(
            cmd,
            shell=True,
            capture_output=capture_output,
            text=True,
            check=check
        )
        if capture_output:
            return result.stdout.strip()
        return True
    except subprocess.CalledProcessError as e:
        if check:
            print(f"{Colors.RED}Error running command: {cmd}{Colors.NC}")
            print(f"Error: {e}")
        return None if capture_output else False


def check_venv():
    """Check if virtual environment exists."""
    venv_path = Path(".venv")
    if not venv_path.exists():
        print(f"{Colors.RED}Error: Virtual environment .venv not found!{Colors.NC}")
        print("Please create a virtual environment first: python -m venv .venv")
        sys.exit(1)
    return venv_path


def check_flwr_path(path):
    """Check if local flwr directory exists."""
    flwr_path = Path(path)
    if not flwr_path.exists() or not flwr_path.is_dir():
        print(f"{Colors.RED}Error: Local flwr directory not found at {path}{Colors.NC}")
        print(f"Usage: {sys.argv[0]} [path_to_local_flwr]")
        print("\nPlease either:")
        print(f"  1. Clone flwr: git clone https://github.com/adap/flower.git {path}")
        print(f"  2. Specify the correct path: {sys.argv[0]} /path/to/your/flwr")
        sys.exit(1)
    return flwr_path.absolute()


def get_python_executable():
    """Get the path to the venv Python executable."""
    if sys.platform == "win32":
        python_exe = Path(".venv/Scripts/python.exe")
    else:
        python_exe = Path(".venv/bin/python")

    if not python_exe.exists():
        print(f"{Colors.RED}Error: Python executable not found in venv{Colors.NC}")
        sys.exit(1)

    return str(python_exe)


def get_pip_executable():
    """Get the path to the venv pip executable."""
    if sys.platform == "win32":
        pip_exe = Path(".venv/Scripts/pip.exe")
    else:
        pip_exe = Path(".venv/bin/pip")

    if not pip_exe.exists():
        print(f"{Colors.RED}Error: pip not found in venv{Colors.NC}")
        sys.exit(1)

    return str(pip_exe)


def show_current_installation(pip_cmd):
    """Display current flwr installation info."""
    print(f"{Colors.YELLOW}Current flwr installation:{Colors.NC}")
    output = run_command(f"{pip_cmd} show flwr", capture_output=True, check=False)
    if output:
        print(output)
    else:
        print("flwr not currently installed")


def uninstall_packages(pip_cmd):
    """Uninstall existing flwr packages."""
    print(f"{Colors.YELLOW}Uninstalling existing flwr packages...{Colors.NC}")
    run_command(f"{pip_cmd} uninstall -y flwr flwr-datasets", check=False)


def install_local_flwr(pip_cmd, flwr_path):
    """Install local flwr in editable mode."""
    print(f"{Colors.YELLOW}Installing local flwr from {flwr_path} in editable mode...{Colors.NC}")
    success = run_command(f'{pip_cmd} install -e "{flwr_path}[simulation]"')
    if not success:
        print(f"{Colors.RED}Failed to install local flwr{Colors.NC}")
        sys.exit(1)


def install_flwr_datasets(pip_cmd):
    """Install flwr-datasets if needed."""
    needs_datasets = False

    # Check if flwr-datasets is mentioned in project files
    for file in ["pyproject.toml", "requirements.txt"]:
        if Path(file).exists():
            with open(file, 'r') as f:
                if "flwr-datasets" in f.read():
                    needs_datasets = True
                    break

    if needs_datasets:
        print(f"{Colors.YELLOW}Installing flwr-datasets...{Colors.NC}")
        run_command(f"{pip_cmd} install 'flwr-datasets[vision]>=0.5.0'")


def verify_installation(pip_cmd, python_cmd):
    """Verify the installation was successful."""
    print(f"{Colors.GREEN}Installation complete!{Colors.NC}")
    print(f"{Colors.YELLOW}Verification:{Colors.NC}")

    # Show pip info
    output = run_command(f"{pip_cmd} show flwr", capture_output=True)
    if output:
        for line in output.split('\n'):
            if any(field in line for field in ['Name:', 'Version:', 'Location:', 'Editable']):
                print(line)

    # Get actual location of flwr module
    flwr_location = run_command(
        f'{python_cmd} -c "import flwr; import os; print(os.path.dirname(flwr.__file__))"',
        capture_output=True,
        check=False
    )

    if flwr_location:
        print(f"{Colors.GREEN}Flwr is now using local source at: {flwr_location}{Colors.NC}")


def main():
    parser = argparse.ArgumentParser(
        description="Update venv to use local flwr package in editable mode"
    )
    parser.add_argument(
        "path",
        nargs="?",
        default="./flwr",
        help="Path to local flwr directory (default: ./flwr)"
    )
    args = parser.parse_args()

    # Check prerequisites
    check_venv()
    flwr_path = check_flwr_path(args.path)

    # Get venv executables
    python_cmd = get_python_executable()
    pip_cmd = get_pip_executable()

    # Show current installation
    show_current_installation(pip_cmd)

    # Uninstall existing packages
    uninstall_packages(pip_cmd)

    # Install local flwr
    install_local_flwr(pip_cmd, flwr_path)

    # Install flwr-datasets if needed
    install_flwr_datasets(pip_cmd)

    # Verify installation
    verify_installation(pip_cmd, python_cmd)

    # Success message
    print(f"\n{Colors.GREEN}✓ Success!{Colors.NC} Your venv now uses the local flwr package.")
    print(f"Any changes you make to {flwr_path} will be immediately reflected.")
    print("\nTo revert to the PyPI version, run:")
    print(f"  {pip_cmd} uninstall flwr && {pip_cmd} install 'flwr[simulation]>=1.22.0'")


if __name__ == "__main__":
    main()