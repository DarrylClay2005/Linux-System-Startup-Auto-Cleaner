#!/bin/bash

# Linux System Startup Auto Cleaner Build Script
# Creates AppImage and DEB packages

set -e

PROJECT_NAME="Linux-System-Startup-Auto-Cleaner"
APP_NAME="SystemCleaner"
VERSION="1.0.0"
ARCH="x86_64"

echo "Building ${PROJECT_NAME} v${VERSION}..."

# Clean previous builds
rm -rf build dist AppDir *.AppImage *.deb

# Install dependencies if not present
if ! command -v pyinstaller &> /dev/null; then
    echo "Installing PyInstaller..."
    pip3 install pyinstaller
fi

# Build executable with PyInstaller
echo "Building executable..."
pyinstaller SystemCleaner.spec --clean --noconfirm

# Create AppImage structure
echo "Creating AppImage..."
mkdir -p AppDir/usr/bin
mkdir -p AppDir/usr/share/applications
mkdir -p AppDir/usr/share/icons/hicolor/256x256/apps

# Copy executable
cp dist/SystemCleaner AppDir/usr/bin/

# Copy desktop file
cp system-cleaner.desktop AppDir/
cp system-cleaner.desktop AppDir/usr/share/applications/

# Create AppRun script
cat > AppDir/AppRun << 'EOF'
#!/bin/bash
HERE="$(dirname "$(readlink -f "${0}")")"
exec "${HERE}/usr/bin/SystemCleaner" "$@"
EOF
chmod +x AppDir/AppRun

# Download AppImage tool if not present
if [ ! -f "appimagetool-x86_64.AppImage" ]; then
    echo "Downloading AppImage tool..."
    wget -q "https://github.com/AppImage/AppImageKit/releases/download/continuous/appimagetool-x86_64.AppImage"
    chmod +x appimagetool-x86_64.AppImage
fi

# Create AppImage
echo "Packaging AppImage..."
ARCH=${ARCH} ./appimagetool-x86_64.AppImage AppDir ${PROJECT_NAME}-${VERSION}-${ARCH}.AppImage

# Create DEB package structure
echo "Creating DEB package..."
DEB_DIR="${PROJECT_NAME}_${VERSION}_amd64"
mkdir -p ${DEB_DIR}/DEBIAN
mkdir -p ${DEB_DIR}/usr/local/bin
mkdir -p ${DEB_DIR}/usr/share/applications
mkdir -p ${DEB_DIR}/etc/systemd/system

# Copy files for DEB
cp dist/SystemCleaner ${DEB_DIR}/usr/local/bin/
cp system-cleaner.desktop ${DEB_DIR}/usr/share/applications/

# Create control file
cat > ${DEB_DIR}/DEBIAN/control << EOF
Package: linux-system-startup-auto-cleaner
Version: ${VERSION}
Section: utils
Priority: optional
Architecture: amd64
Depends: python3, python3-tk
Maintainer: System Cleaner Team <support@systemcleaner.com>
Description: Linux System Startup Auto Cleaner
 A GUI application that automatically cleans system files, temporary files,
 and unused packages on startup. Helps maintain system performance by
 removing unnecessary files and freeing up disk space.
 .
 Features:
 - Automatic cleanup on startup
 - Manual cleanup option
 - Comprehensive system cleaning
 - User-friendly GUI interface
 - Secure password handling
EOF

# Create postinst script
cat > ${DEB_DIR}/DEBIAN/postinst << 'EOF'
#!/bin/bash
set -e

# Make executable
chmod +x /usr/local/bin/SystemCleaner

# Update desktop database
if command -v update-desktop-database >/dev/null 2>&1; then
    update-desktop-database /usr/share/applications
fi

echo "Linux System Startup Auto Cleaner installed successfully!"
echo "You can run it from the applications menu or by typing 'SystemCleaner' in terminal."
EOF

chmod +x ${DEB_DIR}/DEBIAN/postinst

# Create prerm script
cat > ${DEB_DIR}/DEBIAN/prerm << 'EOF'
#!/bin/bash
set -e

echo "Removing Linux System Startup Auto Cleaner..."
EOF

chmod +x ${DEB_DIR}/DEBIAN/prerm

# Build DEB package
dpkg-deb --build ${DEB_DIR}

echo "Build completed successfully!"
echo "Files created:"
echo "  - ${PROJECT_NAME}-${VERSION}-${ARCH}.AppImage"
echo "  - ${DEB_DIR}.deb"

# Clean up temporary files
rm -rf AppDir ${DEB_DIR} appimagetool-x86_64.AppImage
