# Bitora File Organizer

**Version:** 0.2  
**Status:** Experimental

A lightweight desktop utility that sorts files in a selected folder into category folders based on file extensions. Built with Python and Tkinter.

**An experiment by [Bitora](https://github.com/Bitora-lab)**  
*Think. Build. Experiment.*

## Features

- Select a folder through a graphical interface.
- Preview the proposed file moves before execution.
- Sort supported file types into categories: Images, Videos, Audio, Documents, Archives, Code, Installers, and Others.
- Ask for confirmation before moving files.
- Avoid replacing an existing file by choosing a numbered filename when a collision is detected.
- Show a summary of moved files and encountered errors.
- Skip hidden files and do not scan nested folders.

## Requirements

- Python 3.10 or newer for running from source.
- Tkinter, which is included with many Python installations. Some Linux distributions package it separately.
- No third-party Python packages are required to run from source.

## Run from source

1. Download or clone this repository.
2. Open a terminal in the project folder.
3. Run:

```bash
python bitora_organizer.py
```

On Windows, if `python` is not recognized, try:

```powershell
py bitora_organizer.py
```

## Windows executable

A standalone Windows x64 executable is built with PyInstaller through the GitHub Actions workflow at `.github/workflows/build-windows-exe.yml`.

The build runs the unit tests and a Python syntax check before packaging the application. The resulting `BitoraFileOrganizer.exe` is uploaded as a workflow artifact. A successful build confirms that the packaging workflow completed; users should still test the executable on their own Windows systems.

## How to use

1. Click **انتخاب پوشه** and choose the folder to organize.
2. Review the preview table and proposed categories.
3. Click **اجرای مرتب‌سازی**.
4. Read the confirmation prompt and continue only if the plan is correct.
5. Review the completion summary.

## File handling and safety

- The application moves files; it does not copy them.
- Only files directly inside the selected folder are considered.
- Hidden files and subfolders are skipped.
- Categories are determined by filename extensions, not by inspecting file contents.
- Existing destination names are checked and a numbered suffix is selected to avoid ordinary name collisions.
- The application has no undo feature. Back up important files and test with a disposable folder first.
- Do not use it on critical folders until you have reviewed its behavior and accepted the limitations.

## Tests

Run the standard-library unit tests from the repository root:

```bash
python -m unittest discover -s tests -v
```

The tests cover extension categorization, destination-name collision handling, and preview planning. They do not replace testing the graphical interface on each target operating system.

## Verification notes

- The Windows GitHub Actions build completed successfully, including the unit-test and syntax-check steps, and produced the standalone executable.
- The project owner confirmed that the graphical interface opens on Windows, the executable runs, and the file-organization operation works in their test.
- Earlier hands-on testing by the project owner included a preview of 88 files and a completed real file-transfer operation.
- These are limited project-owner tests, not exhaustive compatibility testing or a guarantee that the application is bug-free.

## Current limitations

- No undo or restore operation.
- No recursive organization of subfolders.
- No configurable categories or extension rules.
- No dry-run export or operation log file.
- No guarantee against a rare race condition if another process creates a same-named destination between the collision check and move.

## Development transparency

This project was developed through a practical workflow involving problem definition, interface planning, AI-assisted code generation, review, refinement, and hands-on testing by the project owner. AI assistance contributed to parts of development; it does not replace code review or validation on real systems.

## License

Distributed under the [MIT License](LICENSE).

## About Bitora

Bitora is an independent technology lab focused on practical experiments in programming, useful tools, networking, cybersecurity in controlled environments, and emerging technologies.

- GitHub: [Bitora-lab](https://github.com/Bitora-lab)
- Instagram: [@bitora.dev](https://www.instagram.com/bitora.dev/)

**Think. Build. Experiment.**
