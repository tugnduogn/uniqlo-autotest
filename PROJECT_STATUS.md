# Tình trạng dự án kiểm thử tự động UNIQLO Việt Nam

## 1. Mô tả bài toán

Xây dựng dự án tự động kiểm thử ứng dụng UNIQLO Việt Nam trên Android Emulator bằng Python, Appium và UiAutomator2.

Bài tập được chia theo từng chức năng. Phạm vi đang thực hiện là **Đăng nhập**, theo các test case `LOGIN_01` đến `LOGIN_19` trong file `UNIQLO_Test case.csv`. Chưa triển khai các chức năng Đăng ký, Quên mật khẩu hoặc mua hàng.

## 2. Đã làm được

- Đã xác định package ứng dụng Android: `com.uniqlo.vn.catalogue`.
- Đã tạo khung dự án Python/Appium, cấu hình pytest và Page Object cho đăng nhập.
- Đã viết test cho 19 test case đăng nhập trong CSV. `LOGIN_07` có 3 dữ liệu email sai định dạng, nên pytest thu thập tổng cộng **21 lượt chạy**.
- Đã cấu hình lưu screenshot và UI XML khi test thất bại.
- Đã sửa `pytest.ini` để pytest import được package `uniqlo_test`.
- Đã xác nhận pytest thu thập được các test mà không gặp lỗi import.

## 3. Chưa làm được

- Chưa chạy thành công suite trên emulator.
- Chưa xác nhận các locator và nhãn UI trong test khớp với phiên bản ứng dụng đang cài.
- Chưa kiểm chứng thực tế các trường hợp đăng nhập thành công/thất bại, dữ liệu rỗng, sai định dạng, hiện/ẩn mật khẩu, mất mạng, giữ phiên, đăng xuất, điều hướng và phím Return.

## 4. Vấn đề hiện tại

Các test cần cấu hình trong file `.env`, nhưng hiện thiếu mật khẩu sai, tên tài khoản hiển thị và nhiều nhãn UI. Các nhãn phải khớp với chữ hiển thị thực tế của ứng dụng, ví dụ nút Đăng nhập, ô email/mật khẩu, thông báo lỗi, Đăng xuất, Quên mật khẩu và Đăng ký.

File `config.py` đã được cập nhật để báo danh sách cấu hình còn thiếu cùng lúc. Danh sách biến mẫu nằm trong `.env.example`. Không đưa tài khoản hoặc mật khẩu thật vào tài liệu hay mã nguồn.

Từ phiên làm việc này, ADB không kết nối được với emulator, nên chưa thể chạy và xác nhận toàn bộ luồng trên thiết bị.

## 5. Việc cần làm tiếp theo

1. Mở `.env.example` và bổ sung các giá trị cần thiết vào `.env` hiện có. Không ghi đè `.env` nếu trong đó đã có tài khoản/mật khẩu.
2. Dùng page source từ `python smoke_test.py` hoặc Appium Inspector để lấy chính xác nhãn UI.
3. Mở emulator, bảo đảm `adb devices` hiển thị thiết bị ở trạng thái `device`, rồi khởi động Appium.
4. Chạy suite đăng nhập:

   ```powershell
   pytest -v tests/test_login.py
   ```

5. Xem screenshot và UI XML trong thư mục `artifacts\` nếu test thất bại, rồi điều chỉnh locator hoặc nhãn tương ứng.

## 6. Lưu ý khi chạy

- Dùng tài khoản test riêng. `LOGIN_15` thử sai mật khẩu 5 lần và có thể kích hoạt khóa tạm thời.
- Case mất mạng sẽ thay đổi trạng thái kết nối của emulator trong lúc test và khôi phục lại sau đó.
- Suite hiện tại chỉ kiểm thử chức năng Đăng nhập; chưa tự động đặt hàng hay tạo đơn mua hàng.
