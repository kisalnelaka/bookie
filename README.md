# NFC Reader App

This is an Android application built with Python, Kivy, and `pyjnius` to read NFC tags and cards, including **ISO 14443 Type A/B** (e.g., MIFARE Classic, NDEF) and **EMV** cards (basic APDU commands). It saves tag data to text files and supports features like tag history, automatic scanning, data sharing, and custom file naming.

## Features
- **NFC Support**: Reads NDEF tags, NFC-A/B, MIFARE Classic (with default key), and EMV cards (Visa AID selection).
- **Tag History**: Displays the last 10 scanned tags in a scrollable UI.
- **Automatic Scanning**: Uses Android's foreground dispatch for seamless tag detection.
- **Data Export**: Saves tag data to text files in the Documents directory.
- **Custom File Naming**: Allows user-defined file prefixes.
- **Data Sharing**: Share saved files via email or messaging apps.
- **Dynamic Permissions**: Requests NFC and storage permissions at runtime.

## Requirements
- **Hardware**: Android phone with NFC support.
- **Software**:
  - Python 3.8+
  - Kivy
  - Pyjnius
  - Buildozer (for Android packaging)
  - OpenJDK 11
  - Android SDK/NDK
- **Operating System**: Linux (Ubuntu recommended) or Windows with WSL2 for building.

## Installation

### 1. Set Up Environment
#### On Linux/WSL2
1. Install dependencies:
   ```bash
   sudo apt update
   sudo apt install -y python3 python3-pip python3-venv git zip unzip openjdk-11-jdk python3-dev libltdl-dev
   pip3 install kivy[base] pyjnius buildozer
   ```
2. Verify JDK:
   ```bash
   java -version
   ```
   If not found, set `JAVA_HOME`:
   ```bash
   export JAVA_HOME=/usr/lib/jvm/java-11-openjdk-amd64
   echo 'export JAVA_HOME=/usr/lib/jvm/java-11-openjdk-amd64' >> ~/.bashrc
   ```

#### On Windows
- Use WSL2 for building (recommended):
  ```powershell
  wsl --install
  ```
  Follow Linux steps in WSL2 Ubuntu.
- Install JDK 11 (e.g., [Adoptium](https://adoptium.net/)) and set `JAVA_HOME`:
  ```powershell
  setx JAVA_HOME "C:\Program Files\Java\jdk-11"
  setx PATH "%PATH%;%JAVA_HOME%\bin"
  ```

### 2. Set Up Project
1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd nfc-reader-app
   ```
2. Ensure `main.py` contains the app code.
3. Initialize Buildozer:
   ```bash
   buildozer init
   ```
4. Edit `buildozer.spec`:
   ```ini
   [app]
   title = NFC Reader
   package.name = nfcreader
   package.domain = org.example
   source.dir = .
   source.include_exts = py,png,jpg,kv,atlas
   version = 1.0
   requirements = python3,kivy,pyjnius
   android.permissions = NFC,WRITE_EXTERNAL_STORAGE,READ_EXTERNAL_STORAGE
   android.api = 33
   android.minapi = 21
   android.ndk = 21.4.7075529
   ```

### 3. Build and Deploy
1. Connect an Android device with USB debugging enabled (Settings > Developer Options).
2. Build the APK:
   ```bash
   buildozer android debug
   ```
3. Deploy and run:
   ```bash
   buildozer android deploy run
   ```
4. Manual install (if needed):
   - Copy `bin/nfcreader-1.0-debug.apk` to your phone.
   - Install via a file manager, allowing "Install unknown apps."

### 4. Usage
1. Launch the app on your Android device.
2. Grant NFC and storage permissions.
3. Enter a file prefix (e.g., `test_nfc`) or use the default (`nfc_data`).
4. Tap "Toggle NFC Scan" to enable automatic scanning.
5. Hold an NFC tag/card near the phone’s NFC reader:
   - **NDEF Tags**: Reads text/URI data (e.g., "Hello World").
   - **MIFARE Classic**: Reads block 0 (default key) or tag ID.
   - **NFC-A/B**: Reads tag ID.
   - **EMV Cards**: Attempts Visa AID selection or reads tag ID.
6. View tag history (last 10 scans) in the scrollable list.
7. Tap "Share Last Data" to share the latest file via email/messaging.
8. Check saved files in `/storage/emulated/0/Documents/` (e.g., `test_nfc_NDEF_1634567890.txt`).

## Testing
### Prerequisites
- Android phone with NFC enabled.
- Test tags/cards:
  - NDEF: MIFARE Ultralight or NFC Forum Type 2/4.
  - MIFARE Classic: 1K/4K card with default key (`FF FF FF FF FF FF`).
  - EMV: Contactless Visa/Mastercard (limited to AID response).
- Emulator (optional): Android Studio AVD with NFC simulation.

### Test Scenarios
- **NDEF Tag**: Write text ("Test") using an NFC writer app. Expected: App displays "NDEF Data: Test" and saves to file.
- **MIFARE Classic**: Use a blank/default-key tag. Expected: Reads block 0 or tag ID.
- **EMV Card**: Use a contactless card. Expected: Reads Visa AID response or tag ID.
- **Error Cases**: Test with NFC disabled, no NFC hardware, or locked tags.

## Limitations
- **iOS**: Not supported due to Python NFC limitations.
- **MIFARE Classic**: Limited to default key; custom keys require code changes.
- **EMV**: Basic APDU support; full transactions need payment SDKs.
- **Storage**: Uses public Documents directory; Android 11+ scoped storage may require tweaks.

## Troubleshooting
- **Pyjnius Error**: Ensure `JAVA_HOME` is set and JDK 11 is installed.
- **Build Fails**: Run `buildozer android clean` and check logs in `.buildozer/android/platform/build-*/logs`.
- **NFC Issues**: Verify NFC is enabled and tags are ISO 14443 Type A/B or EMV-compatible.
- **File Access**: Ensure storage permissions are granted.

## Contributing
Contributions are welcome! Submit issues or pull requests for bug fixes or new features (e.g., custom MIFARE keys, additional APDUs).

## License
MIT License. See [LICENSE](LICENSE) for details.