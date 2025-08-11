# Linux System Startup Auto Cleaner

A comprehensive GUI application that automatically cleans system files, temporary files, and unused packages on Linux systems. This tool helps maintain optimal system performance by removing unnecessary files and freeing up disk space.

## Features

- **Automatic Cleanup on Startup**: Runs system cleanup automatically when launched
- **Manual Cleanup Option**: Run cleanup operations manually with a single click
- **Secure Password Handling**: Prompts users for their admin (sudo) password securely
- **Comprehensive Cleaning**: Removes various types of unnecessary files including:
  - Package cache and unused packages
  - Temporary files from `/tmp`, `/var/tmp`, and user caches
  - Browser caches (Chrome, Chromium, Firefox)
  - System log files older than 7 days
  - Thumbnail caches
  - Disabled snap packages
- **User-Friendly GUI**: Modern tkinter-based interface with real-time progress tracking
- **Detailed Logging**: Shows all cleanup operations with timestamps
- **Safe Operations**: Only removes safe-to-delete files and caches

## Installation

### Option 1: Download Pre-built Packages

Download the latest release from the [Releases](../../releases) page:

- **AppImage**: `Linux-System-Startup-Auto-Cleaner-1.0.0-x86_64.AppImage`
  - Make executable: `chmod +x Linux-System-Startup-Auto-Cleaner-1.0.0-x86_64.AppImage`
  - Run: `./Linux-System-Startup-Auto-Cleaner-1.0.0-x86_64.AppImage`

- **DEB Package**: `Linux-System-Startup-Auto-Cleaner_1.0.0_amd64.deb`
  - Install: `sudo dpkg -i Linux-System-Startup-Auto-Cleaner_1.0.0_amd64.deb`
  - Run: `SystemCleaner` or find it in your applications menu

### Option 2: Build from Source

#### Prerequisites

- Python 3.6 or higher
- tkinter (usually included with Python)
- PyInstaller (for building)

#### Build Steps

1. Clone the repository:
   ```bash
   git clone https://github.com/yourusername/Linux-System-Startup-Auto-Cleaner.git
   cd Linux-System-Startup-Auto-Cleaner
   ```

2. Install dependencies:
   ```bash
   pip3 install pyinstaller
   ```

3. Build the application:
   ```bash
   chmod +x build.sh
   ./build.sh
   ```

4. The build script will create both AppImage and DEB packages.

## Usage

### GUI Application

1. Launch the application (it will start automatically cleaning on startup)
2. When prompted, enter your admin (sudo) password
3. Monitor the cleanup progress in the log window
4. Use "Manual Cleanup" button for additional cleanup runs
5. Toggle "Auto Cleanup" to enable/disable automatic startup cleaning

### Command Line (if running Python script directly)

```bash
python3 system_cleaner.py
```

## What Gets Cleaned

The application performs the following cleanup operations:

1. **Package Management**:
   - Cleans APT package cache (`apt-get clean`)
   - Removes unused packages (`apt-get autoremove`)

2. **Temporary Files**:
   - `/tmp/*` - System temporary files
   - `/var/tmp/*` - System variable temporary files
   - `~/.cache/*` - User cache files
   - `~/.local/share/Trash/*` - User trash files
   - `/var/cache/apt/archives/*.deb` - Cached package files

3. **Browser Caches**:
   - Google Chrome cache
   - Chromium cache
   - Firefox cache

4. **System Logs**:
   - Journal logs older than 7 days
   - System log files older than 7 days

5. **Other Cleanup**:
   - Thumbnail cache
   - Disabled snap packages
   - Updates file database

## Security

- **No Hardcoded Passwords**: The application prompts for your admin password securely
- **Password Validation**: Incorrect passwords are detected and users can retry
- **Local Operation**: No network connections or data transmission
- **Safe File Operations**: Only removes commonly safe-to-delete files and caches

## System Requirements

- Linux distribution (Ubuntu, Debian, Linux Mint, etc.)
- Python 3.6 or higher
- tkinter GUI library
- sudo privileges for system cleanup operations

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Support

If you encounter any issues or have suggestions, please:

1. Check the [Issues](../../issues) page for existing reports
2. Create a new issue with detailed information about the problem
3. Include your Linux distribution and version information

## Changelog

### Version 1.0.0
- Initial release
- Automatic system cleanup on startup
- Secure password prompting
- Comprehensive file cleaning operations
- GUI interface with real-time logging
- AppImage and DEB package support

## Disclaimer

This software is provided as-is. While it only removes commonly safe files and caches, users should understand what files are being cleaned. The developers are not responsible for any data loss that may occur from using this software. Always ensure you have backups of important data.
