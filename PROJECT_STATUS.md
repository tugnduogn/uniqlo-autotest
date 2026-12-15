# Tình trạng dự án kiểm thử tự động UNIQLO Việt Nam

Cập nhật lần cuối: 15/12/2026.

## 1. Mô tả bài toán

Xây dựng dự án tự động kiểm thử ứng dụng UNIQLO Việt Nam trên Android Emulator bằng Python, Appium và UiAutomator2.

Phạm vi hiện tại gồm hai phần:

- **Đăng nhập**: các test case `LOGIN_01` đến `LOGIN_19` trong file `UNIQLO_Test case.csv`.
- **Luồng E2E đăng nhập + giỏ hàng**: đăng nhập → tìm sản phẩm → thêm vào giỏ → xóa khỏi giỏ → đăng xuất. Luồng **không bấm thanh toán** và không tạo đơn hàng.

Chưa triển khai Đăng ký, Quên mật khẩu hoặc mua hàng.

## 2. Đã làm được

- Khung dự án Python/Appium, cấu hình pytest, Page Object cho đăng nhập, sản phẩm và giỏ hàng.
- 19 test case đăng nhập trong CSV. `LOGIN_07` có 3 dữ liệu email sai định dạng, nên có 21 lượt chạy. Thêm 1 test E2E, tổng cộng **22 lượt chạy**.
- 8 test giỏ hàng trong `tests/test_cart.py` (CART_ADD_01–03, CART_01–05). 5 test chi tiết sản phẩm trong `tests/test_product_detail.py` (DETAIL_01–05). 5 test tìm kiếm trong `tests/test_search.py` (SEARCH_01–05). 5 test bộ lọc trong `tests/test_filter.py` (FILTER_01–05). 5 test yêu thích trong `tests/test_wishlist.py` (WISH_01–05). Tổng cộng **50 lượt chạy** khi thu thập (`pytest --collect-only -q`).
- Marker `demo` (đăng ký trong `pytest.ini`) chọn bộ 12 test cho buổi demo: `LOGIN_01`, `LOGIN_02`, `SEARCH_01`, `SEARCH_02`, `FILTER_01`, `FILTER_04`, `DETAIL_01`, `DETAIL_04`, `CART_ADD_01`, `CART_02`, `WISH_01` và `E2E_01`. Chạy theo thứ tự trình bày: xem lệnh trong `DEMO_GUIDE.md` (gõ `pytest -v -m demo` thì pytest chạy theo thứ tự tên file). Tài liệu thuyết trình chi tiết ở `DEMO_GUIDE.md`.
- Đã chạy thật trên emulator (`emulator-5554`, app UNIQLO 26.10.1) và khảo sát giao diện. Locator và nhãn lấy từ app thật được ghi tại `artifacts\survey\NOTES.md`.
- Lưu screenshot và UI XML khi test thất bại, chụp ngay lúc lỗi (trước khi fixture dọn giỏ chạy).

## 3. Kết quả chạy thực tế (15/12/2026)

| Test | Kết quả |
|---|---|
| `E2E_01_login_cart_logout` | Đạt 3 lần liên tiếp (78–98 giây mỗi lần); giỏ hàng trống sau khi chạy |
| `LOGIN_01`, `LOGIN_14` | Đạt khi chạy riêng. Trong một lần chạy bộ demo, cả hai fail vì app báo "Đã xảy ra lỗi hệ thống" lúc đăng nhập |
| `LOGIN_02`, `04`, `07` (a/b/c), `11` | Đạt trong lần chạy bộ demo |
| `LOGIN_03`, `05`, `06`, `08`, `10`, `12`, `18` | Đạt (xem lưu ý bên dưới về độ chặt của kiểm tra) |
| `LOGIN_09`, `13`, `16`, `17`, `19` | **Fail do lỗi hệ thống của app** khi đăng nhập ("Đã xảy ra lỗi hệ thống..."), chưa chạy lại. Chưa kết luận được code test đúng hay sai |
| `LOGIN_15` | Tắt mặc định, chưa chạy |

