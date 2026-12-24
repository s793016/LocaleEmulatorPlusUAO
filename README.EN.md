# LocaleEmulatorPlusUAO

[繁體中文](README.md) | English

<img src="img/icon.png" width="128" alt="LocaleEmulatorPlusUAO" />

Run legacy Big5 programs with the **Unicode-At-On (UAO)** code page table, without replacing system files or rebooting.

This is a fork of [LocaleEmulatorPlus](https://github.com/julixian/LocaleEmulatorPlus) (LEP), which runs individual programs under a chosen locale, code page, font, UI language and time zone. The fork adds per-program custom code page tables, and ships the UAO table and a Traditional Chinese interface.

| Stock CP950 | UAO |
| :---: | :---: |
| <img src="img/uao_test_off.png" width="420" alt="Stock table: Japanese and some Han characters are missing" /> | <img src="img/uao_test_on.png" width="420" alt="UAO table: both rows match" /> |

## Why

UAO used to be installed by replacing the system's `c_950.nls`. Windows protects its system files more and more strictly, which makes that risky to install and awkward to remove.

This project gives the UAO table only to the program you launch through it. System files and other programs are untouched. 32-bit and 64-bit programs are supported, and child processes inherit the table.

## Usage

1. Download the archive from [Releases](https://github.com/s793016/LocaleEmulatorPlusUAO/releases) and extract it to a permanent folder.
2. Run `LEP.exe` and install the context menu for the current user.
3. Right-click a program → `Locale Emulator Plus UAO` → run with "繁體中文 UAO". On Windows 11, choose "Show more options" first.

<img src="img/menu_uao.png" width="560" alt="Context menu" />

To check that it works, launch the bundled `UAO-Test.exe` the same way. The top row is a picture; the bottom row is text converted by the Windows ANSI API. If they match, UAO is active.

In your own profiles, pick **繁體中文 (補完計畫) [zh-TW | CP-UAO]** as the region. Programs still see code page 950; CP-UAO is only a display name.

<img src="img/ui_uao.png" width="680" alt="Profile editor" />

To use another table, set it in `config.toml`:

```toml
code_page_file = "c_uao.nls"   # relative to the folder containing LEP.exe
```

It must be a Windows `.nls` file for the same code page as the locale's ANSI code page. If the file is missing or invalid, the program is not started and an error is shown.

## Limitations

- Programs that bring their own code page tables, such as .NET and current web browsers (Chrome, Edge, Firefox, Safari), do not use the system tables and are not affected.
- Programs that handle text as Unicode never use the system conversion, so nothing changes for them.
- UAO only converts text. When a font lacks a character, Windows usually borrows it from another font, for ANSI programs too. Programs that draw their own text or ship bitmap fonts, such as some games, may still miss characters.
- So far tested only on Windows 11, and only with test programs. Reports on real legacy programs are welcome.
- The context menu shares its registry location with official LEP; the one installed last wins.
- There is no Microsoft Store edition, and no WinUI 3 (Fluent) build is provided.
- Windows 11 top-level context menu: the author of this fork is too broke to buy a certificate, so GG. Use "Show more options" or Shift + right-click instead.

## Command line

```powershell
LEP.exe run --profile "繁體中文 UAO" "C:\Games\OldApp.exe" -- --windowed
LEP.exe run --locale zh-TW --nls "C:\Tables\my950.nls" "C:\Games\OldApp.exe"
LEP.exe shortcut "C:\Games\OldApp.exe" --profile "繁體中文 UAO" --out "$HOME\Desktop\OldApp.lnk"
LEP.exe list-profiles
LEP.exe install
LEP.exe uninstall

# Exit code 0 = UAO active, 1 = not active
LEP.exe run --wait --profile "繁體中文 UAO" .\UAO-Test.exe -- --check
```

Run `LEP.exe --help` for all options.

## Changes from upstream

Modified since 2026-12-25, based on upstream 3.0.3:

- The core can load a custom `.nls` table per program ([LocaleEmulatorPlus-Core fork](https://github.com/s793016/LocaleEmulatorPlus-Core), LEPB v5)
- New `code_page_file` setting, `--nls` option, and UAO entry in the region list
- Bundled UAO table `c_uao.nls` and checker `UAO-Test.exe`
- Traditional Chinese interface
- The update check queries this repository; versions look like `<upstream version>-uao.<revision>`

Everything else works as in upstream; see the [upstream README](https://github.com/julixian/LocaleEmulatorPlus#readme). `LEPWinUI/` and `packaging/` are kept from upstream but not released here.

## Building

You need Windows x64, Python 3.10+, Git, Visual Studio 2022 Build Tools (MSVC 14.44) and Windows SDK 10.0.26100. Place the [LocaleEmulatorPlus-Core fork](https://github.com/s793016/LocaleEmulatorPlus-Core) next to this repository as `LocaleEmulatorPlus-Core`, then run:

```powershell
powershell -ExecutionPolicy Bypass -File tools\msvc\setup.ps1   # once; add -VsRoot / -KitsRoot if installed elsewhere
python -X utf8 tools\msvc\build_core.py
python -X utf8 tools\msvc\build_gui.py
python -X utf8 tools\msvc\package.py
```

The result is in `out\`. Hard-coded Simplified Chinese messages are converted to Traditional Chinese at build time by `zhtw.py`, so the sources stay close to upstream. Upstream's `build.py` (mcpp) is kept but has not been used for this fork.

## License

[GNU GPL v3.0](LICENSE.txt) (`GPL-3.0-or-later`), same as upstream. See [PRIVACY.md](PRIVACY.md) for privacy.

- Upstream: [LocaleEmulatorPlus](https://github.com/julixian/LocaleEmulatorPlus) and [LocaleEmulatorPlus-Core](https://github.com/julixian/LocaleEmulatorPlus-Core) by julixian. To support the original author, see the upstream README.
- Origin: [Locale Emulator](https://github.com/xupefei/Locale-Emulator) and [Locale Emulator Core](https://github.com/xupefei/Locale-Emulator-Core) by xupefei.

Please do not report issues with this fork to upstream.
