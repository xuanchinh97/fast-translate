# 🔍 FastTranslate - Troubleshooting & Known Issues Guide

Tổng hợp các sự cố thường gặp trong quá trình vận hành FastTranslate trên Windows và macOS, nguyên nhân cốt lõi và phương pháp khắc phục.

---

## 1. Sự cố: Phím tắt (`Alt + D` hoặc `Alt + Shift + D`) không phản hồi

### Triệu chứng
Bấm tổ hợp phím nhưng không thấy popup dịch xuất hiện hoặc màn hình chụp không kích hoạt.

### Nguyên nhân và cách xử lý

#### A. Trùng lặp tiến trình chạy ngầm (Orphan Processes)
- **Nguyên nhân**: Một phiên làm việc cũ của `python.exe` hoặc `pythonw.exe` đang chạy ngầm và giữ hook bàn phím cũ, khiến phiên mới không đăng ký được hotkey.
- **Cách xử lý**:
  Mở PowerShell hoặc Task Manager và tắt các tiến trình Python cũ:
  ```powershell
  Get-Process python*, pythonw* | Stop-Process -Force
  ```
  Sau đó khởi động lại ứng dụng bằng `scripts\windows\run.bat` hoặc `scripts\windows\run_debug.bat`.

#### B. Xung đột cấp quyền ứng dụng (Windows UIPI - User Interface Privilege Isolation)
- **Nguyên nhân**: Nếu bạn đang focus vào một ứng dụng chạy dưới quyền **Administrator** (ví dụ: Task Manager, Command Prompt Admin, Registry Editor), Windows sẽ chặn các sự kiện phím tắt từ ứng dụng cấp User thông thường.
- **Cách xử lý**: Chạy FastTranslate với quyền Administrator nếu bạn thường xuyên thao tác trên các cửa sổ hệ thống Admin.

#### C. Xung đột phím tắt với ứng dụng khác
- **Nguyên nhân**: Phím `Alt + D` là phím tắt mặc định để chuyển con trỏ vào thanh địa chỉ trên Google Chrome / Microsoft Edge / File Explorer.
- **Cách xử lý**: Đảm bảo module `hotkey_listener.py` bắt sự kiện phím toàn cục chuẩn xác hoặc đổi phím tắt trong `~/.fast_translate/config.json` (ví dụ: `ctrl+shift+x`, `alt+q`...).

---

## 2. Sự cố: Không thấy Tray Icon ở góc màn hình

### Triệu chứng
Ứng dụng đã chạy nhưng không thấy biểu tượng chữ **T** ở góc dưới bên phải màn hình.

### Nguyên nhân và cách xử lý
- **Khay hệ thống bị ẩn (Overflow Menu)**: Windows mặc định gom các biểu tượng mới vào menu mũi tên `^` ở Taskbar. Nhấp vào mũi tên `^` để kiểm tra và kéo biểu tượng chữ **T** ra ngoài Taskbar chính.
- **Định dạng Icon**: Windows Tray Icon yêu cầu file `.ico` chứa các kích thước chuẩn: `16x16`, `24x24`, `32x32`, `48x48`. File `assets/icon.ico` đã được tích hợp đầy đủ các độ phân giải này.

---

## 3. Sự cố: Tính năng khởi động cùng Windows không hoạt động sau khi restart

### Triệu chứng
Khởi động lại máy tính nhưng ứng dụng không tự bật, phải chạy lệnh thủ công.

### Nguyên nhân và cách xử lý
- **Sai thư mục làm việc (Working Directory)**: Khi Windows kích hoạt một script từ thư mục `shell:startup`, thư mục làm việc mặc định thường là `C:\Windows\System32` thay vì thư mục dự án `fast-translate`.
- **Cách xử lý**:
  Tự khởi động dùng khoá Registry `HKCU\Software\Microsoft\Windows\CurrentVersion\Run` (giá trị `FastTranslate`), trỏ tới `FastTranslate.exe` (bản cài) hoặc `.venv\Scripts\pythonw.exe src\main.py` (chạy từ mã nguồn); `main.py` tự chuyển thư mục làm việc về thư mục dự án.
  Kiểm tra: bấm `Win + R`, gõ `regedit`, mở khoá trên. Nếu đã di chuyển file `.exe`, tắt rồi bật lại mục *Khởi động cùng Windows* trong menu khay để cập nhật đường dẫn.

---

## 4. Sự cố: Dịch OCR bị chậm hoặc thông báo "⏳ Vui lòng chờ..." quá lâu

### Triệu chứng
Sau khi quét vùng màn hình, popup hiện thông báo chờ lâu mới ra kết quả.

