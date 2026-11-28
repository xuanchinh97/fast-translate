# ⚡ FastTranslate - Dịch thuật nhanh trên Windows & macOS

Phần mềm dịch thuật tức thì chạy ngầm trên **Windows** và **macOS** với giao diện Dark Mode hiện đại, hỗ trợ dịch văn bản bôi đen bất kỳ đâu và chụp màn hình nhận diện chữ (OCR) dịch tự động.

---

## ⬇️ Tải về & cài đặt (dành cho người dùng)

👉 **[Tải bản mới nhất tại trang Releases](https://github.com/xuanchinh97/fast-translate/releases/latest)**

| Máy của bạn | Tải file |
| :--- | :--- |
| Windows 10/11 (64-bit) | `FastTranslate-<phiên bản>-windows-x64.exe` |
| macOS 12+ trên chip Apple Silicon (M1, M2, M3, M4) | `FastTranslate-<phiên bản>-arm64.dmg` |

Hướng dẫn cài từng bước (kể cả cách mở app lần đầu và cấp quyền trên Mac): **[docs/INSTALL.md](docs/INSTALL.md)**.
Khi có phiên bản mới, app sẽ tự hiện thông báo kèm link tải.

---

## 📸 Giao diện phần mềm (Showcase)

### 1. Minh họa dịch tức thì khi bôi đen văn bản (`Alt + D`)
![Quy trình dịch văn bản bôi đen](docs/images/screen_demo.png)

### 2. Cửa sổ dịch (Popup Window) & Hộp thoại cài đặt (Settings Dialog)
| Cửa sổ dịch Dark Mode (Phát âm 🔊 & Đổi chiều ⇄) | Giao diện cài đặt phím tắt trực quan (Settings) |
| :---: | :---: |
| ![Cửa sổ dịch FastTranslate](docs/images/popup_preview.png) | ![Giao diện cài đặt](docs/images/settings_preview.png) |

---

## 📚 Tài liệu dự án & Flow Tracking

Để theo dõi kiến trúc, quy chuẩn phát triển và cẩm nang xử lý sự cố, vui lòng tham khảo các tài liệu chi tiết:

- 📐 **[Kiến trúc & Luồng dữ liệu (Architecture)](docs/ARCHITECTURE.md)**: Chi tiết thiết kế các luồng xử lý, sequence diagram và cơ chế luồng.
- 🛠️ **[Hướng dẫn phát triển & Git Flow (Development Guide)](docs/DEVELOPMENT_GUIDE.md)**: Thiết lập môi trường, quy chuẩn nhánh & commit, hướng dẫn kiểm thử tự động.
- 🔍 **[Cẩm nang xử lý sự cố (Troubleshooting)](docs/TROUBLESHOOTING.md)**: Cách khắc phục các vấn đề phím tắt, icon tray, autostart và OCR.
- 📋 **[Nhật ký thay đổi (Changelog)](CHANGELOG.md)**: Lịch sử các phiên bản và tính năng phát triển.
- 💾 **[Hướng dẫn cài đặt (Install)](docs/INSTALL.md)**: Dành cho người dùng cuối, Windows và macOS.
- 🚀 **[Quy trình phát hành (Releasing)](docs/RELEASING.md)**: Các bước ra phiên bản mới, đánh số phiên bản, đăng bản cài lên GitHub Releases.

---

## 🖥️ Nền tảng hỗ trợ

| Thành phần | Windows 10/11 | macOS 12+ (Apple Silicon) |
| :--- | :--- | :--- |
| Phím tắt dịch văn bản | `Alt + D` | `⌥ Option + D` |
| Phím tắt OCR | `Alt + Shift + D` | `⌥ Option + ⇧ Shift + D` |
| Bắt phím toàn cục | `RegisterHotKey` + `keyboard` hook | Quartz `CGEventTap` |
| Lấy chữ bôi đen | Giả lập `Ctrl + C` | Giả lập `⌘ + C` |
| OCR offline | Windows Media OCR (`winocr`) | Apple Vision (`VNRecognizeTextRequest`) |
| Icon | Khay hệ thống (System Tray) | Thanh menu (Menu bar, ẩn Dock) |
| Khởi động cùng hệ thống | Registry `HKCU\...\Run` | LaunchAgent `~/Library/LaunchAgents/com.fasttranslate.app.plist` |

---

## ✨ Tính năng chính

1. **Dịch văn bản bôi đen (`Alt + D`)**:
   - Bôi đen text ở bất kỳ phần mềm nào (trình duyệt web, Word, PDF, VS Code, Slack, Excel, Notepad...).
   - Bấm `Alt + D`, popup xuất hiện ngay cạnh vị trí con trỏ chuột với bản dịch tiếng Việt.
   - Tự động lưu và khôi phục nội dung Clipboard trước đó của bạn (không sợ mất dữ liệu đang copy).

2. **Dịch qua ảnh chụp màn hình OCR (`Alt + Shift + D`)**:
   - Bấm `Alt + Shift + D`, toàn màn hình sẽ tối lại để bạn kéo chọn vùng văn bản muốn dịch.
   - **Tiền xử lý ảnh nâng cao**: Tự động phóng to thông minh (Upscale Lanczos), chuyển Grayscale, cân bằng tương phản và xử lý đa tầng (Multi-pass recognition) giúp nhận diện hoàn hảo cả trên giao diện Dark mode, chữ màu sáng trên nền tối hoặc nền gradient.
   - Tự động nhận diện chữ qua **Windows Media OCR** (nội tại Windows, 100% offline, siêu nhanh).
   - Popup hiển thị văn bản vừa nhận diện và bản dịch tương ứng.

3. **Giao diện Popup thông minh & Ô nhập liệu tùy chỉnh**:
   - Giao diện Dark mode bo góc tinh tế, bóng đổ mềm mại.
   - **Chỉnh sửa ô input trực tiếp**: Cho phép sửa từ, sửa câu hoặc gõ thêm nội dung mới ngay trong ô văn bản gốc.
   - **Tự động dịch thông minh**: Tự động dịch sau 600ms khi người dùng dừng gõ, hoặc bấm **`Ctrl + Enter`** / nút **`↻ Thử lại`** (khi gặp lỗi mạng) để dịch ngay lập tức.
   - **Phát âm âm thanh (TTS 🔊)**: Nút `🔊 Đọc` trên cả ô văn bản gốc và ô kết quả dịch để nghe phát âm giọng chuẩn (hỗ trợ offline Windows SAPI và online TTS).
   - **Đổi chiều ngôn ngữ (Swap ⇄)**: Nút `⇄` hoán đổi tức thì giữa `AUTO ➔ VI` và `VI ➔ EN`, đồng thời tự động hoán đổi nội dung 2 ô.
   - **Menu chọn cặp ngôn ngữ**: Click vào badge ngôn ngữ để chọn nhanh Tiếng Anh, Tiếng Việt, Tiếng Nhật, Hàn, Trung, Pháp.
   - Nút **`✕ Xóa`**: Xóa nhanh văn bản cũ để nhập từ mới như một từ điển mini.
   - Tự động định vị thông minh gần chuột / vùng chọn, không bị tràn ra ngoài màn hình.
   - Nút **📌 Ghim**: Giữ popup luôn hiển thị nếu bạn muốn đọc lâu.
   - Tự động đóng khi click chuột ra ngoài (nếu không ghim) hoặc bấm phím `Esc`.
   - Nút **📋 Sao chép**: Copy nhanh kết quả dịch chỉ với 1 click.

4. **Khay hệ thống (System Tray) & Giao diện Cài đặt (Settings Dialog)**:
   - Icon ứng dụng luôn hiển thị ở khay hệ thống (gần đồng hồ Windows).
   - Menu chuột phải tiện lợi:
     
     <img src="docs/images/tray_menu.png" alt="Menu khay hệ thống FastTranslate" width="220" />
   - Mục **"⚙️ Cài đặt..."**: Mở cửa sổ trực quan để đổi phím tắt chỉ bằng cách bấm tổ hợp phím trên bàn phím (không cần sửa file json), đổi ngôn ngữ mặc định, bật/tắt tự khởi động.
   - **Áp dụng tức thì**: Đổi phím tắt có hiệu lực ngay lập tức mà không cần khởi động lại ứng dụng.
   - Nút **"↺ Đặt lại mặc định"** để khôi phục nhanh về cấu hình ban đầu.

---

## 📁 Cấu trúc mã nguồn

Một bộ mã nguồn dùng chung cho cả hai hệ điều hành. Chỉ phần phải gọi API riêng của hệ điều hành mới nằm trong `src/platforms/<os>/`.

```
fast-translate/
├── src/
│   ├── main.py              # Điểm khởi động ứng dụng
│   ├── core/                # Logic dùng chung: dịch, OCR, đọc to, lấy chữ bôi đen, kiểm tra cập nhật
│   ├── ui/                  # Giao diện dùng chung: popup, cài đặt, menu khay, chụp màn hình
│   └── platforms/
│       ├── base.py          # Giao diện (interface) mỗi hệ điều hành phải cài đặt
│       ├── windows/         # Win32: phím tắt, Ctrl+C, Windows OCR, MCI/SAPI, Registry
│       ├── macos/           # Quartz, ⌘C, Apple Vision, afplay/say, LaunchAgent
│       └── fallback.py      # Hệ điều hành khác (Linux, CI): chạy được nhưng tắt tính năng riêng
├── scripts/
│   ├── windows/             # setup.bat, run.bat, run_debug.bat, run_hidden.vbs, build.bat
│   ├── macos/               # setup.sh, run.sh, run_debug.sh, build.sh
│   └── release_notes.py     # Tạo nội dung trang Release từ CHANGELOG
├── packaging/macos/         # Tài nguyên đóng gói riêng của macOS (entitlements)
├── FastTranslate.spec       # Cấu hình PyInstaller dùng chung (.exe và .app)
├── tests/                   # Unit test + test tích hợp
├── docs/                    # Tài liệu
└── .github/workflows/       # ci.yml (test + build mỗi lần push), release.yml (phát hành khi gắn tag)
```

Số phiên bản chỉ khai báo ở một chỗ: `src/__init__.py`.

---

## 🚀 Chạy từ mã nguồn (dành cho nhà phát triển)

### 🍎 macOS

```bash
scripts/macos/setup.sh
```

```bash
scripts/macos/run_debug.sh
```

`scripts/macos/run.sh` chạy ngầm, không hiện log. Khi chạy từ mã nguồn, cấp quyền **Accessibility**, **Input Monitoring**, **Screen Recording** cho ứng dụng Terminal đang dùng, rồi chạy lại.

### 🪟 Windows

```powershell
scripts\windows\setup.bat
```

```powershell
scripts\windows\run_debug.bat
```

`scripts\windows\run.bat` (hoặc nhấp đúp `run_hidden.vbs`) chạy ngầm, không hiện cửa sổ console.

---

## 📦 Đóng gói & phát hành

Người dùng cuối luôn tải bản cài từ **GitHub Releases**, do CI tự build. Quy trình đầy đủ xem ở **[docs/RELEASING.md](docs/RELEASING.md)**. Tóm tắt:

1. Tăng `__version__` trong `src/__init__.py` và thêm mục `## [x.y.z]` vào `CHANGELOG.md`.
2. Merge `develop` vào `main`, rồi gắn tag `vx.y.z` và push tag.
3. Workflow `release.yml` build `.exe` (Windows) và `.dmg` (macOS), chạy thử cả hai bản, rồi tạo trang Release có đủ file cài.

Build thử trên máy mình (cả hai dùng chung `FastTranslate.spec`):

| Hệ điều hành | Lệnh | Kết quả |
| :--- | :--- | :--- |
| Windows | `scripts\windows\build.bat` | `dist\FastTranslate.exe` |
| macOS | `scripts/macos/build.sh` | `dist/FastTranslate.app`, `dist/FastTranslate-<phiên bản>-arm64.dmg` |

Ký số macOS (tuỳ chọn, cần tài khoản Apple Developer 99 USD/năm) qua biến môi trường `CODESIGN_IDENTITY` và `NOTARY_PROFILE` của `scripts/macos/build.sh`. Hiện bản phát hành **chưa ký**; người dùng mở lần đầu theo [docs/INSTALL.md](docs/INSTALL.md).

---

## 🧪 Kiểm thử tự động (Testing)

```powershell
.\.venv\Scripts\python -m unittest discover tests -v
```

macOS:

```bash
./.venv/bin/python -m unittest discover tests -v
```

---

## 🛠️ Cài đặt phím tắt & Cấu hình

File cấu hình được lưu tại: `~/.fast_translate/config.json` (trong thư mục User).
Bạn có thể tùy chỉnh các thông số:
- `"hotkey_text"`: Mặc định `"alt+d"` (trên macOS `alt` = `⌥ Option`, có thể dùng `cmd`, `ctrl`, `shift`)
- `"hotkey_ocr"`: Mặc định `"alt+shift+d"`
- `"restore_clipboard"`: `true` (khôi phục clipboard cũ) hoặc `false`
- `"auto_close_on_focus_loss"`: `true` (tự đóng khi bấm ra ngoài)
- `"target_lang"`: `"vi"` (ngôn ngữ dịch đích)
- `"check_updates"`: `true` (tự kiểm tra và thông báo khi có phiên bản mới)
