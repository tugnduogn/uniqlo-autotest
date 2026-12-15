# Plan: luồng E2E "Đăng nhập + giỏ hàng" cho app UNIQLO

## Context

Dự án hiện chỉ có test riêng cho chức năng Đăng nhập và chưa chạy thành công trên máy ảo. Mục tiêu là có **một luồng happy path hoàn chỉnh**. Bạn đã chọn luồng Đăng nhập + giỏ hàng. Luồng không bấm thanh toán, không tạo đơn hàng và tự dọn dữ liệu.

## Luồng test (1 test: `test_E2E_01_login_cart_logout`)

| # | Bước | Kết quả mong đợi |
|---|---|---|
| 1 | Mở app, đăng nhập bằng tài khoản test | Màn hình hồ sơ có "Đăng xuất" |
| 2 | Tìm sản phẩm theo từ khóa cấu hình | Có ít nhất 1 kết quả |
| 3 | Mở sản phẩm đầu tiên còn hàng | Trang chi tiết có tên và giá; lưu lại tên |
| 4 | Chọn màu và size còn hàng | Nút thêm vào giỏ bấm được |
| 5 | Thêm vào giỏ, mở giỏ | Có đúng tên, màu, size đã chọn; số lượng 1 |
| 6 | Xóa đúng sản phẩm đó | Sản phẩm không còn trong giỏ |
| 7 | Đăng xuất | Nút đăng nhập hiện lại |

## Điều kiện trước khi chạy

Máy ảo `emulator-5554` đã thấy qua ADB. Chưa có `.venv`, `node_modules`, `.env`, và Appium chưa chạy. Chưa biết app đã được cài chưa.

- **App:** kiểm tra package `com.uniqlo.vn.catalogue`. Nếu chưa có, mở trang app trên Play Store của máy ảo; bạn tự đăng nhập Google và bấm cài. Nếu máy ảo không có Play Store, cần tạo máy ảo có Google Play. Không dùng APK từ trang không chính thức.
- **`.env`:** tạo từ `.env.example`, bạn tự điền email và mật khẩu tài khoản test. Xóa dòng `UNIQLO_WRONG_PASSWORD=` trống, vì dòng này làm LOGIN_02 gửi mật khẩu rỗng.

## Các bước triển khai

1. **Tạo `plan.md`** ở thư mục gốc, chứa luồng test, điều kiện và tiến độ ở trên.
2. **Cài môi trường:** `.venv`, `requirements.txt`, `npm install`, khởi động `npx appium`.
3. **Khảo sát app thật (làm trước khi viết code):** đi tay qua 7 bước bằng ADB/Appium, lưu UI XML và ảnh từng màn hình vào `artifacts\`, rồi lấy locator. Ưu tiên `resource-id`, sau đó `content-desc`, cuối cùng là text. Nếu app khác bảng trên, cập nhật `plan.md` và báo bạn trước khi đổi luồng.
4. **Sửa đăng nhập nếu cần** để LOGIN_01 và LOGIN_14 chạy qua, vì luồng mới dùng lại phần này.
5. **Viết page object và test** theo phần dưới.
6. **Cập nhật** `README.md`, `PROJECT_STATUS.md`, `CLAUDE.md` theo kết quả chạy thật.

## File thay đổi

- `uniqlo_test/pages/product_page.py` (mới): `search`, `open_first_available`, `select_available_variant`, `add_to_cart`.
- `uniqlo_test/pages/cart_page.py` (mới): `open_cart`, `has_item`, `remove_item`. Không có hàm thanh toán.
- `tests/test_e2e_cart.py` (mới): test ở trên và fixture dọn giỏ.
- `uniqlo_test/config.py`, `.env.example`: thêm nhãn mới vào `DEFAULT_LABELS` và `UNIQLO_SEARCH_KEYWORD`. Nhãn của luồng mới bắt buộc có giá trị, không để trống như các nhãn lỗi hiện tại.
- `tests/conftest.py`: chụp màn hình ngay trong `pytest_runtest_makereport` khi test lỗi. Hiện việc chụp nằm ở teardown của `driver`, nên fixture dọn giỏ sẽ chạy trước và làm ảnh chụp sai màn hình.

**Dùng lại:** `LoginPage.sign_in`, `signed_in`, `logout` (`uniqlo_test/pages/login_page.py`); `wait_text`, `click_text`, `visible` (`uniqlo_test/pages/base.py`); fixture `driver`, `settings`.

**Dọn dữ liệu:** fixture chỉ xóa sản phẩm mà test đã thêm, kể cả khi test lỗi giữa chừng. Nếu sản phẩm đó đã có trong giỏ từ trước, test dừng và báo rõ, không tự xóa.

## Kiểm tra kết quả

```powershell
pytest --collect-only -q
pytest -v tests/test_login.py -k "LOGIN_01 or LOGIN_14"
pytest -v tests/test_e2e_cart.py
```

- Chạy luồng E2E đạt 3 lần liên tiếp, giỏ hàng trở về như ban đầu sau mỗi lần.
- Cố ý làm sai một locator ở bước 5: test phải lỗi, ảnh trong `artifacts\` đúng màn hình lỗi, và sản phẩm vẫn được dọn.

## Rủi ro

- Hết hàng hoặc đổi sản phẩm: chọn theo trạng thái còn hàng, không cố định mã sản phẩm.
- App hỏi OTP/CAPTCHA: không vượt qua bằng code; dừng và báo bạn.
- Popup khuyến mãi hoặc quyền truy cập: xử lý theo popup thấy được ở bước khảo sát.
