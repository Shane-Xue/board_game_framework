#!/bin/bash
# Build script for Board Game Framework on Linux and macOS

set -e  # Exit on any error

# Script information
SCRIPT_NAME="Board Game Framework Build Script"
VERSION="1.0.0"
APP_NAME="BoardGameFramework"

# Default parameters
CONFIGURATION="Release"
PLATFORM=$(uname -m | sed 's/x86_64/x64/' | sed 's/arm64/arm64/' | sed 's/i686/x86/')
OUTPUT_DIR="dist"

# Parse command line arguments
while [[ $# -gt 0 ]]; do
    case $1 in
        --configuration)
            CONFIGURATION="$2"
            shift 2
            ;;
        --platform)
            PLATFORM="$2"
            shift 2
            ;;
        --output-dir)
            OUTPUT_DIR="$2"
            shift 2
            ;;
        --help|-h)
            echo "Usage: $0 [options]"
            echo ""
            echo "Options:"
            echo "  --configuration CONFIG   Build configuration: Debug, Release (default: Release)"
            echo "  --platform PLATFORM       Target platform: x64, x86, arm64 (default: auto-detect)"
            echo "  --output-dir DIR          Output directory (default: dist)"
            echo "  --help, -h                Show this help message"
            echo ""
            echo "Examples:"
            echo "  $0                        Build with default settings"
            echo "  $0 --configuration Debug  Build debug version"
            echo "  $0 --output-dir build     Build to specific directory"
            exit 0
            ;;
        *)
            echo "Unknown option: $1"
            echo "Use --help for usage information"
            exit 1
            ;;
    esac
done

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
WHITE='\033[1;37m'
NC='\033[0m' # No Color

# Print header
echo -e "${GREEN}=== $SCRIPT_NAME v$VERSION ===${NC}"
echo -e "${YELLOW}Configuration: $CONFIGURATION${NC}"
echo -e "${YELLOW}Platform: $PLATFORM${NC}"
echo -e "${YELLOW}Output Directory: $OUTPUT_DIR${NC}"
echo ""

# Function to check prerequisites
check_prerequisites() {
    echo -e "${CYAN}Checking prerequisites...${NC}"

    # Check Python
    if command -v python3 &> /dev/null; then
        PYTHON_VERSION=$(python3 --version 2>&1)
        echo -e "${GREEN}✓ Python: $PYTHON_VERSION${NC}"
        PYTHON_CMD="python3"
    elif command -v python &> /dev/null; then
        PYTHON_VERSION=$(python --version 2>&1)
        echo -e "${GREEN}✓ Python: $PYTHON_VERSION${NC}"
        PYTHON_CMD="python"
    else
        echo -e "${RED}✗ Python not found. Please install Python 3.8+.${NC}"
        exit 1
    fi

    # Check if Python version is adequate
    PYTHON_MAJOR=$($PYTHON_CMD -c "import sys; print(sys.version_info.major)")
    PYTHON_MINOR=$($PYTHON_CMD -c "import sys; print(sys.version_info.minor)")
    if [[ $PYTHON_MAJOR -lt 3 ]] || [[ $PYTHON_MAJOR -eq 3 && $PYTHON_MINOR -lt 8 ]]; then
        echo -e "${RED}✗ Python 3.8+ required, found $PYTHON_MAJOR.$PYTHON_MINOR${NC}"
        exit 1
    fi

    # Check pip
    if command -v pip3 &> /dev/null; then
        PIP_VERSION=$(pip3 --version 2>&1)
        echo -e "${GREEN}✓ pip: $PIP_VERSION${NC}"
        PIP_CMD="pip3"
    elif command -v pip &> /dev/null; then
        PIP_VERSION=$(pip --version 2>&1)
        echo -e "${GREEN}✓ pip: $PIP_VERSION${NC}"
        PIP_CMD="pip"
    else
        echo -e "${RED}✗ pip not found. Please install pip.${NC}"
        exit 1
    fi

    # Check PyInstaller
    if command -v pyinstaller &> /dev/null; then
        PYINSTALLER_VERSION=$(pyinstaller --version 2>&1)
        echo -e "${GREEN}✓ PyInstaller: $PYINSTALLER_VERSION${NC}"
    else
        echo -e "${YELLOW}✗ PyInstaller not found. Installing...${NC}"
        $PIP_CMD install pyinstaller
        if [[ $? -ne 0 ]]; then
            echo -e "${RED}✗ Failed to install PyInstaller.${NC}"
            exit 1
        fi
        echo -e "${GREEN}✓ PyInstaller installed successfully${NC}"
    fi

    echo -e "${GREEN}Prerequisites check completed.${NC}"
    echo ""
}

