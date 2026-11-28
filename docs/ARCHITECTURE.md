# 📐 FastTranslate - Architecture & Flow Tracking

Tài liệu thiết kế kiến trúc hệ thống, các luồng dữ liệu (Data Flow) và tương tác giữa các module trong ứng dụng FastTranslate.

---

## 1. Tổng quan hệ thống

FastTranslate là ứng dụng desktop chạy ngầm trên Windows và macOS, được xây dựng dựa trên:
- **PySide6 (Qt 6 for Python)**: Quản lý vòng đời ứng dụng, hệ thống sự kiện (Signals & Slots), giao diện Popup, Snipping Tool và System Tray Icon.
- **Windows Media OCR (`winocr`)**: Nhận diện chữ trực tiếp thông qua UWP/WinRT OCR API tích hợp sẵn trong Windows 10/11 (nhanh, offline, không cần cài Tesseract).
- **Google Translate / DeepL Engine (`deep-translator`)**: Dịch văn bản từ ngôn ngữ nguồn sang Tiếng Việt.
- **Windows User32 API (`RegisterHotKey` / `pynput`)**: Lắng nghe phím tắt toàn cục (Global Hotkeys) với độ trễ thấp và không xung đột phím.
- **macOS (PyObjC)**: Quartz `CGEventTap` (phím tắt toàn cục + giả lập `⌘C`), Apple Vision `VNRecognizeTextRequest` (OCR offline), AppKit (ứng dụng thanh menu, window level), LaunchAgent (autostart).

### Lớp trừu tượng nền tảng

Ứng dụng chia 3 tầng; **chỉ `src/platforms/` được phép biết đang chạy trên OS nào**:

```text
src/ui, src/main.py     ── giao diện, điều phối (không có if/else theo OS)
        │
src/core/*              ── facade dùng chung: debounce phím tắt, đọc clipboard, unwrap dòng OCR...
        │  gọi qua interface
src/platforms/base.py   ── HotkeyBackend · InputBackend · OCRBackend · AutostartBackend · DesktopBackend (ABC)
        │  factory chọn theo sys.platform (src/platforms/__init__.py)
        ├── windows/    ── hotkey · input · ocr · autostart · desktop
        ├── macos/      ── hotkey · input · ocr · autostart · desktop
        └── fallback.py ── no-op (Linux / CI)
```

| Interface | Windows | macOS |
| :--- | :--- | :--- |
| `HotkeyBackend` | `RegisterHotKey` trên HWND + `keyboard` hook | `CGEventTap` trên thread riêng (CFRunLoop), match theo keycode, nuốt sự kiện đã khớp |
| `InputBackend` | `keybd_event` Ctrl+C | `CGEventPost` ⌘C |
| `OCRBackend` | Windows Media OCR (`winocr`) | Apple Vision (`VNRecognizeTextRequest`) |
| `AutostartBackend` | Registry Run key | `~/Library/LaunchAgents/com.fasttranslate.app.plist` |
| `DesktopBackend` | Font Segoe UI, icon `.ico`, overlay phủ mọi màn hình | Font hệ thống, ẩn Dock, NSWindow level, overlay theo màn hình chứa con trỏ, kiểm tra quyền |

Backend có thể gọi callback phím tắt từ thread khác; `core.HotkeyListener` chuyển về Qt main thread bằng queued signal rồi mới debounce và phát `text_hotkey_triggered` / `ocr_hotkey_triggered`.

---

## 2. Cấu trúc thư mục

