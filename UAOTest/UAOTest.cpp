// UAO 檢測程式：上格是圖片（標準答案），下格把 Big5 位元組交給 ANSI API 轉碼後顯示。
// 兩格一致代表目前這個程式用的是 UAO 字碼表。延續 Unicode 補完計畫的 UAO-TestPage.html。
// --check：不開視窗，以結束代碼回報（0 = UAO 有效，1 = 無效）。
#include <windows.h>
#include <string.h>

#define IDB_SAMPLE 101

static const char kBytes[] = "\x82\xed\xc6\xf0\xa4\xb8\x92\x6e\xc7\x4e\xc7\x40\xc6\xf1\xa1\x48";
static const wchar_t kExpected[] = L"忰お元気ですか？";
static int g_dpi = 96;
static int S(int v) { return MulDiv(v, g_dpi, 96); }

static bool conversionOk()
{
    wchar_t wide[32]{};
    char back[32]{};
    MultiByteToWideChar(CP_ACP, 0, kBytes, -1, wide, 32);
    WideCharToMultiByte(CP_ACP, 0, kExpected, -1, back, 32, nullptr, nullptr);
    return wcscmp(wide, kExpected) == 0 && strcmp(back, kBytes) == 0;
}

static HFONT makeFont(int px, int weight, const wchar_t* face)
{
    return CreateFontW(-S(px), 0, 0, 0, weight, 0, 0, 0, CHINESEBIG5_CHARSET, 0, 0, CLEARTYPE_QUALITY, 0, face);
}

static void paint(HWND hwnd)
{
    PAINTSTRUCT ps;
    HDC dc = BeginPaint(hwnd, &ps);
    RECT rc;
    GetClientRect(hwnd, &rc);
    FillRect(dc, &rc, (HBRUSH)GetStockObject(WHITE_BRUSH));
    SetBkMode(dc, TRANSPARENT);
    const int left = S(16), label = S(40), rowH = S(92 + 12), top = S(52), right = rc.right - left;
    HFONT title = makeFont(20, FW_BOLD, L"Microsoft JhengHei UI");
    HFONT small = makeFont(16, FW_BOLD, L"Microsoft JhengHei UI");
    HFONT big = makeFont(80, FW_NORMAL, L"MingLiU");
    HGDIOBJ old = SelectObject(dc, title);
    RECT head{ 0, 0, rc.right, top };
    DrawTextW(dc, L"下面兩格的內容一致，表示 UAO 字碼表有效。", -1, &head, DT_CENTER | DT_VCENTER | DT_SINGLELINE);

    HBRUSH gray = CreateSolidBrush(RGB(128, 128, 128));
    for (int i = 0; i < 2; ++i) {
        const int y = top + i * rowH;
        RECT cell{ left, y, left + label, y + rowH };
        FillRect(dc, &cell, gray);
        SelectObject(dc, small);
        SetTextColor(dc, RGB(255, 255, 255));
        DrawTextW(dc, i ? L"顯示" : L"對照", -1, &cell, DT_CENTER | DT_VCENTER | DT_SINGLELINE);
        MoveToEx(dc, left, y, nullptr);
        LineTo(dc, right, y);
    }
    DeleteObject(gray);
    MoveToEx(dc, left, top + 2 * rowH, nullptr);
    LineTo(dc, right, top + 2 * rowH);

    if (HBITMAP bmp = LoadBitmapW(GetModuleHandleW(nullptr), MAKEINTRESOURCEW(IDB_SAMPLE))) {
        HDC mem = CreateCompatibleDC(dc);
        HGDIOBJ oldBmp = SelectObject(mem, bmp);
        SetStretchBltMode(dc, HALFTONE);
        SetBrushOrgEx(dc, 0, 0, nullptr);
        StretchBlt(dc, left + label + S(4), top + S(6), S(619), S(92), mem, 0, 0, 619, 92, SRCCOPY);
        SelectObject(mem, oldBmp);
        DeleteDC(mem);
        DeleteObject(bmp);
    }

    // 刻意用 ANSI 版 API：轉碼由系統的字碼表完成
    SelectObject(dc, big);
    SetTextColor(dc, RGB(0, 0, 255));
    RECT text{ left + label + S(4), top + rowH, right, top + 2 * rowH };
    DrawTextA(dc, kBytes, -1, &text, DT_LEFT | DT_VCENTER | DT_SINGLELINE | DT_NOPREFIX);

    const bool ok = conversionOk();
    SelectObject(dc, small);
    SetTextColor(dc, ok ? RGB(0, 128, 0) : RGB(200, 0, 0));
    RECT foot{ left, top + 2 * rowH, right, rc.bottom };
    DrawTextW(dc, ok ? L"判定：UAO 有效" : L"判定：UAO 無效。請用「繁體中文 UAO」設定檔執行本程式。", -1, &foot, DT_CENTER | DT_VCENTER | DT_SINGLELINE);

    SelectObject(dc, old);
    DeleteObject(title);
    DeleteObject(small);
    DeleteObject(big);
    EndPaint(hwnd, &ps);
}

static LRESULT CALLBACK wndProc(HWND hwnd, UINT msg, WPARAM wp, LPARAM lp)
{
    switch (msg) {
    case WM_PAINT: paint(hwnd); return 0;
    case WM_KEYDOWN: if (wp == VK_ESCAPE) DestroyWindow(hwnd); return 0;
    case WM_DESTROY: PostQuitMessage(0); return 0;
    }
    return DefWindowProcW(hwnd, msg, wp, lp);
}

int WINAPI wWinMain(HINSTANCE inst, HINSTANCE, LPWSTR cmdLine, int show)
{
    if (wcsstr(cmdLine, L"--check")) {
        return conversionOk() ? 0 : 1;
    }
    SetProcessDPIAware();
    HDC screen = GetDC(nullptr);
    g_dpi = GetDeviceCaps(screen, LOGPIXELSX);
    ReleaseDC(nullptr, screen);

    WNDCLASSW wc{};
    wc.lpfnWndProc = wndProc;
    wc.hInstance = inst;
    wc.hCursor = LoadCursorW(nullptr, IDC_ARROW);
    wc.hIcon = LoadIconW(inst, MAKEINTRESOURCEW(1));
    wc.lpszClassName = L"UAOTest";
    RegisterClassW(&wc);
    const DWORD style = WS_OVERLAPPED | WS_CAPTION | WS_SYSMENU | WS_MINIMIZEBOX;
    RECT rc{ 0, 0, S(619 + 40 + 32 + 24), S(52 + 2 * (92 + 12) + 44) };
    AdjustWindowRect(&rc, style, FALSE);
    HWND hwnd = CreateWindowW(wc.lpszClassName, L"UAO 檢測", style, CW_USEDEFAULT, CW_USEDEFAULT,
        rc.right - rc.left, rc.bottom - rc.top, nullptr, nullptr, inst, nullptr);
    ShowWindow(hwnd, show);
    MSG m;
    while (GetMessageW(&m, nullptr, 0, 0) > 0) {
        TranslateMessage(&m);
        DispatchMessageW(&m);
    }
    return 0;
}