Tổng hợp: trong 18 case login chạy được (không tính LOGIN_15), 13 case đã đạt ít nhất một lần (LOGIN_01–08, 10, 11, 12, 14, 18) và 5 case chờ chạy lại (LOGIN_09, 13, 16, 17, 19). Cả 5 lần fail ở lượt chạy 12 case đều có cùng thông báo lỗi hệ thống trong UI XML.

### Giỏ hàng (`tests/test_cart.py`, 15/12/2026)

| Test | Kết quả |
|---|---|
| `CART_ADD_01`, `CART_ADD_03`, `CART_01`, `CART_02` | Đạt trong lần chạy đầy đủ bộ giỏ hàng |
| `CART_03`, `CART_04` | Đạt (CART_03 chạy lại sau khi sửa; CART_04 đạt trong lần chạy đầy đủ) |
| `CART_ADD_02` | **Bỏ qua có chủ đích**: app chọn sẵn màu và size M, bấm lại size đã chọn không bỏ chọn, nên không thể ở trạng thái "chưa chọn size" |
| `CART_05` | Chỉ kiểm tra được hộp thoại mã giảm giá mở ra, rồi skip vì chưa có `UNIQLO_PROMO_CODE`. Phần áp mã chưa kiểm chứng trên app thật |
| `E2E_01` | Đạt sau khi sửa. Một lần chạy trước lỗi vì ô mật khẩu trống sau khi nhập (lỗi nhập liệu của WebView), chạy lại thì đạt |

Chưa có một lần chạy sạch toàn bộ bộ giỏ hàng sau các chỉnh sửa cuối; các test đạt qua nhiều lần chạy riêng lẻ. Khác biệt so với CSV: CART_04 mong đợi nút tiếp tục mua sắm, app có nút "TIẾP TỤC MUA SẮM" nhưng test chưa kiểm tra nút này.

Hành vi của giỏ hàng cần lưu ý (đã xử lý trong `CartPage`):
- WebView hiện trạng thái "giỏ trống" trước rồi mới cập nhật sang danh sách sản phẩm, nên "trống" ngay sau khi mở có thể là giả. Dùng `confirm_empty()` và `wait_for_items()`.
- Tổng tiền cập nhật chậm, sau khi giảm số lượng có thể mất hơn 10 giây.
- Một dòng sản phẩm có thể xuất hiện thành hai nút cùng vị trí; `item_count()` nhóm theo vị trí.
- Driver UiAutomator2 lỗi với XPath dùng `following::` và `(...)[1]`.

### Chi tiết sản phẩm (`tests/test_product_detail.py`, 16/12/2026)

| Test | Kết quả |
|---|---|
| `DETAIL_01`, `02`, `03`, `04` | Đạt 2 lần chạy liên tiếp (khoảng 65 giây cho cả 5 test mỗi lần) |
| `DETAIL_05` | **Bỏ qua có chủ đích**: cả 24 biến thể (4 màu × 6 size) của sản phẩm Heattech đầu tiên đều "Còn hàng", chưa có sản phẩm hết hàng để thử |

Các test này không thêm gì vào giỏ. `ProductPage.search()` giờ cũng chạy được từ trang chủ (ô tìm kiếm ở đó là thanh nhập, không phải biểu tượng kính lúp).

### Tìm kiếm (`tests/test_search.py`, 16/12/2026)

| Test | Kết quả |
|---|---|
| `SEARCH_01`–`05` | Đạt 3 lần chạy (lần đầu SEARCH_02 lỗi `StaleElementReference` do ô nhập bị vẽ lại, đã sửa bằng thử lại) |

Giới hạn: SEARCH_01 kiểm tra tên và giá trong từng ô sản phẩm nhưng không kiểm tra ảnh riêng, vì app chỉ lộ một văn bản gộp cho mỗi ô. Mỗi lần chạy thêm từ khoá vào lịch sử tìm kiếm của app (`xyzabc123`, `@#$%`, `Heattech`) và test không xóa chúng.

Khi chạy chung Tìm kiếm với Chi tiết sản phẩm, một lần DETAIL_02 và DETAIL_04 lỗi (chạy riêng và các lần sau đều đạt). Nguyên nhân của DETAIL_02 chưa bắt được; DETAIL_04 nghi do bộ đếm trang của trình xem ảnh hiện chậm. Đã thêm chờ/thử lại cho cả hai, sau đó đạt một lần chạy chung. Cần theo dõi thêm.