```text
fast-translate/
├── assets/                  # Tài nguyên ứng dụng
│   ├── icon.ico            # Icon đa kích thước (16x16 -> 256x256) cho Tray & Taskbar
│   └── icon.png            # Icon định dạng PNG
├── docs/                   # Tài liệu hệ thống & theo dõi flow
│   ├── ARCHITECTURE.md     # Kiến trúc và luồng xử lý
│   ├── DEVELOPMENT_GUIDE.md# Hướng dẫn phát triển & chuẩn Git Flow
│   └── TROUBLESHOOTING.md  # Cẩm nang xử lý sự cố & các lỗi thường gặp
├── src/                    # Mã nguồn chính
│   ├── core/               # Tầng xử lý logic cốt lõi
│   │   ├── autostart.py    # Facade bật/tắt khởi động cùng hệ thống
│   │   ├── hotkey_listener.py # Facade phím tắt: chuyển thread + debounce + Qt signals
│   │   ├── ocr_engine.py   # Facade OCR: load ảnh + gộp dòng
│   │   ├── text_extractor.py # Trích xuất chữ bôi đen: phím copy → copy dự phòng → theo dõi bộ đếm clipboard
│   │   ├── translator.py   # Wrapper gọi engine dịch thuật
│   │   ├── tts_engine.py   # Đọc to: chia đoạn, cache mp3, phát qua AudioBackend
│   │   └── update_checker.py # Kiểm tra GitHub Releases và thông báo bản mới
│   ├── ui/                 # Tầng hiển thị giao diện người dùng
│   │   ├── popup_window.py # Cửa sổ Popup hiển thị bản dịch (Dark mode, auto-positioning)
│   │   ├── snipping_widget.py # Màn hình overlay kéo chọn vùng màn hình
│   │   ├── styles.py       # Hằng số màu sắc, font chữ và stylesheet QSS
│   │   ├── settings_dialog.py # Hộp thoại cài đặt (ghi phím tắt, ngôn ngữ, tự khởi động, cập nhật)
│   │   └── tray_icon.py    # Icon khay hệ thống và menu ngữ cảnh
│   ├── platforms/          # Lớp trừu tượng nền tảng (xem mục "Lớp trừu tượng nền tảng")
│   │   ├── base.py         # Interfaces (ABC)
│   │   ├── windows/        # Backend Windows
│   │   ├── macos/          # Backend macOS
│   │   └── fallback.py     # Backend no-op cho OS chưa hỗ trợ
│   ├── __init__.py         # __version__: số phiên bản duy nhất của ứng dụng
│   ├── selftest.py         # --smoke-test: tự kiểm tra bản đã đóng gói
│   ├── logger.py           # Ghi log ra app.log
│   ├── config.py           # Quản lý cấu hình (đọc/ghi ~/.fast_translate/config.json)
│   └── main.py             # Entrypoint khởi tạo QApplication, kết nối Signals & Slots
├── tests/                  # Kiểm thử tự động
│   ├── test_evidence.py    # Test tích hợp xác minh tính năng (Evidence tests)
│   ├── test_ocr.py         # Test OCR nhận diện chữ
│   ├── test_platform.py    # Test logic thuần của từng backend (chạy trên mọi OS)
│   ├── test_backends.py    # Contract test interface + facade + smoke test OS thật
│   └── test_translator.py  # Test engine dịch
├── scripts/
│   ├── windows/            # setup.bat, run.bat, run_debug.bat, run_hidden.vbs, build.bat
│   ├── macos/              # setup.sh, run.sh, run_debug.sh, build.sh
│   └── release_notes.py    # Nội dung trang GitHub Release lấy từ CHANGELOG
├── packaging/macos/        # entitlements.plist (ký Developer ID)
├── FastTranslate.spec      # PyInstaller dùng chung: .exe (Windows) và .app (macOS)
├── .github/workflows/      # ci.yml: test + build mỗi lần push; release.yml: phát hành khi gắn tag
└── requirements.txt        # Danh sách thư viện phụ thuộc (environment marker theo OS)
```

---

## 3. Các luồng xử lý chính (Data Flows)

### 3.1. Luồng 1: Dịch văn bản bôi đen (`Alt + D`)

