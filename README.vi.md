<div align="center">

<img src="src/fast_translate/assets/icon.png" alt="FastTranslate" width="96" height="96" />

# FastTranslate

**Dịch tức thì trong mọi ứng dụng: bôi đen chữ hoặc chụp một vùng màn hình, bấm phím tắt, đọc bản dịch.**
Miễn phí, mã nguồn mở, cho Windows và macOS.

[![CI](https://github.com/xuanchinh97/fast-translate/actions/workflows/ci.yml/badge.svg?branch=develop)](https://github.com/xuanchinh97/fast-translate/actions/workflows/ci.yml)
[![Phiên bản mới nhất](https://img.shields.io/github/v/release/xuanchinh97/fast-translate?display_name=tag&sort=semver)](https://github.com/xuanchinh97/fast-translate/releases/latest)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
![Nền tảng](https://img.shields.io/badge/platform-Windows%2010%2F11%20%7C%20macOS%2012%2B-lightgrey)

[English](README.md) · **Tiếng Việt**

<img src="docs/images/screen_demo.png" alt="Bôi đen chữ ở bất kỳ đâu, bấm Alt+D, bản dịch hiện cạnh con trỏ" width="720" />

</div>

## Vì sao chọn FastTranslate?

- **Miễn phí, không cần tài khoản, không quảng cáo.** Giấy phép MIT: tải về là dùng.
- **Dùng được trong mọi ứng dụng**: trình duyệt, PDF, Word, Slack, IDE, game. Thấy được hoặc bôi đen được là dịch được.
- **OCR offline** bằng bộ nhận dạng có sẵn trong hệ điều hành (Windows Media OCR, Apple Vision): ảnh chụp màn hình không rời khỏi máy bạn.
- **Gọn nhẹ**: nằm ở khay hệ thống / thanh menu, hiện một popup nhỏ cạnh con trỏ và tự đóng khi bạn bấm ra ngoài.
- **Một ứng dụng cho cả Windows và macOS**, phím tắt theo đúng thói quen từng hệ điều hành.

## Tính năng

| | |
| :--- | :--- |
| **Dịch chữ bôi đen** · `Alt+D` / `⌥D` | Bôi đen chữ ở bất kỳ ứng dụng nào rồi bấm phím tắt: bản dịch hiện ngay cạnh con trỏ. Nội dung clipboard cũ được khôi phục sau đó. |
| **Chụp màn hình OCR** · `Alt+Shift+D` / `⌥⇧D` | Kéo chọn bất kỳ vùng nào trên màn hình (ảnh, video, PDF scan, ứng dụng chặn copy). Tiền xử lý ảnh nhiều lượt giúp đọc tốt cả chữ trên nền tối và chữ tương phản thấp. |
| **Popup chỉnh sửa được** | Sửa chữ nhận dạng sai hoặc gõ chữ mới, app tự dịch lại khi bạn gõ (`Ctrl+Enter` để dịch ngay). Đổi chiều (⇄), chọn cặp ngôn ngữ khác, ghim cửa sổ, sao chép kết quả. |
| **Đọc to** | Nghe văn bản gốc hoặc bản dịch, bằng giọng có sẵn trong máy (offline) hoặc giọng online. |
| **Cài đặt** | Ghi phím tắt mới bằng cách bấm trực tiếp, đổi ngôn ngữ mặc định, khởi động cùng máy, thông báo bản mới. Thay đổi có hiệu lực ngay. |

Mặc định dịch *tự nhận diện → tiếng Việt*; chọn nhanh các cặp tiếng Anh, Việt, Nhật, Hàn, Trung, Pháp.

<table>
  <tr>
    <td align="center"><img src="docs/images/popup_preview.png" alt="Cửa sổ dịch" width="380" /><br/><sub>Cửa sổ dịch</sub></td>
    <td align="center"><img src="docs/images/settings_preview.png" alt="Cài đặt" width="300" /><br/><sub>Cài đặt</sub></td>
    <td align="center"><img src="docs/images/tray_menu.png" alt="Menu khay" width="200" /><br/><sub>Menu khay hệ thống</sub></td>
  </tr>
</table>

## Tải về

Tải bản mới nhất tại **[Releases](https://github.com/xuanchinh97/fast-translate/releases/latest)**:

| Máy của bạn | File |
| :--- | :--- |
| Windows 10 / 11 (64-bit) | `FastTranslate-<phiên bản>-windows-x64.exe` |
| macOS 12+ chip Apple Silicon (M1–M4) | `FastTranslate-<phiên bản>-arm64.dmg` |

Bản cài chưa được ký số, nên lần đầu mở Windows SmartScreen và macOS Gatekeeper sẽ hỏi xác nhận.
Trên macOS, FastTranslate còn cần quyền **Accessibility**, **Input Monitoring** và **Screen Recording**.
Hướng dẫn từng bước: **[docs/INSTALL.md](docs/INSTALL.md)** · Gặp lỗi: **[docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md)**

FastTranslate sẽ báo khi có phiên bản mới (có thể tắt trong Cài đặt).

## Dịch vụ dịch

FastTranslate thử một dịch vụ, nếu lỗi thì chuyển sang các dịch vụ miễn phí khác. Chọn trong **Cài đặt › Dịch vụ dịch**; nút **Kiểm tra** thử key hoặc server trước khi lưu.

| `translation_provider` / `translation_fallbacks` | Cần | Ghi chú |
| :--- | :--- | :--- |
| `google_web` *(mặc định)* | không cần gì | Nhanh, miễn phí, nhưng là địa chỉ không chính thức |
| `mymemory` *(dự phòng mặc định)* | không cần gì | API công khai miễn phí, khoảng 5.000 ký tự/ngày |
| `deepl` | `deepl_api_key` | API chính thức; gói miễn phí 500.000 ký tự/tháng |
| `libretranslate` | `libretranslate_url` (+ `libretranslate_api_key`) | Mã nguồn mở, tự host được để giữ riêng tư hoàn toàn |

Nâng cao: các thiết lập này nằm trong `~/.fast_translate/config.json` (`translation_provider`, `translation_fallbacks`,
`deepl_api_key`, `libretranslate_url`, `libretranslate_api_key`), ví dụ để tự đặt thứ tự dự phòng; sửa file xong cần khởi động
lại app. Dịch vụ chưa cấu hình (thiếu key / URL) sẽ được bỏ qua. API key được lưu dạng văn bản thường trong file này.

## Quyền riêng tư

Không tài khoản, không thu thập dữ liệu sử dụng. Chữ bạn dịch được gửi tới các dịch vụ dịch ở trên
(mặc định là địa chỉ web công khai của Google Translate, MyMemory làm dự phòng); đọc to online dùng Google Translate. OCR và đọc to offline chạy ngay trên máy bạn.
Kiểm tra cập nhật chỉ hỏi GitHub phiên bản mới nhất. Danh sách đầy đủ: [SECURITY.md](SECURITY.md#what-fasttranslate-sends-over-the-network).

## Hạn chế hiện tại

- Dịch vụ mặc định là địa chỉ web **không chính thức** của Google Translate: miễn phí nhưng có thể thay đổi hoặc bị giới hạn.
  MyMemory làm dự phòng; có thể dùng DeepL hoặc LibreTranslate tự host thay thế (xem trên).
- Bản macOS hiện chỉ dành cho **Apple Silicon**.
- Bản cài **chưa ký số** (xem mục Tải về).

## Chạy từ mã nguồn

Cần Python 3.10+ (khuyên dùng 3.12).

```bash
git clone https://github.com/xuanchinh97/fast-translate.git
cd fast-translate
python -m venv .venv
```

Kích hoạt môi trường ảo (`source .venv/bin/activate`, hoặc `.venv\Scripts\activate` trên Windows), rồi:

```bash
pip install -e ".[dev]"
```

```bash
python -m fast_translate
```

Hoặc dùng script có sẵn: `scripts/macos/setup.sh` + `scripts/macos/run_debug.sh`, `scripts\windows\setup.bat` + `scripts\windows\run_debug.bat`.
Đóng gói bản cài bằng `scripts/macos/build.sh` (`.app` + `.dmg`) hoặc `scripts\windows\build.bat` (`.exe`).

Cấu hình nằm ở `~/.fast_translate/config.json`, log ở `~/.fast_translate/app.log`.

## Đóng góp

Rất hoan nghênh issue và pull request, bằng tiếng Việt hoặc tiếng Anh. Bắt đầu từ **[CONTRIBUTING.md](CONTRIBUTING.md)**;
thiết kế xem ở [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md), quy trình phát hành ở [docs/RELEASING.md](docs/RELEASING.md).
Những gì mới: [CHANGELOG.md](CHANGELOG.md).

## Giấy phép

FastTranslate phát hành theo [giấy phép MIT](LICENSE). Bản cài có kèm các thành phần bên thứ ba
(Qt / PySide6 theo LGPL-3.0 và một số thư viện khác), liệt kê trong [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
FastTranslate không liên kết với Google, Microsoft hay Apple.