### Bộ lọc và sắp xếp (`tests/test_filter.py`, 16/12/2026)

| Test | Kết quả |
|---|---|
| `FILTER_01`–`05` | Đạt 2 lần chạy liên tiếp (khoảng 165 giây cho cả 5 test). Lần chạy đầu của FILTER_02 lỗi vì tìm nút "＋10 thêm" sai cách, đã sửa |

Cách kiểm tra: FILTER_01 lọc NAM (97 xuống 32 sản phẩm) rồi mở sản phẩm đầu để thấy "Kích cỡ: NAM"; FILTER_02 tích size M rồi mở sản phẩm đầu để thấy có size M; FILTER_03 kéo hai đầu thanh trượt giá rồi kiểm tra giá các sản phẩm đọc được nằm trong khoảng; FILTER_04 so thứ tự giá tăng/giảm với thứ tự mặc định; FILTER_05 dùng "Xóa tất cả" rồi kiểm tra số kết quả về như ban đầu.

Giới hạn: FILTER_01 và 02 chỉ kiểm tra sản phẩm đầu tiên sau khi lọc, không kiểm tra toàn bộ danh sách; FILTER_03/04 chỉ đọc khoảng 16 sản phẩm đầu. "Danh mục" trong CSV được hiểu là mục "Giới tính" (Nam/Nữ/Trẻ em/Em bé) của bộ lọc. Bộ lọc không được lưu giữa các lần tìm kiếm nên mỗi test bắt đầu từ danh sách đầy đủ.

### Yêu thích (`tests/test_wishlist.py`, 16/12/2026)

| Test | Kết quả |
|---|---|
| `WISH_01`, `02`, `04`, `05` | Đạt trong lần chạy đầu tiên (khoảng 4,5 phút cho cả 5 test, gồm đăng nhập/đăng xuất) |
| `WISH_03` | **XFAIL có chủ đích**: CSV mong đợi app yêu cầu đăng nhập, nhưng khi chưa đăng nhập app vẫn cho thêm vào yêu thích (hiện "Đã thêm vào Mục Yêu Thích") |

WISH_03 dùng `xfail(strict=True)`: nếu app đổi sang yêu cầu đăng nhập, test sẽ báo XPASS và fail để nhắc bỏ dấu này. Cần xác nhận với người phụ trách sản phẩm xem đây là thiết kế hay lỗi.

Các test yêu cầu danh sách yêu thích của tài khoản trống từ đầu và chỉ gỡ thứ do chính chúng thêm; WISH_05 bỏ qua (skip) nếu danh sách không trống. Gỡ yêu thích chỉ đổi trái tim, dòng chỉ biến mất sau khi tải lại tab. Mới chạy một lần; chưa kiểm tra lại giỏ hàng bằng tay sau WISH_04 (cleanup không báo lỗi). Các test này đăng nhập hoặc đăng xuất nếu cần, nên tăng số lần đăng nhập mỗi lần chạy.

### Chạy thử bộ demo (16/12/2026)

Chạy cả bộ 12 test 5 lần: 8, 10, 11, 11 và **12/12** đạt. Lần 5 đạt đủ 12 test (xác nhận qua kết quả `12 passed` ở terminal), chạy sau khoảng nghỉ hơn một giờ so với lần 4. Một lần đạt đủ cho thấy bộ test chạy được khi app không báo lỗi đăng nhập, chưa chứng minh nó luôn ổn định. Các lỗi đã tìm ra nguyên nhân và sửa (đợi trang Thành viên vẽ xong trước khi đăng xuất, kéo dài thời gian chờ trình xem ảnh, thử lại tìm kiếm một lần, kiểm tra đăng nhập đáng tin hơn). Lần 4, E2E_01 lỗi vì app báo "Đã xảy ra lỗi hệ thống" lúc đăng nhập (nghi do đăng nhập nhiều lần trong ngày, chưa xác nhận được nguyên nhân). Tổng thời gian khoảng 9–10 phút. Chi tiết ở `DEMO_GUIDE.md`.