```mermaid
sequenceDiagram
    autonumber
    actor User as Người dùng
    participant OS as Windows OS
    participant HK as HotkeyListener (Thread)
    participant App as Main (Qt Event Loop)
    participant TE as TextExtractor
    participant TR as Translator (Worker)
    participant UI as PopupWindow

    User->>OS: Bôi đen văn bản & Bấm Alt + D
    OS->>HK: Gửi thông điệp WM_HOTKEY
    HK->>App: Emit signal `text_hotkey_triggered`
    App->>TE: Yêu cầu trích xuất text
    Note over TE: Lưu clipboard cũ -> Gửi Ctrl+C -> Lấy text -> Phục hồi clipboard cũ
    TE-->>App: Trả về chuỗi văn bản đã chọn
    App->>UI: Hiển thị popup tại con trỏ chuột với trạng thái "Đang dịch..."
    App->>TR: Đẩy task dịch vào thread phụ (QThread/Worker)
    TR-->>UI: Trả về kết quả dịch tiếng Việt
    UI-->>User: Hiển thị văn bản gốc + bản dịch + nút Copy/Pin
```

### 3.2. Luồng 2: Dịch vùng chụp màn hình OCR (`Alt + Shift + D`)

```mermaid
sequenceDiagram
    autonumber
    actor User as Người dùng
    participant OS as Windows OS
    participant HK as HotkeyListener
    participant App as Main
    participant SNIP as SnippingWidget
    participant OCR as OCREngine (WinOCR)
    participant TR as Translator
    participant UI as PopupWindow

    User->>OS: Bấm Alt + Shift + D
    OS->>HK: Gửi thông điệp WM_HOTKEY
    HK->>App: Emit signal `ocr_hotkey_triggered`
    App->>SNIP: Kích hoạt màn hình chụp (fullscreen dimmed overlay)
    User->>SNIP: Kéo chuột chọn vùng màn hình chứa chữ
    SNIP->>App: Emit signal `region_selected(QPixmap, QRect)`
    App->>UI: Hiển thị popup gần vùng chọn (trạng thái "Đang nhận diện...")
    App->>OCR: Chuyển đổi Pixmap -> PIL Image -> Windows Media OCR
    OCR-->>App: Trả về văn bản nhận diện được
    App->>TR: Gửi văn bản nhận diện sang engine dịch
    TR-->>UI: Trả về bản dịch tiếng Việt
    UI-->>User: Hiển thị text nhận diện + bản dịch
```

### 3.3. Luồng 3: Khởi động cùng Windows (Autostart)

```mermaid
flowchart TD
    A[Khởi động Windows] --> B[Registry HKCU Run: FastTranslate]
    B --> C{Bản cài .exe?}
    C -->|Có| D[Chạy FastTranslate.exe]
    C -->|Chạy từ mã nguồn| D2[Chạy .venv pythonw.exe src/main.py]
    D2 --> E
    D --> E[Khởi tạo HotkeyListener]
    D --> F[Khởi tạo TrayIcon ở góc Taskbar]
    D --> G[Ứng dụng ở trạng thái chờ Hotkey]
```

Trên macOS: `launchd` đọc `~/Library/LaunchAgents/com.fasttranslate.app.plist` (`RunAtLoad`) khi đăng nhập → chạy `/Applications/FastTranslate.app/Contents/MacOS/FastTranslate` (bản cài) hoặc `.venv/bin/python src/main.py` (chạy từ mã nguồn) → app chạy dạng menu-bar (không có icon Dock). App mở thẳng từ `.dmg` (`/Volumes/...`) sẽ không đăng ký tự khởi động.

---

## 4. Cơ chế đồng bộ & Luồng (Threading)

1. **Main UI Thread (Qt Thread)**:
   - Chịu trách nhiệm render `PopupWindow`, `SnippingWidget`, xử lý tương tác bàn phím/chuột.
   - Tuyệt đối không thực hiện network request hoặc OCR đồng bộ trên Main Thread để tránh lag/đóng băng UI.

2. **Hotkey Listener Thread**:
   - Chạy riêng biệt bằng `QThread` hoặc background native message loop `GetMessageW` / `pynput`.
   - Khi phát hiện tổ hợp phím, dispatch an toàn về Main Thread qua cơ chế Qt Signal/Slot (thread-safe).

3. **Translation / OCR Workers**:
   - Tác vụ gọi Google Translate (HTTP network) hoặc Windows OCR được bọc trong các Worker Thread để cập nhật UI mượt mà với spinner/progress indicator.