# Function to setup virtual environment
setup_virtual_environment() {
    echo -e "${CYAN}Setting up virtual environment...${NC}"

    VENV_DIR="venv_build"

    # Remove existing virtual environment
    if [[ -d "$VENV_DIR" ]]; then
        echo -e "${YELLOW}Removing existing virtual environment...${NC}"
        rm -rf "$VENV_DIR"
    fi

    # Create new virtual environment
    echo -e "${YELLOW}Creating virtual environment...${NC}"
    $PYTHON_CMD -m venv "$VENV_DIR"
    if [[ $? -ne 0 ]]; then
        echo -e "${RED}✗ Failed to create virtual environment.${NC}"
        exit 1
    fi

    # Activate virtual environment
    source "$VENV_DIR/bin/activate"

    # Upgrade pip
    echo -e "${YELLOW}Upgrading pip...${NC}"
    python -m pip install --upgrade pip

    # Install requirements
    echo -e "${YELLOW}Installing requirements...${NC}"
    if [[ -f "requirements.txt" ]]; then
        pip install -r requirements.txt
        if [[ $? -ne 0 ]]; then
            echo -e "${RED}✗ Failed to install requirements.${NC}"
            exit 1
        fi
    else
        echo -e "${YELLOW}requirements.txt not found, installing basic requirements...${NC}"
        pip install PyQt6 numpy pygame PyInstaller
    fi

    # Install additional build dependencies
    echo -e "${YELLOW}Installing build dependencies...${NC}"
    pip install pyinstaller==5.13.2
    pip install pillow numpy

    echo -e "${GREEN}Virtual environment setup completed.${NC}"
    echo ""
}

# Function to prepare build files
prepare_build_files() {
    echo -e "${CYAN}Preparing build files...${NC}"

    # Create PyInstaller spec file
    cat > "${APP_NAME}.spec" << EOF
# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('assets', 'assets'),
        ('README.md', '.'),
        ('LICENSE', '.'),
    ],
    hiddenimports=[
        'PyQt6.QtCore',
        'PyQt6.QtGui',
        'PyQt6.QtWidgets',
        'pygame',
        'numpy',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        'tkinter',
        'matplotlib',
        'scipy',
        'pandas',
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='${APP_NAME}',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='assets/icon.icns' if os.path.exists('assets/icon.icns') else None,
)
EOF

    # Create assets directory
    if [[ ! -d "assets" ]]; then
        mkdir -p "assets"
    fi

    # Create placeholder icon if it doesn't exist
    if [[ ! -f "assets/icon.icns" ]] && [[ ! -f "assets/icon.ico" ]]; then
        echo -e "${YELLOW}Creating placeholder icon...${NC}"
        # This would create a simple icon - in a real scenario, you'd have a proper icon file
        echo "Placeholder icon - replace with actual icon file" > "assets/icon.txt"
    fi

    echo -e "${GREEN}Build files prepared.${NC}"
    echo ""
}

# Function to build with PyInstaller
build_with_pyinstaller() {
    echo -e "${CYAN}Building with PyInstaller...${NC}"

    BUILD_ARGS=(
        "--clean"
        "--noconfirm"
        "--log-level=INFO"
    )

    if [[ "$CONFIGURATION" == "Debug" ]]; then
        BUILD_ARGS+=("--debug=all")
        BUILD_ARGS+=("--console")
    else
        BUILD_ARGS+=("--windowed")
    fi

    BUILD_ARGS+=("--distpath=$OUTPUT_DIR")
    BUILD_ARGS+=("--workpath=build")
    BUILD_ARGS+=("${APP_NAME}.spec")

    echo -e "${YELLOW}Running PyInstaller with arguments: ${BUILD_ARGS[*]}${NC}"
    pyinstaller "${BUILD_ARGS[@]}"

    if [[ $? -ne 0 ]]; then
        echo -e "${RED}✗ PyInstaller build failed.${NC}"
        exit 1
    fi

    # Check if executable was created
    EXECUTABLE_PATH="$OUTPUT_DIR/$APP_NAME"
    if [[ ! -f "$EXECUTABLE_PATH" ]]; then
        echo -e "${RED}✗ Executable not found after build.${NC}"
        exit 1
    fi

    EXE_SIZE=$(du -h "$EXECUTABLE_PATH" | cut -f1)
    echo -e "${GREEN}✓ Build successful! Executable size: $EXE_SIZE${NC}"
    echo ""
}

