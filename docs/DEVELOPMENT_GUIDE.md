# 🛠️ FastTranslate - Development Guide & Git Flow Standard

Hướng dẫn phát triển, quy chuẩn mã nguồn, quy trình Git Flow và kiểm thử tự động cho dự án FastTranslate.

---

## 1. Thiết lập môi trường phát triển (Local Setup)

### Yêu cầu tiên quyết
- **Hệ điều hành**: Windows 10 (1903 trở lên) / Windows 11 (Windows Media OCR), hoặc macOS 12 Monterey trở lên (Apple Vision OCR).
- **Python**: Phiên bản 3.10 trở lên (khuyến nghị 3.11 - 3.14).
- **Git**: Git for Windows / Git trên macOS (Xcode Command Line Tools hoặc Homebrew).

### Các bước cài đặt
```powershell
# 1. Di chuyển vào thư mục dự án
cd d:\workspace\tools\fast-translate

# 2. Tạo virtual environment (nếu chưa có)
python -m venv .venv

# 3. Kích hoạt môi trường ảo
.\.venv\Scripts\Activate.ps1

# 4. Cài đặt các thư viện phụ thuộc
pip install -r requirements.txt
```

### macOS
```bash
scripts/macos/setup.sh    # tạo .venv và cài thư viện (pyobjc tự cài nhờ environment marker)
scripts/macos/run_debug.sh # chạy có log trên terminal
```
Cấp quyền **Accessibility**, **Input Monitoring**, **Screen Recording** cho Terminal trước khi thử phím tắt / OCR.

### Mã nguồn đa nền tảng
- **Chỉ `src/platforms/` được biết đang chạy trên OS nào.** `src/core`, `src/ui`, `src/main.py` không có `if IS_MACOS` / `sys.platform`; chúng gọi `get_desktop()`, `get_ocr_backend()`... từ `src.platforms`.
- Mỗi tính năng phụ thuộc OS là một interface trong `src/platforms/base.py`. Mỗi backend (`windows/`, `macos/`, `fallback.py`) export đúng các tên trong `BACKEND_EXPORTS`.
- Import thư viện riêng của OS (`ctypes.windll`, `winreg`, `winocr`, `keyboard`, `Quartz`, `Vision`, `AppKit`, `objc`) **bên trong method**, constructor không gọi API hệ điều hành ⇒ module của mọi OS import được ở mọi nơi.
- `tests/test_backends.py` kiểm tra trên **mọi OS** rằng mọi backend cài đủ interface (thiếu method là test fail, kể cả khi bạn đang code trên OS kia).

**Thêm một tính năng phụ thuộc OS mới:**
1. Thêm interface (ABC) vào `src/platforms/base.py` và tên export vào `BACKEND_EXPORTS`.
2. Cài đặt trong `windows/`, `macos/` và `fallback.py`; export trong `__init__.py` của từng backend.
3. Thêm factory `get_xxx_backend()` trong `src/platforms/__init__.py`, gọi từ `src/core`.
4. Test logic thuần trong `tests/test_platform.py`.

---

## 2. Quy chuẩn Git Flow

Dự án áp dụng mô hình phân nhánh chuẩn **Git Flow**:

```text
main (production-ready, stable releases)
  │
  └── develop (nhánh tích hợp chính)
        ├── feature/ten-tinh-nang
        ├── bugfix/ten-loi
        └── hotfix/sua-loi-gap
```

### 2.1. Quy ước đặt tên nhánh (Branch Naming)
| Tiền tố | Mục đích | Ví dụ |
| :--- | :--- | :--- |
| `feature/` | Phát triển tính năng mới | `feature/multi-language-support`, `feature/history-panel` |
| `bugfix/` | Sửa lỗi trong quá trình phát triển | `bugfix/clipboard-encoding-issue` |
| `hotfix/` | Sửa lỗi khẩn cấp trên nhánh production | `hotfix/hotkey-conflict-on-startup` |
| `refactor/`| Tái cấu trúc mã nguồn không đổi tính năng | `refactor/ocr-worker-threading` |
| `docs/` | Cập nhật tài liệu kỹ thuật | `docs/update-architecture-diagram` |

### 2.2. Quy ước thông điệp Commit (Conventional Commits)
Định dạng: `<type>(<scope>): <mô tả ngắn>`

