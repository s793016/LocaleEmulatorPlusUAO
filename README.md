# LocaleEmulatorPlusUAO

繁體中文 | [English](README.EN.md)

<img src="img/icon.png" width="128" alt="LocaleEmulatorPlusUAO" />

讓舊的 Big5 程式用上 **Unicode 補完計畫（UAO）** 字碼表，不必替換系統檔案，也不必重新開機。

本專案是 [LocaleEmulatorPlus](https://github.com/julixian/LocaleEmulatorPlus)（LEP）的分支。LEP 能讓個別程式在指定的地區、字碼頁、字型、介面語言與時區下執行；本分支加上「換用自訂字碼表」的能力，並附上 UAO 字碼表與繁體中文介面。

| 原廠 CP950 | UAO |
| :---: | :---: |
| <img src="img/uao_test_off.png" width="420" alt="原廠字碼表：日文與部分漢字顯示不出來" /> | <img src="img/uao_test_on.png" width="420" alt="UAO 字碼表：兩格內容一致" /> |

## 為什麼要做成這樣

以前的 UAO 是直接替換系統的 `c_950.nls`。現在的 Windows 對系統檔案保護越來越嚴，這個做法風險高，移除也麻煩。

本專案只在啟動目標程式時，替**那一個程式**換上 UAO 字碼表：

- 系統檔案與其他程式完全不受影響
- 不想用了，解除右鍵選單再刪掉資料夾即可
- 32 位元與 64 位元程式都支援，由它啟動的子程式也會一併套用

## 使用方式

1. 到 [Releases](https://github.com/s793016/LocaleEmulatorPlusUAO/releases) 下載壓縮檔，解壓縮到固定的資料夾。
2. 執行 `LEP.exe`，在「右鍵選單」頁按「為目前使用者安裝」。
3. 對舊程式按右鍵 → `Locale Emulator Plus UAO` → 用「繁體中文 UAO」執行。Windows 11 要先按「顯示其他選項」。

<img src="img/menu_uao.png" width="560" alt="右鍵選單" />

不確定有沒有生效，可以用同樣的方式執行附帶的 `UAO-Test.exe`：上格是圖片，下格是經由 Windows ANSI API 轉碼的文字，兩格一致就表示 UAO 有效。

### 設定檔

內建「繁體中文 UAO」（UAO 字碼表）與「繁體中文 (台灣)」（原廠字碼表），另有日文、簡體中文、韓文。自訂設定檔時，在「地區與字碼頁」選擇 **繁體中文 (補完計畫) [zh-TW | CP-UAO]** 即可。

<img src="img/ui_uao.png" width="680" alt="設定檔管理" />

程式向系統查詢字碼頁時，得到的仍然是 950；CP-UAO 只是選單上的顯示名稱。

想用別的字碼表，可以在 `config.toml` 的設定檔裡指定：

```toml
code_page_file = "c_uao.nls"   # 相對路徑以 LEP.exe 所在資料夾為準
```

檔案必須是 Windows `.nls` 格式，且字碼頁與該地區的 ANSI 字碼頁相同。檔案遺失或格式不符時，程式不會啟動，並顯示錯誤訊息。

## 已知限制

- **自帶字碼表的程式**：不使用系統的字碼表，因此不受影響。如：.NET，以及現在的瀏覽器（Chrome、Edge、Firefox、Safari 等）。
- **直接以 Unicode 處理文字的程式**：不經過系統的字碼轉換，用不用都一樣。
- **缺字**：UAO 只負責轉碼。字型裡沒有的字，Windows 通常會自動借用其他字型顯示，ANSI 程式也適用；但自行繪字或自帶點陣字型的程式（例如部分遊戲）仍可能缺字。
- **驗證範圍**：目前只在 Windows 11 測試過，而且只測過檢測程式，歡迎回報實際舊程式的使用結果。
- **與官方版 LEP 並存**：兩者共用右鍵選單的登錄位置，後安裝的會取代先安裝的。
- 沒有 Microsoft Store 版，也沒有提供 WinUI 3（Fluent）版。
- **Windows 11 第一層右鍵選單**：本分支作者很窮，沒有買憑證，所以 GG。請按「顯示其他選項」，或直接 Shift＋右鍵。

## 命令列

```powershell
# 用 UAO 執行程式，-- 之後的參數會傳給目標程式
LEP.exe run --profile "繁體中文 UAO" "C:\Games\OldApp.exe" -- --windowed

# 臨時指定字碼表檔案
LEP.exe run --locale zh-TW --nls "C:\Tables\my950.nls" "C:\Games\OldApp.exe"

# 建立捷徑
LEP.exe shortcut "C:\Games\OldApp.exe" --profile "繁體中文 UAO" --out "$HOME\Desktop\OldApp.lnk"

# 列出設定檔、安裝與移除右鍵選單
LEP.exe list-profiles
LEP.exe install
LEP.exe uninstall

# 檢測 UAO 是否有效：結束代碼 0 為有效，1 為無效
LEP.exe run --wait --profile "繁體中文 UAO" .\UAO-Test.exe -- --check
```

完整選項請執行 `LEP.exe --help`。

## 與上游的差異

自 2026-12-25 起，以上游 3.0.3 為基礎修改：

- 核心可為個別程式載入自訂 `.nls` 字碼表（[LocaleEmulatorPlus-Core 分支](https://github.com/s793016/LocaleEmulatorPlus-Core)，LEPB v5）
- 新增 `code_page_file` 設定、`--nls` 選項，以及地區清單裡的「補完計畫」
- 附上 UAO 字碼表 `c_uao.nls` 與檢測程式 `UAO-Test.exe`
- 新增繁體中文介面
- 「檢查更新」改為查詢本專案；版本號格式為 `<上游版本>-uao.<修訂號>`

其他功能與上游相同，詳見[上游說明](https://github.com/julixian/LocaleEmulatorPlus#readme)。

## 原始碼結構

- `LEP/`：主程式 `LEP.exe`（視窗介面、命令列、右鍵選單安裝、檢查更新）
- `LEPCommon/`：共用模組（設定、地區清單、多語言、啟動器）
- `LEPShellExt/`：右鍵選單 `LEPShellExt.dll`
- `LEPHelper/`：啟動 32 位元程式用的 `LEPHelper_x86.exe`
- `UAOTest/`：檢測程式 `UAO-Test.exe`
- `assets/`：圖示、語言檔與 `c_uao.nls`
- `tools/msvc/`：本分支的建置腳本
- `LEPWinUI/`、`packaging/`：上游的 WinUI 3 與 Store 版原始碼，本分支保留但不發行

## 建置

需要 Windows x64、Python 3.10+、Git、Visual Studio 2022 Build Tools（MSVC 14.44）與 Windows SDK 10.0.26100。把 [LocaleEmulatorPlus-Core 分支](https://github.com/s793016/LocaleEmulatorPlus-Core) 放在本專案旁邊，資料夾名稱為 `LocaleEmulatorPlus-Core`，然後執行：

```powershell
powershell -ExecutionPolicy Bypass -File tools\msvc\setup.ps1   # 只需一次；路徑不同時加 -VsRoot、-KitsRoot
python -X utf8 tools\msvc\build_core.py
python -X utf8 tools\msvc\build_gui.py
python -X utf8 tools\msvc\package.py
```

成品在 `out\`。程式內寫死的簡體訊息會在建置時由 `zhtw.py` 轉成繁體，原始碼保持和上游一致。`zh-TW.toml` 也是由它產生，用詞請改 `zhtw.py`。上游的 `build.py`（mcpp）仍保留，但本分支沒有用它建置過。

## 授權

本專案與上游相同，採用 [GNU GPL v3.0](LICENSE.txt)（`GPL-3.0-or-later`）。隱私說明見 [PRIVACY.md](PRIVACY.md)。

- 上游：[LocaleEmulatorPlus](https://github.com/julixian/LocaleEmulatorPlus)、[LocaleEmulatorPlus-Core](https://github.com/julixian/LocaleEmulatorPlus-Core)，作者 julixian。想贊助原作者，請見上游說明頁。
- 更早的源頭：[Locale Emulator](https://github.com/xupefei/Locale-Emulator)、[Locale Emulator Core](https://github.com/xupefei/Locale-Emulator-Core)，作者 xupefei。

本分支的問題請勿回報給上游。