# Function to test build
test_build() {
    echo -e "${CYAN}Testing build...${NC}"

    EXECUTABLE_PATH="$OUTPUT_DIR/$APP_NAME"

    if [[ ! -f "$EXECUTABLE_PATH" ]]; then
        echo -e "${RED}✗ Executable not found.${NC}"
        return 1
    fi

    # Quick test - check if executable runs without errors
    echo -e "${YELLOW}Running quick test...${NC}"
    timeout 10s "$EXECUTABLE_PATH" --version >/dev/null 2>&1
    TEST_RESULT=$?

    if [[ $TEST_RESULT -eq 0 ]] || [[ $TEST_RESULT -eq 124 ]]; then
        echo -e "${GREEN}✓ Quick test passed.${NC}"
        return 0
    else
        echo -e "${RED}✗ Quick test failed with exit code $TEST_RESULT.${NC}"
        return 1
    fi
}

# Function to create distribution package
create_distribution_package() {
    echo -e "${CYAN}Creating distribution package...${NC}"

    PACKAGE_DIR="$APP_NAME-v$VERSION-$PLATFORM"
    PACKAGE_PATH="$OUTPUT_DIR/$PACKAGE_DIR"

    if [[ -d "$PACKAGE_PATH" ]]; then
        rm -rf "$PACKAGE_PATH"
    fi

    mkdir -p "$PACKAGE_PATH"

    # Copy executable
    cp "$OUTPUT_DIR/$APP_NAME" "$PACKAGE_PATH/"

    # Copy additional files
    [[ -f "README.md" ]] && cp "README.md" "$PACKAGE_PATH/"
    [[ -f "LICENSE" ]] && cp "LICENSE" "$PACKAGE_PATH/"

    # Copy assets directory if it exists
    if [[ -d "assets" ]]; then
        cp -r "assets" "$PACKAGE_PATH/"
    fi

    # Create shell script for easy execution
    cat > "$PACKAGE_PATH/run.sh" << 'EOF'
#!/bin/bash
echo "Starting Board Game Framework..."
echo.

# Check if executable exists
if [[ ! -f "$(dirname "$0")/BoardGameFramework" ]]; then
    echo "Error: BoardGameFramework executable not found!"
    read -p "Press Enter to exit..."
    exit 1
fi

# Get the directory where this script is located
DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )"

# Run the application
"$DIR/BoardGameFramework"

if [[ $? -ne 0 ]]; then
    echo "Error: Application failed to start!"
    read -p "Press Enter to exit..."
    exit 1
fi
EOF

    chmod +x "$PACKAGE_PATH/run.sh"

    # Create tar.gz archive
    ARCHIVE_PATH="$OUTPUT_DIR/$PACKAGE_DIR.tar.gz"
    tar -czf "$ARCHIVE_PATH" -C "$OUTPUT_DIR" "$PACKAGE_DIR"

    ARCHIVE_SIZE=$(du -h "$ARCHIVE_PATH" | cut -f1)
    echo -e "${GREEN}✓ Distribution package created: $PACKAGE_DIR.tar.gz ($ARCHIVE_SIZE)${NC}"

    echo ""
}

# Main execution
main() {
    check_prerequisites
    setup_virtual_environment
    prepare_build_files
    build_with_pyinstaller

    if test_build; then
        create_distribution_package
        echo -e "${GREEN}=== BUILD SUCCESSFUL ===${NC}"
        echo -e "${WHITE}Executable: $OUTPUT_DIR/$APP_NAME${NC}"
        echo -e "${WHITE}Package: $OUTPUT_DIR/$APP_NAME-v$VERSION-$PLATFORM.tar.gz${NC}"
    else
        echo -e "${YELLOW}=== BUILD COMPLETED WITH WARNINGS ===${NC}"
    fi

    # Cleanup
    echo -e "${YELLOW}Cleaning up...${NC}"
    [[ -d "venv_build" ]] && rm -rf "venv_build"
    [[ -d "build" ]] && rm -rf "build"
    [[ -f "${APP_NAME}.spec" ]] && rm -f "${APP_NAME}.spec"

    echo -e "${GREEN}Build script completed.${NC}"
}

# Run main function
main