Các loại `<type>`:
- **`feat`**: Tính năng mới (new feature).
- **`fix`**: Sửa lỗi (bug fix).
- **`docs`**: Thay đổi hoặc bổ sung tài liệu.
- **`style`**: Định dạng code, dấu cách, format không ảnh hưởng logic.
- **`refactor`**: Tái cấu trúc code (không sửa bug cũng không thêm feat).
- **`perf`**: Cải thiện hiệu năng (performance improvement).
- **`test`**: Bổ sung hoặc sửa đổi unit/integration test.
- **`chore`**: Cập nhật build script, cấu hình tooling, dependencies.

**Ví dụ:**
```bash
git commit -m "feat(ui): add pin button and copy translation shortcut"
git commit -m "fix(hotkey): resolve keyboard hook collision with other desktop apps"
git commit -m "docs: add architecture and troubleshooting guides"
```

---

## 3. Chạy ứng dụng trong quá trình phát triển

### Chế độ Debug (Có cửa sổ log trực quan)
Chạy bằng file batch:
```powershell
scripts\windows\run_debug.bat
```
Hoặc qua Python trực tiếp:
```powershell
.\.venv\Scripts\python -m src.main --debug
```

### Chế độ chạy ngầm (Silent mode)
```powershell
wscript scripts\windows\run_hidden.vbs
```

---

## 4. Kiểm thử tự động (Testing)

Trước khi commit hoặc merge code, luôn chạy bộ kiểm thử để đảm bảo không phát sinh regression:

```powershell
# Chạy toàn bộ test suite
.\.venv\Scripts\python -m unittest discover tests -v

# Chạy riêng bài test bằng chứng (Evidence tests)
.\.venv\Scripts\python -m unittest tests/test_evidence.py -v

# Chạy test module OCR
.\.venv\Scripts\python -m unittest tests/test_ocr.py -v

# Chạy test module dịch thuật
.\.venv\Scripts\python -m unittest tests/test_translator.py -v
```

---

### Đóng gói (PyInstaller)
- `FastTranslate.spec` dùng chung: trên Windows build ra một file `.exe`; trên macOS build kiểu onedir rồi bọc thành `.app` qua `BUNDLE`, kèm `Info.plist`, icon `.icns` sinh từ `assets/icon.png` và entitlements trong `packaging/macos/`.
- Thêm một module chỉ được import lúc chạy (lazy import, `importlib`) thì phải khai báo trong `hiddenimports` của spec. Nếu quên, CI sẽ báo lỗi ở bước `--smoke-test`.
- `python src/main.py --smoke-test` (hoặc chạy file thực thi đã build kèm `--smoke-test`) kiểm tra việc import và khởi tạo mọi backend và widget mà không hiện giao diện. Kết quả ghi ra `$FASTTRANSLATE_SMOKE_REPORT` nếu biến này được đặt, ngược lại in ra stdout.

### CI (GitHub Actions)
File `.github/workflows/ci.yml` chạy trên **Windows, macOS và Ubuntu** cho mỗi push / pull request:
- **build-windows** chạy đúng các script dành cho lập trình viên: `scripts\windows\setup.bat`, rồi `build.bat`. Sau đó mở app qua `run.bat` và `run_hidden.vbs`, chờ `app.log` ghi `Entering main Qt event loop` để chắc các script tìm đúng thư mục gốc.
- **build-macos / build-windows**: build `.app`/`.dmg` và `.exe`, chạy `--smoke-test` trên chính bản build, rồi tải lên artifact.
- **Unit & contract tests** (bắt buộc pass): `python -m unittest tests.test_platform tests.test_backends -v`
- **Integration tests** (chỉ tham khảo, không chặn merge): OCR thật + gọi API dịch qua internet.

Chạy giống CI ở máy local:
```bash
QT_QPA_PLATFORM=offscreen python -m unittest tests.test_platform tests.test_backends -v
```

---

## 5. Quy trình hoàn thiện một Feature / Bugfix

1. Checkout từ `develop`:
   ```bash
   git checkout develop
   git pull origin develop
   git checkout -b feature/<feature-name>
   ```
2. Thực hiện thay đổi code, cập nhật tài liệu liên quan nếu thay đổi kiến trúc/flow.
3. Viết và chạy unit tests để xác minh tính năng.
4. Commit theo chuẩn Conventional Commits.
5. Merge về `develop` hoặc tạo Pull/Merge Request.
