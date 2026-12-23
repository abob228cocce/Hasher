# Hasher

**Hasher** is a Windows 10/11 utility prototype focused on transparent resource monitoring, game profiles and conservative temporary-file cleanup.

## Current features (0.1.0)
- CPU, RAM and system-drive usage dashboard.
- Saved game profiles with executable path and optional launch arguments.
- Launch a selected game and attempt to set its process priority to Above Normal.
- Scan the current user's TEMP folder for files older than seven days.
- Review scan results and confirm before deleting eligible files.
- Skips inaccessible and locked files.

## Important limitations
Hasher does **not** currently remove game graphics, replace a 3D scene with a skybox, or globally suspend Windows components. Hiding a game window does not automatically stop rendering or reduce GPU work. Visual optimization needs support from each game's engine or official configuration options. Hasher deliberately avoids killing system processes and changing sensitive Windows settings.

## Run on Windows
1. Install Python 3.10 or newer.
2. Open a terminal in this folder.
3. Run `python -m pip install -r requirements.txt`.
4. Run `python main.py`.

The interface uses Tkinter, which is included with most standard Windows Python installations.

## Build an EXE
Install PyInstaller and run:
```bash
python -m pip install pyinstaller
pyinstaller --noconfirm --onefile --windowed --name Hasher main.py
```
The EXE will be in `dist/Hasher.exe`.

## Cloud build with GitHub Actions
Push this repository to GitHub. The workflow in `.github/workflows/build-windows.yml` builds a Windows executable and uploads it as a workflow artifact. No local Windows PC is needed to perform the build.

## Data and privacy
Game profiles are stored locally in `%APPDATA%\\Hasher\\profiles.json`. Hasher does not upload system information.

## Quick start on Windows
- Double-click `run_hasher.bat` to install the Python dependency and start Hasher.
- Double-click `build_exe.bat` to build `dist/Hasher.exe` locally.

## Build from an Android phone using GitHub
1. Create a new empty GitHub repository.
2. Upload the contents of this ZIP, keeping the `.github/workflows` folder.
3. Open the repository's **Actions** tab and select **Build Hasher for Windows**.
4. If the workflow did not start automatically, choose **Run workflow**.
5. Open the completed workflow run and download the `Hasher-Windows` artifact.

The artifact is a ZIP containing `Hasher.exe`. GitHub Actions performs the Windows build on its hosted runner.