Phát hiện: tab Thành viên hiện bố cục như đã đăng nhập (mã vạch, "Hồ sơ", "Mã giảm giá") cả khi chưa đăng nhập, nên `LoginPage.signed_in()` (dấu hiệu `MembershipIconListView-Hồ sơ`) có thể nhận nhầm khách là đã đăng nhập. Fixture `signed_in`/`signed_out` trong `tests/conftest.py` kiểm tra bằng nút "Đăng xuất" trên màn hình Hồ sơ. Test giỏ hàng cần đăng nhập thật (khách thấy "YÊU CẦU ĐĂNG NHẬP"). Hàm `signed_in()` của `LoginPage` chưa được sửa.

## 4. Vấn đề còn lại

- Lỗi hệ thống khi đăng nhập: sau khoảng 15 lần đăng nhập trong vài phút (và lặp lại khi chạy 12 case, sau khoảng 30 lần đăng nhập trong buổi), app trả về "Đã xảy ra lỗi hệ thống. Vui lòng thử lại hoặc quay lại sau." Chưa rõ nguyên nhân (có thể giới hạn tạm thời phía server). Nên đợi vài phút rồi chạy lại `LOGIN_01` riêng, và không chạy bộ test nhiều lần liên tiếp.
- Các case sai (`LOGIN_02`, `04`, `07`) chỉ kiểm tra app vẫn ở form đăng nhập vì các nhãn thông báo lỗi (`UNIQLO_LOGIN_ERROR_TEXT`, `UNIQLO_EMAIL_FORMAT_ERROR_TEXT`...) chưa được điền. Đạt chưa chứng minh app hiển thị đúng thông báo.
- `.env.example` có dòng `UNIQLO_WRONG_PASSWORD=` trống, sẽ làm `LOGIN_02` gửi mật khẩu rỗng. Cần điền giá trị hoặc xóa dòng này.
- Chưa kiểm chứng được LOGIN_09, 13, 16, 17, 19 (email khác hoa thường, giữ phiên sau khi khởi động lại app, bấm Đăng nhập 3 lần, điều hướng Quên mật khẩu/Đăng ký, phím Return) vì app chặn đăng nhập.
- Các case sai và LOGIN_12, 18 "đạt" chỉ nhờ kiểm tra yếu (app vẫn ở form đăng nhập). Khi app đang báo lỗi hệ thống, các case này vẫn có thể đạt mà không phản ánh đúng hành vi cần kiểm tra.

## 5. Việc cần làm tiếp theo

1. Đợi khoảng 15–30 phút, rồi chạy lại `pytest -v -k LOGIN_01` để xác nhận lỗi hệ thống đã hết.
2. Chạy riêng từng case LOGIN_09, 13, 16, 17, 19, cách nhau vài phút, xem `artifacts\` nếu fail rồi sửa locator hoặc nhãn.
3. Lấy thông báo lỗi thật của app và điền vào `.env` để các case sai kiểm tra đúng nội dung.
4. Chạy thử bộ demo trọn vẹn: `pytest -v -m demo`.

## 6. Lưu ý khi chạy

- Dùng tài khoản test riêng. `LOGIN_15` thử sai mật khẩu 5 lần và có thể kích hoạt khóa tạm thời.
- Case mất mạng thay đổi kết nối của emulator trong lúc test và khôi phục lại sau đó.
- Test E2E yêu cầu giỏ hàng trống từ đầu. Nếu giỏ đã có sản phẩm, test dừng và báo lỗi, không tự xóa. Test chỉ xóa sản phẩm do chính nó thêm.
- Test E2E thêm 1 sản phẩm vào giỏ rồi xóa. Không bấm THANH TOÁN, không tạo đơn hàng.
- Giỏ hàng là WebView nên nội dung có thể mất khoảng 10 giây mới hiện.
- Các test giỏ hàng cũng yêu cầu giỏ trống từ đầu và chỉ xóa sản phẩm do chính chúng thêm. Sau mỗi test, fixture `cart_state` đưa app về tab chính.
- Giai đoạn tiếp theo: Chi tiết sản phẩm, Tìm kiếm, Bộ lọc, Yêu thích (cả 5 nhóm chức năng trong kế hoạch 28 test đã có test: giỏ hàng, chi tiết sản phẩm, tìm kiếm, bộ lọc, yêu thích).
