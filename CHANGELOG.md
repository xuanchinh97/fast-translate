# 📋 Changelog - FastTranslate

Mọi thay đổi đáng chú ý của dự án FastTranslate sẽ được ghi nhận tại file này.
Định dạng tuân theo [Keep a Changelog](https://keepachangelog.com/en/1.0.0/) và phiên bản tuân theo [Semantic Versioning](https://semver.org/).

---

## [1.3.0] - 2026-11-28

### Changed
- **Tái cấu trúc lớp trừu tượng nền tảng** `src/platforms/`:
  - Interface (ABC) trong `base.py`: `HotkeyBackend`, `InputBackend`, `OCRBackend`, `AutostartBackend`, `DesktopBackend`.
  - Mỗi OS một package: `windows/`, `macos/`, cùng `fallback.py` (no-op cho Linux/CI). Factory chọn backend theo `sys.platform`.
  - `src/core` thành facade dùng chung (chuyển thread + debounce phím tắt, đọc clipboard, gộp dòng OCR); `src/ui` và `main.py` không còn code riêng của macOS.
- Logger tách ra `src/logger.py` (trước đây các module phải `from src.main import log`, làm `main.py` bị import lại).
- Khóa cấu hình `autostart_with_windows` đổi thành `autostart` (tự động chuyển đổi cấu hình cũ).
- Thông báo thiếu quyền liệt kê cụ thể quyền còn thiếu (Accessibility, Screen Recording).

### Added
- CI GitHub Actions trên Windows, macOS và Ubuntu (`.github/workflows/ci.yml`).
- `tests/test_backends.py`: contract test interface cho mọi backend trên mọi OS, test facade với backend giả, smoke test backend thật.

### Removed
- `src/core/platform_utils.py` (thay bằng `src/platforms/`).

---

## [1.2.0] - 2026-11-28

### Added
- **Hỗ trợ macOS** (12+, Intel & Apple Silicon):
  - Phím tắt toàn cục qua Quartz `CGEventTap` (`⌥D`, `⌥⇧D`), chặn ký tự `∂` lọt vào ứng dụng đang mở.
  - Lấy chữ bôi đen bằng giả lập `⌘C` (CGEvent).
  - OCR offline qua Apple Vision (`VNRecognizeTextRequest`).
  - Tự khởi động qua LaunchAgent `~/Library/LaunchAgents/com.fasttranslate.app.plist`.
  - Chạy dạng ứng dụng thanh menu (không có icon Dock), overlay chụp màn hình phủ cả menu bar / app full-screen.
  - Script `setup_macos.sh`, `run.sh`, `run_debug.sh`.
- Module `src/core/platform_utils.py` gom phần phát hiện nền tảng và helper riêng cho từng OS.
- Bộ test `tests/test_platform.py` (chạy được trên mọi OS).

### Changed
- `requirements.txt` dùng environment marker: `winocr`, `keyboard` chỉ cài trên Windows; `pyobjc-*` chỉ cài trên macOS.
- Snipping tool cắt ảnh theo pixel vật lý (hỗ trợ màn hình Retina / HiDPI) cho OCR chính xác hơn.
- Font giao diện dùng font hệ thống của từng OS (Segoe UI / SF Pro).

### Fixed
- Lỗi `UnboundLocalError` khi cả hai máy chủ dịch đều lỗi khiến popup không hiện thông báo lỗi.

---

## [1.1.0] - 2026-10-09

### Added
- Khởi tạo quản lý mã nguồn chuẩn Git Flow và Conventional Commits.
- Bổ sung hệ thống tài liệu theo dõi luồng phát triển:
  - `docs/ARCHITECTURE.md`: Thiết kế kiến trúc và sơ đồ luồng dữ liệu (Data Flows).
  - `docs/DEVELOPMENT_GUIDE.md`: Quy chuẩn Git Flow, branch naming, commit message và hướng dẫn test.
  - `docs/TROUBLESHOOTING.md`: Cẩm nang xử lý sự cố phím tắt, icon tray, autostart và OCR.
- Bộ kiểm thử tự động xác minh tính năng `tests/test_evidence.py`.
- Tùy chọn icon độ phân giải cao đa kích thước (`assets/icon.ico`).

### Changed
- Cập nhật cơ chế đăng ký phím tắt toàn cục giảm thiểu xung đột.
- Chuẩn hóa cấu hình khởi động cùng Windows với working directory tường minh.

---

## [1.0.0] - 2026-10-06

### Added
- Tính năng dịch văn bản bôi đen qua phím tắt mặc định `Alt + D`.
- Cơ chế bảo toàn và khôi phục nội dung Clipboard người dùng.
- Tính năng dịch vùng chụp màn hình qua Windows Media OCR (`Alt + Shift + D`).
- Giao diện Popup Dark mode bo góc tự định vị thông minh gần con trỏ chuột.
- Các nút chức năng trên Popup: Ghim (Pin), Sao chép (Copy), Đóng tự động khi mất focus.
- Biểu tượng khay hệ thống (System Tray) quản lý cấu hình và thoát ứng dụng.
- Lưu trữ cấu hình người dùng tại `~/.fast_translate/config.json`.
- Script khởi động chạy ngầm `fast_translate.vbs` và `run.bat`.
