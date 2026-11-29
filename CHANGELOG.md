# 📋 Changelog - FastTranslate

Mọi thay đổi đáng chú ý của dự án FastTranslate sẽ được ghi nhận tại file này.
Định dạng tuân theo [Keep a Changelog](https://keepachangelog.com/en/1.0.0/) và phiên bản tuân theo [Semantic Versioning](https://semver.org/).

---

## [Unreleased]

### Added
- Giấy phép **MIT** (`LICENSE`) và `THIRD_PARTY_NOTICES.md` (PySide6/Qt LGPL-3.0, certifi MPL-2.0...).
- Tài liệu cho cộng đồng: `README.md` tiếng Anh + `README.vi.md`, `CONTRIBUTING.md`, `SECURITY.md` (kèm danh sách dữ liệu gửi qua mạng), `CODE_OF_CONDUCT.md`; mẫu issue/PR; Dependabot.
- Menu khay hiện số phiên bản.
- **Chọn dịch vụ dịch** (`fast_translate/core/translation/`): Google (web), MyMemory, **DeepL** (API chính thức, cần key) và **LibreTranslate** (mã nguồn mở, tự host được). Cấu hình qua `translation_provider`, `translation_fallbacks`, `deepl_api_key`, `libretranslate_url`, `libretranslate_api_key`; dịch vụ lỗi thì tự chuyển sang dịch vụ tiếp theo, dịch vụ chưa cấu hình được bỏ qua. Bản dịch cho biết dịch vụ nào đã dịch (`TranslationResult.provider`).
- **Cài đặt › Dịch vụ dịch**: chọn dịch vụ chính, nhập DeepL API key hoặc server LibreTranslate, bật/tắt tự chuyển sang dịch vụ miễn phí khi lỗi, nút **Kiểm tra** dịch thử bằng giá trị chưa lưu. Không cho lưu khi dịch vụ chọn còn thiếu key/URL; lưu xong áp dụng ngay, không cần khởi động lại.
- Lệnh `fast-translate` / `python -m fast_translate` sau khi `pip install -e .`.

### Changed
- Cấu trúc package chuẩn Python: `src/fast_translate/` (trước đây package tên `src`), `pyproject.toml` thay `requirements.txt`, bỏ mọi chỗ chèn `sys.path`.
- Spec PyInstaller chuyển vào `packaging/fast_translate.spec`; icon nằm trong package (`fast_translate/assets`).
- Log luôn ở `~/.fast_translate/app.log` (cả khi chạy từ mã nguồn); đặt `FASTTRANSLATE_LOG_FILE` để đổi.
- Import không còn tác dụng phụ (cấu hình, OCR, TTS được khởi tạo ở lần dùng đầu).
- Test chia `tests/unit` / `tests/integration`, chạy bằng pytest; CI chạy thêm `ruff`.
- `docs/DEVELOPMENT_GUIDE.md` gộp vào `CONTRIBUTING.md`.

### Fixed
- Test chạy với thư mục home tạm: không còn đọc/ghi đè `~/.fast_translate/config.json` thật của người chạy test.

### Removed
- Dependency không dùng: `pynput`, `deep-translator` (và `bs4` trong spec).

## [1.7.0] - 2026-11-28

### Added
- **Hỗ trợ macOS** (12+, Apple Silicon) với đầy đủ tính năng của bản Windows 1.6.3:
  - Phím tắt toàn cục qua Quartz `CGEventTap` (`⌥D`, `⌥⇧D`), chặn ký tự `∂` lọt vào ứng dụng đang mở.
  - Lấy chữ bôi đen bằng giả lập `⌘C`, phát hiện chữ mới qua `NSPasteboard.changeCount` (không xóa clipboard của người dùng).
  - OCR offline qua Apple Vision, dùng chung tiền xử lý ảnh 3 lượt (gốc / tăng tương phản / đảo màu).
  - Đọc to (TTS): phát mp3 bằng `afplay`, giọng offline bằng `say` (tự chọn giọng theo ngôn ngữ), nút ⏹ Dừng ngắt ngay.
  - Tự khởi động qua LaunchAgent `~/Library/LaunchAgents/com.fasttranslate.app.plist`.
  - Ứng dụng thanh menu (không có icon Dock); overlay chụp màn hình phủ cả menu bar / app full-screen; cắt ảnh theo pixel vật lý (Retina).
  - Hộp thoại Cài đặt: ghi phím tắt đúng ⌘ / ⌃ trên macOS (Qt đảo Control/Meta), hiển thị ký hiệu ⌥⇧⌘.
- **Lớp trừu tượng nền tảng** `src/platforms/` (`base.py` + `windows/`, `macos/`, `fallback.py`): `HotkeyBackend`, `InputBackend` (phím copy + clipboard), `OCRBackend`, `AudioBackend`, `AutostartBackend`, `DesktopBackend`. `src/core`, `src/ui`, `main.py` không còn code riêng của OS nào.
- CI GitHub Actions trên Windows, macOS và Ubuntu; contract test cho mọi backend (`tests/test_backends.py`, `tests/test_platform.py`).
- **Đóng gói macOS**: `scripts/macos/build.sh` tạo `dist/FastTranslate.app` (menu-bar app, `LSUIElement`, icon `.icns`, bundle id `com.fasttranslate.app`) và `.dmg`. Mặc định ký ad-hoc; có thể ký Developer ID kèm hardened runtime và notarize qua `CODESIGN_IDENTITY` / `NOTARY_PROFILE`. `FastTranslate.spec` dùng chung cho Windows và macOS.
- Chế độ `--smoke-test` (`src/selftest.py`): kiểm tra import và khởi tạo mọi backend và widget trên chính bản build.
- CI build `.exe` và `.dmg`, chạy smoke test trên bản build và tải lên artifact.
- **Phát hành qua GitHub Releases**: gắn tag `vX.Y.Z` là workflow `release.yml` tự build `.exe` + `.dmg`, chạy thử, và tạo trang Release kèm hướng dẫn cài đặt (`scripts/release_notes.py` lấy nội dung từ CHANGELOG). Quy trình: `docs/RELEASING.md`.
- **Thông báo bản mới**: app kiểm tra GitHub Releases sau khi khởi động (và khi bấm *🔄 Kiểm tra cập nhật* trong menu); có bản mới thì hiện thông báo và mục *⬇️ Tải bản mới* mở thẳng file cài cho đúng hệ điều hành. Bật/tắt trong Cài đặt (`check_updates`).
- `docs/INSTALL.md`: hướng dẫn cài đặt cho người dùng cuối (Windows SmartScreen, macOS *Open Anyway*, cấp quyền).
- `scripts/windows/setup.bat` tạo `.venv` và cài thư viện trên Windows.
- `.gitattributes` cố định ký tự xuống dòng (`.bat`/`.vbs` CRLF, còn lại LF) để checkout trên Windows không bị đánh dấu sửa toàn bộ file.

### Changed
- Script chạy / build gom vào `scripts/windows/` và `scripts/macos/` (trước đây nằm ở thư mục gốc). `fast_translate.vbs` trùng chức năng `run_hidden.vbs` nên được bỏ.
- Logic lấy chữ bôi đen đa tầng (phím copy → WM_COPY → theo dõi bộ đếm clipboard) chuyển thành code dùng chung; phần Win32 nằm trong `src/platforms/windows/input.py`.
- Bắt phím tắt Windows (RegisterHotKey + `QAbstractNativeEventFilter` + hook `keyboard` suppress) chuyển vào `src/platforms/windows/hotkey.py`.
- Logger tách ra `src/logger.py` (hỗ trợ bản build PyInstaller).
- Khóa cấu hình `autostart_with_windows` đổi thành `autostart` (tự chuyển đổi cấu hình cũ).
- Nút **Sao chép** trên popup ghi clipboard qua `InputBackend` thay vì gọi `pyperclip` trực tiếp. Backend mặc định dùng clipboard của Qt khi `pyperclip` không có công cụ hệ thống.
- macOS: không tạo LaunchAgent khi app đang chạy từ `.dmg` hoặc từ bản sao tạm của Gatekeeper (App Translocation).
- `src.__version__` cập nhật thành `1.7.0` (dùng cho `Info.plist` và tên file `.dmg`).
- `requirements.txt` dùng environment marker: `winocr`, `keyboard` chỉ cài trên Windows; `pyobjc-*` chỉ cài trên macOS.

### Fixed
- Bản build (đặc biệt `.app` macOS): HTTPS dùng bộ CA của `certifi` đóng gói kèm app (`src/core/net.py`) thay vì đường dẫn chứng chỉ của máy build, tránh lỗi `CERTIFICATE_VERIFY_FAILED` khi dịch, đọc to online và kiểm tra cập nhật. Nếu người dùng đặt `SSL_CERT_FILE`/`SSL_CERT_DIR` thì vẫn dùng giá trị đó. Smoke test kiểm tra thêm việc nạp chứng chỉ CA.
- Test widget không gọi mạng nữa và hủy popup trên luồng giao diện (sửa lỗi segfault ngẫu nhiên trên macOS CI).
- macOS: log `Backend MacHotkeyBackend started` giờ báo đúng kết quả thật: `start()` chờ thread tạo event tap xong và trả về `False` khi `CGEventTapCreate` thất bại (thiếu quyền Accessibility).
- CI Ubuntu: cài thêm `libpulse0` (thư viện mà `PySide6.QtTextToSpeech` cần). Bỏ qua test giọng đọc offline trên OS không có giọng hệ thống.

---

## [1.6.3] - 2026-10-29

### Fixed
- **Khắc phục triệt để lỗi khi dán (paste) nội dung bị pending 'Đang dịch...' chờ tương tác mới hoàn tất (Instant Paste Translation & DWM Repaint Fix)**:
  - **Kích hoạt dịch tức thì khi Paste**: Bắt sự kiện `insertFromMimeData` trên ô nhập liệu, bỏ qua độ trễ 600ms của debounce gõ phím thông thường và kích hoạt dịch ngay sau 40ms.
  - **Chuẩn hóa ký tự xuống dòng (`\r\n` vs `\n`)**: Khắc phục lỗi so sánh chuỗi gốc (`result.original != current_text`) khi dán văn bản nhiều dòng từ clipboard Windows làm hệ thống âm thầm hủy kết quả và treo ở trạng thái 'Đang dịch...'.
  - **Định danh phiên bản tác vụ (`req_id`)**: Quản lý từng lượt dịch bằng `req_id`, đảm bảo kết quả của tác vụ mới nhất luôn được hiển thị chính xác.
  - **Bảo toàn vòng đời Signal & QRunnable**: Đặt `setAutoDelete(False)` và lưu trữ tham chiếu tác vụ, ngăn chặn Qt C++ thu hồi bộ nhớ sớm làm đứt gãy kết nối signal `finished` giữa worker thread và main UI thread.
  - **Ép buộc vẽ lại giao diện (Immediate DWM Repaint)**: Gọi `target_edit.update()`, `card.update()` và `QApplication.processEvents()` ngay khi có kết quả dịch, giải quyết triệt để lỗi Windows DWM không vẽ lại vùng cửa sổ trong suốt cho đến khi người dùng di chuột/tác động vào input.
  - **Tối ưu hóa khả năng truy xuất Clipboard Windows**: Tăng số lần thử lại (`retry` lên 25 lần) khi mở clipboard tránh tranh chấp với các tiến trình chạy ngầm khác.
  - Bổ sung unit test `test_paste_triggers_instant_translation`, nâng tổng số test cases lên **48/48 tests pass 100%**.

---

## [1.6.2] - 2026-10-29

### Changed
- **Chuẩn hóa hành vi mở cửa sổ dịch khi không có văn bản bôi đen (Empty Selection Handling)**:
  - **Loại bỏ cơ chế lấy lại nội dung Clipboard cũ**: Khi bấm phím tắt `Alt + D` mà không bôi đen text nào, hệ thống không còn tự động điền lại nội dung của lần copy trước từ clipboard vào ô input.
  - **Ô nhập liệu văn bản gốc để rỗng**: Ô input mở ra hoàn toàn trống, sẵn sàng cho việc nhập liệu mới theo đúng hành vi kỳ vọng của người dùng.
  - **Tự động Focus ngay vào ô nhập liệu**: Ép quyền cửa sổ nổi (`SetForegroundWindow`) và tự động focus con trỏ bàn phím nhấp nháy ngay trong ô văn bản gốc, người dùng có thể gõ nội dung cần dịch tức thì mà không cần dùng chuột nhấp vào ô.
  - Cập nhật bộ unit tests (`test_get_selected_text_returns_empty_when_no_selection` và `test_get_selected_text_captures_when_selection_copied`), nâng tổng số test cases lên **47/47 tests pass 100%**.

---

## [1.6.1] - 2026-10-21

### Fixed
- **Sửa triệt để lỗi bấm nút '⏹ Dừng' nhưng âm thanh vẫn phát (Immediate Audio Playback Cancellation)**:
  - **Khắc phục giới hạn Windows MCI**: Lệnh `play ... wait` trước đây chặn luồng worker cho tới khi phát hết đoạn âm thanh; do MCI có cơ chế thiết bị cục bộ theo luồng (Thread-Local device affinity), lệnh `stop` từ luồng giao diện chính (UI Thread) bị hệ thống trả về mã lỗi 263 (`MCIERR_INVALID_DEVICE_NAME`) và không thể dừng phát.
  - **Chuyển sang cơ chế Non-Blocking Polling Loop**: Đổi sang lệnh `play` không chờ kèm vòng lặp kiểm tra siêu nhạy (chu kỳ 40ms) theo dõi cờ phát âm `is_active`. Khi người dùng bấm nút `⏹ Dừng`, chính luồng worker tự động nhận diện và gọi lệnh `stop` + `close` thiết bị trong <40ms, ngắt âm thanh ngay lập tức mà không có bất kỳ độ trễ nào.
  - **Hỗ trợ ngắt tiến trình phát âm ngoại tuyến (Offline Voice Fallback)**: Quản lý tiến trình PowerShell / SAPI thông qua `subprocess.Popen`, cho phép gửi tín hiệu hủy (`terminate`) lập tức nếu người dùng bấm dừng.
  - **Phòng vệ trực quan ở giao diện**: Bổ sung cơ chế bảo vệ nếu nút đang ở nhãn `⏹ Dừng` thì click chuột chắc chắn dừng phát âm và lập tức đổi giao diện về `🔊 Đọc`.
  - Bổ sung unit test `test_stop_button_immediately_stops_speech_and_resets_ui`, nâng tổng số test cases lên **46/46 tests pass 100%**.

---

## [1.6.0] - 2026-10-21

### Added
- **Nâng cấp toàn diện trải nghiệm người dùng (UX) cho cửa sổ Fast Translate**:
  - **Tách biệt thông báo lỗi và Thử lại trực quan**: Khi gặp sự cố mạng hoặc dịch thất bại, thông báo lỗi kèm biểu tượng cảnh báo rõ ràng xuất hiện tại khung kết quả; nút `↻ Thử lại` được đưa xuống thanh công cụ dưới cùng thay vì đặt cạnh nhãn nguồn, giúp luồng thao tác thuận tự nhiên.
  - **Cải thiện trạng thái rỗng (Empty State)**: Khi bấm `Alt + D` mà chưa bôi đen chữ, ô kết quả giữ nền mờ tinh gọn với placeholder gợi ý, không nhồi nhét chữ lỗi; thanh trạng thái hướng dẫn nhẹ nhàng: *"Chưa phát hiện chữ bôi đen. Nhập vào ô trên để dịch"*.
  - **Phản hồi sao chép trực quan (Copy Feedback & State)**: Nút `📋 Sao chép` tự động vô hiệu hóa (disabled) khi ô kết quả rỗng hoặc đang lỗi; khi sao chép thành công, nút chuyển ngay sang màu xanh lá `✓ Đã chép!` và tự động hoàn trả sau 1.5 giây.
  - **Điều hướng bàn phím toàn diện**:
    - `Ctrl + Shift + C` (hoặc `Ctrl + C` ngoài ô input): Sao chép nhanh kết quả dịch sang Clipboard.
    - `Ctrl + T` hoặc `Alt + S`: Hoán đổi nhanh chiều dịch (Auto ➔ Vi sang Vi ➔ En và ngược lại), tự động hoán đổi nội dung 2 ô.
    - `Ctrl + Enter`: Dịch ngay lập tức mà không cần chờ debounce 600ms.
    - `Esc`: Đóng cửa sổ nhanh.
  - **Đánh dấu trực quan cặp ngôn ngữ đang chọn**: Menu chọn ngôn ngữ hiển thị dấu tích `✓` ở cặp ngôn ngữ hiện tại giúp người dùng dễ dàng nhận biết chiều dịch đang kích hoạt.
  - **Tự động co giãn kích thước cửa sổ theo độ dài nội dung**: Cửa sổ dịch tự động mở rộng chiều cao một cách mượt mà khi văn bản dài (>150 ký tự), tránh cảm giác chật chội và giảm thiểu phải cuộn trang.
  - Bổ sung 3 unit tests mới cho luồng UX (`test_empty_state_display`, `test_copy_button_state_and_visual_feedback`, `test_keyboard_navigation_shortcuts`), nâng tổng số test cases lên **45/45 tests pass 100%**.

---

## [1.5.4] - 2026-10-21

### Added
- **Nút phát âm chuyển đổi linh hoạt (Toggle Play / Stop - 🔊 Đọc ⇄ ⏹ Dừng)**:
  - Khi người dùng bấm 🔊 Đọc ở văn bản gốc hoặc bản dịch, nút tương ứng lập tức chuyển thành **⏹ Dừng** với màu cảnh báo trực quan (#ef4444).
  - Bấm vào ⏹ Dừng sẽ dừng phát âm thanh ngay lập tức (cả âm thanh cục bộ lẫn qua mạng).
  - Tự động hoàn trả về trạng thái 🔊 Đọc ban đầu khi hoàn thành phát âm xong toàn bộ văn bản hoặc khi đóng popup.
  - Bổ sung 2 unit test 	est_tts_button_toggle_to_stop_source và 	est_tts_button_toggle_to_stop_target, nâng tổng số test cases lên **42/42 tests pass 100%**.

---

## [1.5.3] - 2026-10-21

### Fixed
- **Sửa lỗi phát âm văn bản dài (TTS Long Text Chunking)**:
  - Khắc phục hiện tượng văn bản dài (tiếng Anh hoặc tiếng Việt) bị cắt ngang/dừng đột ngột chỉ sau một đoạn ngắn do giới hạn độ dài ký tự của endpoint Google TTS (`q=...`).
  - Triển khai thuật toán phân đoạn thông minh `split_text_into_chunks()` tách văn bản tự nhiên theo ranh giới câu (`. ! ? ; \n`) và từ ngữ (<180 ký tự), phát tuần tự toàn bộ các đoạn qua Windows MCI (`winmm.dll`) mà không bị mất chữ hay đứt quãng.
  - Tích hợp kiểm soát vòng đời và ngắt phát âm (`generation tracking`), dừng ngay lập tức mọi đoạn âm thanh đang phát khi người dùng bấm dừng hoặc đóng popup.
- **Sửa triệt để sự cố đọc nhầm nội dung nút Đọc bản dịch (TTS Target Playback)**:
  - Tách biệt rõ ràng tiến trình của ứng dụng cũ còn chạy ngầm, bảo đảm nút `🔊 Đọc` ở footer luôn phát âm chính xác 100% văn bản dịch tiếng Việt sang âm thanh tiếng Việt bản ngữ, và nút `🔊 Đọc` ở header luôn phát âm chính xác văn bản gốc.
  - Bổ sung các unit test chuyên biệt `test_split_text_into_chunks_long_english`, `test_split_text_into_chunks_long_vietnamese`, `test_speak_target_uses_target_language_and_text` và `test_speak_source_uses_source_language_and_text`. Toàn bộ **40/40 tests pass 100%**.
  - Đã biên dịch lại bản thực thi độc lập `dist/FastTranslate.exe` và khởi chạy trên hệ thống.

---

## [1.5.2] - 2026-10-19

### Fixed
- **Khắc phục triệt để lỗi "Chưa phát hiện văn bản bôi đen" khi bấm `Alt + D`**:
  - **Khắc phục xung đột phím tắt**: Bật cờ `suppress=True` trên hook bàn phím toàn cục để chặn `Alt + D` truyền vào các trình duyệt (Chrome, Edge, Firefox, Explorer), ngăn trình duyệt tự động nhảy con trỏ lên thanh địa chỉ (Omnibox) làm mất vùng chọn bôi đen của người dùng.
  - **Cơ chế nhả phím Modifier ảo với Hardware Scan Code**: Tự động gửi tín hiệu nhả phím ảo cho `Alt` (`VK_LMENU`/`VK_RMENU`, scan code `0x38`) và `Shift` trước khi mô phỏng `Ctrl + C`, ngăn hệ thống nhận nhầm thành tổ hợp `Alt + Ctrl + C` (vốn không có tác dụng sao chép).
  - **Theo dõi số thứ tự Clipboard (`GetClipboardSequenceNumber`)**: Loại bỏ hoàn toàn thao tác xóa trắng clipboard (`pyperclip.copy("")`) gây mất dữ liệu của người dùng; chuyển sang theo dõi sự thay đổi của sequence number trong Windows API để nhận diện văn bản mới trong <20ms.
  - **Kiến trúc trích xuất đa tầng (Multi-Tier Extraction)**:
    - *Tier 1*: Mô phỏng `Ctrl + C` nguyên tử bằng `SendInput` (có fallback `keybd_event` với phần cứng scan code).
    - *Tier 2*: Gửi trực tiếp thông điệp `WM_COPY` đến control/cửa sổ đang focus (`hwndFocus`).
    - *Tier 3*: Tự động nhận diện nội dung đã sao chép sẵn trong clipboard nếu ứng dụng đích chặn mô phỏng phím (ví dụ terminal/cửa sổ quyền Administrator).
  - **Đọc/Ghi Clipboard Unicode trực tiếp**: Tích hợp trực tiếp Windows Clipboard API (`CF_UNICODETEXT`), xử lý hoàn hảo tiếng Việt có dấu, ký tự châu Á và các ký hiệu đặc biệt mà không phụ thuộc thư viện ngoài.
  - Bổ sung bộ kiểm thử `tests/test_text_extractor.py` và cập nhật kiểm thử bằng chứng `tests/test_evidence.py` (`test_06_text_extractor_multi_tier`), toàn bộ **34/34 tests** đạt kết quả hoàn hảo.

---

## [1.5.1] - 2026-10-16

### Fixed
- **Sửa lỗi tính năng phát âm (TTS) cho văn bản gốc tiếng Anh**:
  - Khắc phục sự cố nút `🔊 Đọc` không phát ra tiếng khi văn bản gốc là tiếng Anh do lỗi không tương thích của bộ tổng hợp giọng `QTextToSpeech/WinRT` trên Windows.
  - Chuyển sang sử dụng bộ phát âm chất lượng cao chuẩn bản ngữ (Google TTS) kết hợp trình phát âm thanh Windows MCI (`winmm.dll`) cho tất cả ngôn ngữ bao gồm tiếng Anh.
  - Tích hợp chuẩn hóa đường dẫn ngắn 8.3 (`GetShortPathNameW`) giúp MCI phát âm thanh ổn định tuyệt đối trên mọi tên tài khoản Windows (kể cả có dấu tiếng Việt, dấu cách hoặc ký tự đặc biệt).
  - Tự động lưu cache âm thanh tại `~/.fast_translate/tts_cache/` giúp các lần nghe sau phát tức thì (0ms) ngay cả khi không có mạng.
  - Bổ sung cơ chế dự phòng ngoại tuyến (Offline Fallback) qua Windows SAPI.
  - Bổ sung unit test `test_speak_english_source_caching` trong `tests/test_tts_and_swap.py`.

---

## [1.5.0] - 2026-10-13

### Added
- **🚀 Đóng gói file thực thi độc lập (Standalone Packaging - FastTranslate.exe)**:
  - Cấu hình file build spec `FastTranslate.spec` với đầy đủ dependencies (`PySide6`, `winocr`, `winrt`, `PIL`, `pynput`, `deep_translator`...).
  - Tạo script **`build.bat`** hỗ trợ đóng gói tự động thành 1 file duy nhất `dist/FastTranslate.exe`.
  - Chạy ngay lập tức trên mọi máy tính Windows mà **không cần cài đặt Python, môi trường ảo (.venv) hay thư viện ngoài**.
  - Tích hợp chuẩn hóa `sys.frozen` và `sys._MEIPASS` cho icon độ phân giải cao, khởi động cùng Windows (Registry Run trỏ trực tiếp vào exe) và lưu vết log an toàn tại `~/.fast_translate/app.log`.
  - Chạy ở chế độ Windowed không hiển thị cửa sổ console đen (`console=False`), tối ưu dung lượng và tốc độ khởi chạy.

---

## [1.4.0] - 2026-10-13

### Added
- **⚙️ Giao diện Cài đặt trực quan (Settings Dialog)**:
  - Thêm mục menu **`⚙️ Cài đặt...`** trực tiếp trong khay hệ thống (System Tray).
  - Hỗ trợ đổi phím tắt trực quan: người dùng chỉ cần click vào ô nhập rồi bấm tổ hợp phím mong muốn (hỗ trợ phím Modifiers Ctrl/Alt/Shift/Win, bấm `Esc` để hủy, `Backspace/Delete` để xóa).
  - Chọn ngôn ngữ nguồn/đích mặc định từ danh sách trực quan.
  - Tùy chọn hệ thống: Khởi động cùng Windows, Tự đóng popup khi mất focus, Tự khôi phục clipboard cũ.
  - Nút **`↺ Đặt lại mặc định`** đưa mọi thiết lập về cấu hình tiêu chuẩn ban đầu.
  - Áp dụng phím tắt mới tức thì (`reload hotkeys`) mà **không cần khởi động lại ứng dụng**, đồng thời cập nhật menu khay hệ thống và thông báo toast xác nhận.
- **🖼️ Tiền xử lý ảnh OCR đa tầng (OCR Image Preprocessing)**:
  - Tự động phóng to thông minh (Upscale bằng thuật toán LANCZOS) với các vùng chụp nhỏ dưới ngưỡng nhận diện.
  - Chuyển đổi ảnh đa cấp xám (Grayscale) và cân bằng độ tương phản tự động (Auto-contrast).
  - Cơ chế nhận diện đa tầng (Multi-pass recognition): thử nghiệm ảnh gốc, ảnh tăng cường tương phản, và ảnh đảo màu phân cực (Inverted polarity).
  - Khắc phục triệt để vấn đề nhận diện chữ trên nền tối (Dark mode), chữ trắng trên nền đen/xám và giao diện IDE code.
- Bộ kiểm thử tự động `tests/test_settings_dialog.py` và kiểm thử bổ sung cho OCR dark mode trong `tests/test_ocr.py`.

---

## [1.3.0] - 2026-10-13

### Added
- **Phát âm âm thanh đa ngôn ngữ (Text-to-Speech - TTS 🔊)**:
  - Nút `🔊 Đọc` văn bản gốc trên thanh công cụ để nghe phát âm từ vựng/câu tiếng Anh chuẩn.
  - Nút `🔊 Đọc` bản dịch ở góc dưới để nghe phát âm của kết quả dịch.
  - Tích hợp giọng đọc nội tại Windows qua `QTextToSpeech` (offline, 0ms latency cho tiếng Anh) kết hợp bộ phát âm trực tuyến và bộ đệm cache âm thanh `~/.fast_translate/tts_cache/`.
  - Tự động dừng phát âm khi người dùng đóng/ẩn popup.
- **Đổi chiều ngôn ngữ (Language Swap ⇄)**:
  - Nút **`⇄`** trên thanh tiêu đề cho phép hoán đổi nhanh chiều dịch (ví dụ `AUTO ➔ VI` ⇄ `VI ➔ EN`).
  - Tự động hoán đổi nội dung giữa ô gốc và ô dịch nếu đã có sẵn bản dịch.
- **Chọn cặp ngôn ngữ linh hoạt**:
  - Badge ngôn ngữ có thể click để mở menu chọn nhanh các cặp ngôn ngữ phổ biến: Tiếng Anh, Tiếng Việt, Tiếng Nhật, Tiếng Hàn, Tiếng Trung, Tiếng Pháp.
- Bộ kiểm thử tự động `tests/test_tts_and_swap.py`.

### Changed
- **Tinh gọn thanh công cụ**: Chuyển nút dịch thủ công thành **`↻ Thử lại`** (Retry), mặc định ẩn đi trong trạng thái bình thường và chỉ tự động hiển thị nổi bật khi bản dịch gặp sự cố kết nối/timeout.

---

## [1.2.0] - 2026-10-13

### Added
- **Cho phép chỉnh sửa ô văn bản gốc (Editable Input)**: Người dùng có thể click sửa từ, câu hoặc nhập văn bản mới trực tiếp trong popup.
- **Tự động dịch thông minh (Debounce 600ms)**: Tự động gửi yêu cầu dịch sau khi người dùng ngừng gõ, không cần bấm thêm thao tác.
- **Phím tắt `Ctrl + Enter`**: Dịch ngay lập tức khi đang con trỏ ở ô nhập liệu.
- **Thanh công cụ nhanh**:
  - Nút **`🔄 Dịch lại`**: Kích hoạt dịch ngay bản dịch mới.
  - Nút **`✕ Xóa`**: Xóa nhanh nội dung ô nhập để nhập từ khác.
- **Bộ đếm ký tự & trạng thái thời gian thực**: Hiển thị số lượng ký tự và tiến trình dịch trực quan ở góc dưới popup.
- **Bảo vệ kết quả cũ (Race condition protection)**: Không ghi đè bản dịch cũ nếu người dùng đã thay đổi nội dung ô nhập.
- Bộ kiểm thử tự động `tests/test_popup_editable.py` cho tính năng chỉnh sửa ô input.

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
