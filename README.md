# ⚡ FastTranslate - Dịch thuật nhanh trên Windows & macOS

Phần mềm dịch thuật tức thì chạy ngầm trên **Windows** và **macOS** với giao diện Dark Mode hiện đại, hỗ trợ dịch văn bản bôi đen bất kỳ đâu và chụp màn hình nhận diện chữ (OCR) dịch tự động.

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

---

## 🖥️ Nền tảng hỗ trợ

| Thành phần | Windows 10/11 | macOS 12+ (Intel & Apple Silicon) |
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

## 🚀 Cách chạy ứng dụng

### 🍎 macOS

#### Cách 1: Cài ứng dụng `FastTranslate.app` (khuyên dùng)
Mở file `FastTranslate-<phiên bản>-arm64.dmg`, rồi kéo **FastTranslate** vào **Applications**. File này tự build bằng `./build_macos.sh` (xem mục Đóng gói), hoặc tải từ artifact **FastTranslate-macOS** của GitHub Actions.

Lần đầu mở app, cấp quyền cho chính **FastTranslate** trong System Settings › Privacy & Security: **Accessibility**, **Input Monitoring**, **Screen Recording**. Bản `.app` không cần cấp quyền cho Terminal hay `python`.

> Bản build chưa ký bằng Developer ID nên Gatekeeper sẽ chặn ở lần mở đầu tiên. Chuột phải vào app › **Open** › **Open**.

#### Cách 2: Chạy từ mã nguồn

```bash
./setup_macos.sh
```

```bash
./run.sh
```

Chế độ debug (log hiện trên terminal):

```bash
./run_debug.sh
```

**Cấp quyền lần đầu** (System Settings › Privacy & Security), bật cho *Terminal* (nếu chạy bằng `run.sh`) hoặc cho file `.venv/bin/python` (khi tự khởi động cùng macOS):
- **Accessibility**: bắt phím tắt `⌥D` / `⌥⇧D` và giả lập `⌘C`.
- **Input Monitoring**: bắt phím tắt toàn cục.
- **Screen Recording**: chụp màn hình cho OCR (thiếu quyền này ảnh chụp chỉ có hình nền).

Sau khi cấp quyền, hãy thoát và chạy lại ứng dụng.

### 🪟 Windows

#### Cách 1: Chạy file `.exe` độc lập (Khuyên dùng - Không cần cài đặt Python)
Chạy trực tiếp file:
```
dist\FastTranslate.exe
```
> Có thể copy file `FastTranslate.exe` sang bất kỳ máy tính Windows nào khác để sử dụng ngay mà không cần cài đặt Python, môi trường `.venv` hay cấu hình phức tạp.

#### Cách 2: Chạy qua file script
Nhấp đúp chuột vào file **`run.bat`** trong thư mục dự án. Ứng dụng sẽ chạy ngầm không để lộ cửa sổ console.

#### Cách 3: Chạy qua dòng lệnh (Terminal)
```powershell
.\.venv\Scripts\python -m src.main
```

#### Cách 4: Chế độ Debug
```powershell
.\run_debug.bat
```

---

## 📦 Đóng gói ứng dụng

Cả hai nền tảng dùng chung file `FastTranslate.spec` (PyInstaller).

### 🪟 Windows (.exe)
```powershell
.\build.bat
```
Kết quả: `dist\FastTranslate.exe` (một file duy nhất).

### 🍎 macOS (.app + .dmg)
```bash
./build_macos.sh
```
Kết quả: `dist/FastTranslate.app` và `dist/FastTranslate-<phiên bản>-<arch>.dmg`. Script lần lượt:
1. build bằng PyInstaller (onedir, bọc thành `.app`, kèm `Info.plist` có `LSUIElement` để ẩn icon Dock);
2. ký số;
3. chạy thử bản build bằng `--smoke-test` để phát hiện module bị thiếu khi đóng gói;
4. tạo file `.dmg`.

| Biến môi trường | Tác dụng |
| :--- | :--- |
| *(không đặt gì)* | Ký **ad-hoc**: chạy được trên máy build. Mỗi lần build lại phải cấp quyền lại. Máy khác phải mở bằng chuột phải › Open. |
| `CODESIGN_IDENTITY="Developer ID Application: Tên (TEAMID)"` | Ký thật kèm hardened runtime (`packaging/macos/entitlements.plist`). Quyền đã cấp được giữ qua các lần build. |
| `NOTARY_PROFILE=<profile>` | Notarize và staple file `.dmg` qua `xcrun notarytool`. Cần `CODESIGN_IDENTITY`. Có bước này thì Gatekeeper không còn cảnh báo. |
| `TARGET_ARCH=arm64\|x86_64\|universal2` | Kiến trúc build. Mặc định là kiến trúc của Python đang dùng. `universal2` cần Python bản universal2 từ python.org. |
| `SKIP_DMG=1` | Không tạo `.dmg`. |

Ký và notarize cần tài khoản Apple Developer (99 USD/năm). Tạo profile một lần:
```bash
xcrun notarytool store-credentials fasttranslate --apple-id "<email>" --team-id "<TEAMID>"
```

### CI
Mỗi lần push, GitHub Actions build `.exe` và `.dmg`, chạy `--smoke-test` trên chính bản build, rồi đính kèm kết quả vào artifact **FastTranslate-Windows** và **FastTranslate-macOS** của lần chạy đó.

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