### Nguyên nhân và cách xử lý
- **Tác vụ đồng bộ trên Main Thread**: Đã được giải quyết bằng việc bọc quá trình OCR và Translation trong worker riêng biệt.
- **Đường truyền Internet**: Bản dịch sử dụng API Google Translate trực tuyến. Nếu mạng chập chờn, thời gian phản hồi có thể lâu hơn bình thường.
- **Vùng chọn quá nhỏ hoặc mờ**: Windows OCR hoạt động tối ưu với văn bản rõ nét và độ cao ký tự tối thiểu từ 15-20 pixels. Tránh quét vùng quá mờ hoặc chỉ chứa các đường viền đồ họa không có ký tự.

---

## 5. macOS: Phím tắt `⌥D` không phản hồi / không lấy được chữ bôi đen

### Nguyên nhân và cách xử lý
- **Thiếu quyền Accessibility / Input Monitoring**: macOS chặn `CGEventTap` và giả lập phím `⌘C` nếu ứng dụng chưa được cấp quyền. Log sẽ có dòng `CGEventTapCreate failed`.
  - Mở **System Settings › Privacy & Security › Accessibility** và **Input Monitoring**, bật cho *Terminal* (khi chạy `scripts/macos/run.sh`) hoặc cho file `.venv/bin/python` (khi chạy qua LaunchAgent).
  - Quyền được gắn theo từng binary: nếu tạo lại `.venv` hoặc nâng cấp Python, cần cấp quyền lại.
  - Thoát hoàn toàn FastTranslate rồi chạy lại sau khi cấp quyền.
- **Xung đột phím**: Một số ứng dụng/bộ gõ (ví dụ bộ gõ tiếng Việt) dùng `⌥` cho tổ hợp riêng. Đổi phím trong `~/.fast_translate/config.json`, ví dụ `"hotkey_text": "ctrl+cmd+d"`.
- **Tiến trình cũ còn chạy**:
  ```bash
  pkill -f "src/main.py"
  ```

## 6. macOS: OCR chỉ thấy hình nền / không thấy cửa sổ ứng dụng

- **Thiếu quyền Screen Recording**: Bật **System Settings › Privacy & Security › Screen Recording** cho Terminal hoặc `.venv/bin/python`, sau đó khởi động lại ứng dụng.
- Trên macOS, overlay chụp màn hình hoạt động trên **màn hình đang chứa con trỏ chuột** (macOS không cho một cửa sổ trải trên nhiều màn hình).

## 7. macOS: Không tự khởi động cùng macOS

- Kiểm tra file `~/Library/LaunchAgents/com.fasttranslate.app.plist` tồn tại (bật/tắt qua menu "Khởi động cùng macOS").
- Kiểm tra thủ công:
  ```bash
  launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/com.fasttranslate.app.plist
  ```
- Nếu di chuyển thư mục dự án, tắt rồi bật lại tùy chọn để plist trỏ tới đường dẫn mới.

---

## 8. macOS: Bản `FastTranslate.app` — Gatekeeper chặn / mất quyền sau khi cập nhật

- **"FastTranslate can't be opened because Apple cannot check it…"**: bản build chưa được notarize. Chuột phải vào app › **Open** › **Open** (chỉ cần làm lần đầu), hoặc:
  ```bash
  xattr -dr com.apple.quarantine /Applications/FastTranslate.app
  ```
- **Phím tắt ngừng hoạt động sau khi build hoặc cập nhật app**: macOS gắn quyền Accessibility, Input Monitoring và Screen Recording theo chữ ký của app. Bản ký ad-hoc đổi chữ ký sau mỗi lần build, nên quyền cũ không còn khớp. Vào System Settings › Privacy & Security, xóa **FastTranslate** khỏi từng danh sách (nút `−`), thêm lại, rồi mở lại app. Ký bằng Developer ID (`CODESIGN_IDENTITY`) thì không gặp lỗi này.
- **Không tự khởi động cùng macOS**: nếu app được mở thẳng từ file `.dmg` hoặc từ thư mục Downloads (Gatekeeper chạy app từ một bản sao tạm, gọi là App Translocation), FastTranslate cố ý không tạo LaunchAgent, vì đường dẫn đó sẽ mất. Kéo app vào **Applications**, mở lại, rồi bật lại "Khởi động cùng macOS".
- **Kiểm tra nhanh bản build**:
  ```bash
  /Applications/FastTranslate.app/Contents/MacOS/FastTranslate --smoke-test
  ```
  Lệnh này in ra báo cáo JSON. Mục nào có `"ok": false` kèm traceback là module bị thiếu khi đóng gói.
