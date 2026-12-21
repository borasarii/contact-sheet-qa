# contact-sheet-qa

Cross-platform Python CLI that builds timestamped JPEG contact sheets from any video using FFmpeg's `tile` filter.

No GNU `nice` or Bash dependencies — runs identically on **Windows, Linux, and macOS**.

## Features

- Configurable sampling rate (`--fps`), grid dimensions (`--cols`, `--rows`), and tile width (`--width`)
- Optional clip slicing (`--start`, `--duration`) for inspecting specific cuts
- Automatic monospace font detection across Windows, Linux, and macOS for crisp timestamp overlays
- Zero third-party Python dependencies (standard library + FFmpeg)

## Usage

```bash
# Full video at 0.5 fps in a 6x5 grid
python contact_sheet.py input.mp4 qa_sheet.jpg --fps 0.5 --cols 6 --rows 5 --width 270

# Zoom into seconds 25..41 at 1 fps
python contact_sheet.py input.mp4 scene_check.jpg --start 25 --duration 16 --fps 1 --cols 4 --rows 4
```

## Tests

```bash
python -m unittest discover -s tests -v
```

## License

[MIT](LICENSE)
