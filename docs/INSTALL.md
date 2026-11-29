# 💾 Cài đặt FastTranslate

Tải bản mới nhất tại: **https://github.com/xuanchinh97/fast-translate/releases/latest**

| Máy của bạn | File cần tải |
| :--- | :--- |
| Windows 10/11 (64-bit) | `FastTranslate-<phiên bản>-windows-x64.exe` |
| macOS 12 trở lên, chip Apple Silicon (M1, M2, M3, M4) | `FastTranslate-<phiên bản>-arm64.dmg` |

> Kiểm tra chip của Mac: menu  › **About This Mac**. Dòng **Chip** ghi *Apple M…* là dùng được. Mac chip Intel hiện chưa có bản cài.

---

## 🪟 Windows

1. Tải file `.exe` về, ví dụ vào thư mục `Downloads`. Có thể chuyển file sang thư mục cố định như `C:\Tools\FastTranslate\` trước khi chạy.
2. Nhấp đúp để chạy. App không có cửa sổ chính, chỉ hiện icon **T** ở khay hệ thống, gần đồng hồ.
3. Nếu **Windows SmartScreen** hiện cảnh báo "Windows protected your PC": bấm **More info**, rồi **Run anyway**. Cảnh báo này xuất hiện vì file chưa được ký bằng chứng chỉ thương mại.
4. Dùng thử: bôi đen một đoạn chữ rồi bấm **Alt + D**. Muốn chụp màn hình để dịch thì bấm **Alt + Shift + D**.

App tự khởi động cùng Windows (bật/tắt trong menu khay › *Khởi động cùng Windows*).

**Cập nhật:** khi có bản mới, app sẽ hiện thông báo. Tải file `.exe` mới, thoát app cũ (menu khay › *Thoát*), rồi chạy file mới.

---

## 🍎 macOS

1. Mở file `.dmg`, kéo **FastTranslate** vào thư mục **Applications**.
   Đừng chạy app trực tiếp từ cửa sổ `.dmg`, vì khi đó tính năng tự khởi động sẽ không hoạt động.
2. Mở **Applications › FastTranslate**. Lần đầu tiên macOS sẽ chặn với thông báo *"FastTranslate" Not Opened*, vì app chưa được Apple ký và kiểm duyệt (notarize). Để mở:
   - Bấm **Done**, vào **System Settings › Privacy & Security**, kéo xuống mục *Security* và bấm **Open Anyway** cạnh dòng FastTranslate, rồi nhập mật khẩu máy.
   - Mở lại FastTranslate. Từ lần sau sẽ không bị hỏi nữa.
3. **Cấp quyền**: vào **System Settings › Privacy & Security** và bật **FastTranslate** ở cả ba mục dưới đây. Nếu FastTranslate chưa có trong danh sách, bấm **+** và chọn *Applications › FastTranslate*.

   | Quyền | Dùng để |
   | :--- | :--- |
   | **Accessibility** | Bắt phím tắt và giả lập ⌘C để lấy chữ bôi đen |
   | **Input Monitoring** | Bắt phím tắt toàn cục |
   | **Screen Recording** | Chụp màn hình để nhận diện chữ (OCR) |

4. Thoát app (icon **T** trên thanh menu › *Thoát*) rồi mở lại để quyền có hiệu lực.
5. Dùng thử: bôi đen chữ rồi bấm **⌥ Option + D**. Muốn chụp màn hình để dịch thì bấm **⌥ Option + ⇧ Shift + D**.

App chỉ hiện trên thanh menu (góc phải trên cùng) và không có icon ở Dock. App tự khởi động khi đăng nhập (bật/tắt trong menu › *Khởi động cùng macOS*).

**Cập nhật:** khi có bản mới, app hiện thông báo kèm link tải. Thoát app cũ, mở file `.dmg` mới và kéo FastTranslate vào Applications, chọn **Replace** để thay bản cũ. Vì app chưa được ký, macOS có thể coi bản mới là app khác: nếu phím tắt không chạy, vào lại 3 mục quyền ở bước 3, xoá FastTranslate (nút **−**), thêm lại rồi mở lại app.

---

## ❓ Gặp sự cố

- Phím tắt không có tác dụng: kiểm tra lại quyền (macOS), hoặc xem phím tắt có bị app khác chiếm không (đổi trong menu › *⚙️ Cài đặt...*).
- Chụp màn hình chỉ thấy hình nền (macOS): thiếu quyền **Screen Recording**.
- File log để gửi khi báo lỗi: `~/.fast_translate/app.log` (Windows: `C:\Users\<tên>\.fast_translate\app.log`).

Xem thêm: [TROUBLESHOOTING.md](TROUBLESHOOTING.md).
