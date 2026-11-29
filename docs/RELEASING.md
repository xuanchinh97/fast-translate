# 🚀 Quy trình phát hành phiên bản mới

Bản cài cho người dùng (`.exe` cho Windows, `.dmg` cho macOS) **chỉ** được tạo bởi GitHub Actions khi gắn tag phiên bản. Không gửi file tự build trên máy cá nhân cho người dùng.

## Mô hình nhánh

| Nhánh | Vai trò |
| :--- | :--- |
| `feature/<tên>` | Làm từng tính năng / sửa lỗi. Tạo từ `develop`, mở Pull Request về `develop`. |
| `develop` | Bản đang phát triển, luôn chạy được. CI phải xanh trước khi merge. |
| `main` | Chỉ chứa các phiên bản đã phát hành. Mỗi lần merge vào `main` đi kèm một tag `vX.Y.Z`. |

Trên GitHub, đặt **Default branch** là `develop` (Settings › General) để người mới tạo nhánh đúng chỗ.

## Đánh số phiên bản ([SemVer](https://semver.org/))

- `X` (major): thay đổi lớn, không tương thích cấu hình cũ.
- `Y` (minor): thêm tính năng.
- `Z` (patch): chỉ sửa lỗi.

Số phiên bản chỉ khai báo ở **`src/fast_translate/__init__.py`** (`__version__`). Bản `.app` (Info.plist), trang Release và tính năng kiểm tra cập nhật đều đọc từ đây.

## Các bước phát hành

1. **Trên `develop`**, trong một Pull Request:
   - tăng `__version__` trong `src/fast_translate/__init__.py`;
   - đổi mục `## [Unreleased]` ở đầu `CHANGELOG.md` thành `## [X.Y.Z] - YYYY-MM-DD` (và mở một mục `[Unreleased]` trống mới). Nội dung mục này sẽ thành phần mô tả của trang Release.
2. Chờ CI xanh trên cả Windows, macOS, Ubuntu (gồm cả job build `.exe` và `.dmg`). Nên tải artifact của lần chạy đó về cài thử trên máy thật.
3. **Merge `develop` vào `main`** (Pull Request `develop → main`).
4. **Gắn tag và push** trên `main`:
   ```bash
   git switch main && git pull
   ```
   ```bash
   git tag v1.7.0 && git push origin v1.7.0
   ```
   (thay `origin` bằng tên remote GitHub, ví dụ `github`).
5. Workflow **Release** (`.github/workflows/release.yml`) tự chạy:
   - kiểm tra tag trùng `__version__` và `CHANGELOG.md` có mục của phiên bản này, nếu sai thì dừng;
   - chạy toàn bộ test và build `.exe` + `.dmg` (dùng lại `ci.yml`), chạy `--smoke-test` trên chính bản build;
   - tạo trang Release `vX.Y.Z` kèm `FastTranslate-X.Y.Z-windows-x64.exe`, `FastTranslate-X.Y.Z-arm64.dmg`, `SHA256SUMS.txt` và hướng dẫn cài đặt.
6. Người dùng đang chạy bản cũ sẽ nhận thông báo "Có bản mới" trong vài giây sau lần mở app tiếp theo.

Xem trước nội dung trang Release:

```bash
python3 scripts/release_notes.py 1.7.0
```

## Sửa lỗi khẩn (hotfix)

Tạo `hotfix/<tên>` từ `main`, sửa, tăng số patch, merge vào **cả** `main` (rồi gắn tag) và `develop`.

## Ký số (chưa dùng)

Hiện bản cài **chưa ký**: Windows hiện cảnh báo SmartScreen, macOS chặn lần mở đầu (người dùng bấm *Open Anyway*, xem [INSTALL.md](INSTALL.md)).

Khi có tài khoản Apple Developer (99 USD/năm), `scripts/macos/build.sh` đã hỗ trợ sẵn `CODESIGN_IDENTITY` (ký Developer ID + hardened runtime) và `NOTARY_PROFILE` (notarize). Lúc đó cần thêm chứng chỉ vào GitHub Secrets và đặt hai biến này trong job `build-macos` của `ci.yml`.

## Giới hạn hiện tại

- Bản macOS chỉ build cho chip Apple Silicon (`arm64`), vì runner `macos-latest` của GitHub là arm64. Muốn hỗ trợ Mac Intel cần thêm một job build trên runner Intel và đăng thêm file `-x86_64.dmg`.
