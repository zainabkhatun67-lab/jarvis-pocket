PROJECT USB JARVIS - EMBEDDED MODULE UPDATE

INSTALLATION
1. Close JARVIS completely.
2. Extract this ZIP into your existing 'jarvis pocket' project folder.
3. Replace the matching .py files and jarvis_theme.json when prompted.
4. Keep the existing 'models' and 'llama-b13361-bin-win-cpu-x64' folders in this same project folder.
5. Run jarvispocket.py (not jarvispocket(2).py).

MODULES IN THE MAIN JARVIS WINDOW
- AI Chat: local Qwen model integration (existing).
- Settings: theme presets, RGB controls and theme saving (existing).
- Security: embedded read-only SHA-256 scanner (existing).
- Junk Cleaner: embedded screen. It scans eligible old .tmp/.temp files in the current user's TEMP folder. It does NOT delete on opening; press CLEAN NOW to delete eligible files.
- File Manager: embedded file browser and file operations.
- PC Manager: embedded hardware/system information screen.

All modules use the same main JARVIS window. Use BACK TO HOLOGRAM to return.

NOTES
- The local Security hash database may be incomplete. A 'no known hash match' result is not proof a file is safe.
- File Manager's delete operation can permanently remove selected files. Check the selection carefully before confirming.
- The cleaner only considers direct files in the current user's TEMP folder with .tmp/.temp extensions that are older than 7 days. It does not scan personal folders or Windows system folders.
- Python syntax checks passed for the included Python files. The GUI has not been runtime-tested on the user's Windows PC; test each module after installing.
- The models and llama executable are not included in this ZIP. Keep your existing folders alongside the Python files.
