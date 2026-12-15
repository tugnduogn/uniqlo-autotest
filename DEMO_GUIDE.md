# Tài liệu thuyết trình: bộ test demo UNIQLO (12 test)

Tài liệu này để bạn học trước buổi demo. Mọi số liệu lấy từ các lần chạy thật ngày 16/12/2026 trên emulator, app UNIQLO VN 26.10.1.

---

## 1. Tổng quan trong 1 phút

- **Công cụ:** Python + pytest + Appium (UiAutomator2), chạy trên emulator Android.
- **Mô hình:** Page Object. Test (`tests/`) gọi các trang (`LoginPage`, `ProductPage`, `FilterPage`, `CartPage`, `WishlistPage`), các trang đều dựa trên `BasePage`. Nhãn giao diện và cấu hình nằm ở `uniqlo_test/config.py`.
- **Phạm vi:** đăng nhập, tìm kiếm, bộ lọc/sắp xếp, chi tiết sản phẩm, giỏ hàng, yêu thích, cộng một luồng đầu-cuối (E2E). Toàn bộ dự án có 50 lượt chạy; bộ demo chọn **12 test**.
- **An toàn:** bộ test **không bấm thanh toán, không tạo đơn hàng**. Test nào thêm gì vào giỏ hoặc yêu thích thì tự gỡ ra sau khi chạy.
- **Chạy bộ demo (đúng thứ tự trình bày):**

```powershell
pytest -v -m demo tests/test_login.py tests/test_search.py tests/test_filter.py tests/test_product_detail.py tests/test_cart.py tests/test_wishlist.py tests/test_e2e_cart.py
```

Nếu chỉ gõ `pytest -v -m demo`, pytest chạy theo thứ tự tên file (cart, e2e, filter, login, …), không theo thứ tự trình bày.

### Điều kiện trước khi chạy
1. Emulator đang chạy (`adb devices` thấy `device`), Appium đang chạy (`npx appium`).
2. File `.env` có tài khoản test (`UNIQLO_USERNAME`, `UNIQLO_PASSWORD`).
3. **Giỏ hàng và danh sách yêu thích của tài khoản phải trống.** Test sẽ dừng và báo nếu không trống.
4. **Đừng chạy bộ demo nhiều lần liên tiếp** (xem mục 4 và 5).

---

## 2. Bảng 12 test

| # | Chức năng | Test | Mã CSV | Thời gian (lần chạy cuối) |
|---|---|---|---|---|
| 1 | Đăng nhập | `LOGIN_01_valid_credentials` | LOGIN_01 | 24 giây |
| 2 | Đăng nhập | `LOGIN_02_wrong_password` | LOGIN_02 | 29 giây |
| 3 | Tìm kiếm | `SEARCH_01_valid_keyword` | SEARCH_01 | 6 giây |
| 4 | Tìm kiếm | `SEARCH_02_no_results` | SEARCH_02 | 4 giây |
| 5 | Bộ lọc | `FILTER_01_filter_by_gender_category` | FILTER_01 | 12 giây |
| 6 | Bộ lọc | `FILTER_04_sort_by_price` | FILTER_04 | 72 giây |
| 7 | Chi tiết | `DETAIL_01_view_product_detail` | DETAIL_01 | 5 giây |
| 8 | Chi tiết | `DETAIL_04_gallery_zoom_and_swipe` | DETAIL_04 | 5 giây |
| 9 | Giỏ hàng | `CART_ADD_01_add_product_success` | CART_ADD_01 | 45 giây |
| 10 | Giỏ hàng | `CART_02_update_quantity` | CART_02 | 77 giây |
| 11 | Yêu thích | `WISH_01_add_to_wishlist` | WISH_01 | 25 giây |
| 12 | Tổng hợp | `E2E_01_login_cart_logout` | (luồng riêng) | khoảng 95–110 giây khi đạt |

Tổng thời gian cả bộ: khoảng **9–10 phút** (đã gồm thời gian khởi động phiên Appium cho mỗi test).

---

## 3. Chi tiết từng test

Mỗi mục có: mục đích, test làm gì, kiểm tra gì, nên nói gì, và giới hạn cần biết.

### 1. LOGIN_01: Đăng nhập thành công
- **Mục đích:** người dùng có tài khoản đăng nhập được.
- **Test làm gì:** vào tab Thành viên, mở màn hình đăng nhập (tự đăng xuất trước nếu đang đăng nhập), nhập email và mật khẩu từ `.env`, bấm ĐĂNG NHẬP.
- **Kiểm tra:** sau khi đăng nhập app thấy nút "Đăng xuất" (trên màn hình hồ sơ) hoặc mục "Hồ sơ" (trên tab Thành viên). Dấu hiệu thứ hai có thể nhận nhầm khách là đã đăng nhập (xem mục 4), nhưng sau khi đăng nhập thật app dừng ở màn hình hồ sơ nên thực tế thấy "Đăng xuất".
- **Nên nói:** "Test bắt đầu từ trạng thái bất kỳ và tự đưa app về màn hình đăng nhập, vì thiết bị giữ trạng thái giữa các test."
- **Giới hạn:** CSV mong đợi "hiển thị đúng tên người dùng". Test này **chưa kiểm tra tên** vì biến `UNIQLO_EXPECTED_ACCOUNT_NAME` chưa được đặt.

### 2. LOGIN_02: Sai mật khẩu
- **Mục đích:** mật khẩu sai thì không vào được.
- **Test làm gì:** nhập email đúng, mật khẩu sai, bấm ĐĂNG NHẬP.
- **Kiểm tra:** app **không** đăng nhập và vẫn ở form đăng nhập.
- **Nên nói:** "Đây là test âm tính, kiểm tra hệ thống từ chối thông tin sai."
- **Giới hạn quan trọng:** biến `UNIQLO_LOGIN_ERROR_TEXT` trong `.env` đang **trống**, nên test **chưa kiểm tra nội dung thông báo lỗi** mà chỉ kiểm tra "vẫn ở form, chưa đăng nhập". Nếu bị hỏi, trả lời thẳng như vậy. Test này cũng để app ở trạng thái đăng xuất.

### 3. SEARCH_01: Tìm kiếm từ khoá hợp lệ
- **Mục đích:** tìm "Heattech" ra danh sách sản phẩm liên quan.
- **Test làm gì:** mở ô tìm kiếm, gõ "Heattech", Enter.
- **Kiểm tra:** nhãn "N (các) sản phẩm" lớn hơn 0 (khi khảo sát là 97); mọi ô sản phẩm trên màn hình đều có giá "VND"; ít nhất một ô chứa chữ "Heattech".
- **Nên nói:** "Kiểm tra cả số lượng, giá và độ liên quan của kết quả."
- **Giới hạn:** CSV mong đợi có hình ảnh. App chỉ lộ một đoạn văn bản gộp (tên + giá) cho mỗi ô, ảnh không có phần tử riêng, nên **không kiểm tra ảnh riêng**.

### 4. SEARCH_02: Từ khoá không có kết quả
- **Mục đích:** từ khoá vô nghĩa không làm app lỗi và có gợi ý.
- **Test làm gì:** tìm `xyzabc123`.
- **Kiểm tra:** hiện "Không có kết quả nào chứa cụm từ tìm kiếm của bạn.", đếm "0 (các) sản phẩm", không có ô sản phẩm nào, và có gợi ý "Tìm theo danh mục".
- **Nên nói:** "Khớp đúng kỳ vọng CSV: thông báo không tìm thấy và gợi ý danh mục."

### 5. FILTER_01: Lọc theo danh mục (Giới tính = NAM)
- **Mục đích:** bộ lọc thu hẹp đúng danh sách.
- **Test làm gì:** tìm "Heattech" (97 sản phẩm), mở Bộ lọc, mở mục "Giới tính", tích NAM, bấm XEM.
- **Kiểm tra:** số sản phẩm giảm (khi khảo sát từ 97 xuống 32), rồi mở sản phẩm đầu tiên và thấy dòng "Kích cỡ: NAM ...".
- **Nên nói:** "Không chỉ đếm số lượng mà còn mở một sản phẩm để xác nhận nó đúng là đồ nam."
- **Giới hạn:** chỉ kiểm tra **sản phẩm đầu tiên**, không kiểm tra cả danh sách. "Danh mục" trong CSV được hiểu là mục "Giới tính" (Nam/Nữ/Trẻ em/Em bé) của bộ lọc.

### 6. FILTER_04: Sắp xếp theo giá
- **Mục đích:** sắp xếp giá tăng/giảm đúng thứ tự.
- **Test làm gì:** đọc giá khoảng 16 sản phẩm đầu theo thứ tự mặc định; chọn "Từ thấp đến cao" và đọc lại; chọn "Từ cao đến thấp" và đọc lại.
- **Kiểm tra:** danh sách tăng dần đúng thứ tự, sản phẩm đầu không đắt hơn bất kỳ giá nào thấy ở thứ tự mặc định; danh sách giảm dần cũng đúng và sản phẩm đầu đắt nhất.
- **Nên nói:** "So với thứ tự mặc định để tránh trường hợp danh sách tình cờ đã đúng thứ tự."
- **Lưu ý:** đây là test **chậm nhất trong nhóm chức năng thường** (72 giây) vì phải cuộn danh sách nhiều lần. Hãy chuẩn bị nói vài câu về cách kiểm tra trong lúc chờ.
- **Giới hạn:** chỉ đọc khoảng 16 sản phẩm đầu, không đọc hết danh sách.

### 7. DETAIL_01: Xem chi tiết sản phẩm
- **Mục đích:** trang sản phẩm hiển thị đủ thông tin.
- **Test làm gì:** tìm "Heattech", mở sản phẩm đầu còn hàng.
- **Kiểm tra:** có tên, giá, điểm đánh giá (khi khảo sát: 4.9 trên 5 sao từ 903 lượt), bộ đếm ảnh bắt đầu từ 1, có tuỳ chọn màu và size, có mục "Mô tả" và "Chi Tiết".
- **Nên nói:** "Một test bao quát các thành phần chính của trang sản phẩm."

### 8. DETAIL_04: Vuốt và phóng to ảnh
- **Mục đích:** xem được nhiều ảnh và phóng to.
- **Test làm gì:** vuốt ngang ảnh, rồi bấm vào ảnh để mở trình xem toàn màn hình, rồi bấm Back.
- **Kiểm tra:** bộ đếm đổi từ 1 sang 2 sau khi vuốt; trình xem toàn màn hình mở ra và có bộ đếm trang; sau khi đóng, trang sản phẩm quay lại.
- **Nên nói:** "Đây là phần dễ nhìn nhất khi demo vì thấy ảnh chuyển trang."
- **Lưu ý:** trình xem đôi khi mất vài giây mới hiện xong ("Loading"), test đã chờ tới 40 giây.

### 9. CART_ADD_01: Thêm sản phẩm vào giỏ
- **Mục đích:** thêm sản phẩm thành công, đúng màu, size, số lượng 1.
- **Test làm gì:** đảm bảo đã đăng nhập (giỏ hàng cần đăng nhập), kiểm tra giỏ đang trống, tìm "Heattech", chọn màu/size, bấm THÊM VÀO GIỎ HÀNG, mở giỏ.
- **Kiểm tra:** giỏ có đúng tên sản phẩm với màu và size đã chọn, đúng 1 dòng, số lượng 1.
- **Cuối test:** xoá sản phẩm vừa thêm để giỏ trở lại trống.
- **Nên nói:** "Giỏ hàng là WebView, hiển thị chậm và lúc đầu có thể hiện trạng thái trống giả. Page Object đã xử lý bằng cách chờ dòng sản phẩm thật xuất hiện."

### 10. CART_02: Đổi số lượng
- **Mục đích:** tăng/giảm số lượng thì tổng tiền cập nhật đúng.
- **Test làm gì:** thêm 1 sản phẩm, mở giỏ, bấm tăng rồi giảm.
- **Kiểm tra:** ở số lượng 1, 2, rồi 1, cả "Tổng" của dòng và tổng đơn hàng bằng **giá đơn vị × số lượng** (ví dụ 293.000 → 586.000 → 293.000 VND).
- **Lưu ý:** tổng tiền cập nhật chậm, có khi hơn 10 giây, nên test chờ chứ không kiểm tra ngay (77 giây).

### 11. WISH_01: Thêm vào yêu thích
- **Mục đích:** bấm tim thì sản phẩm vào danh sách yêu thích.
- **Test làm gì:** đảm bảo đã đăng nhập, kiểm tra danh sách yêu thích trống, mở một sản phẩm, bấm "THÊM VÀO MỤC YÊU THÍCH", đóng bảng xác nhận, mở tab Yêu thích.
- **Kiểm tra:** tim trên trang sản phẩm đổi sang "ĐÃ THÊM"; tab Yêu thích có đúng 1 sản phẩm với đúng tên.
- **Cuối test:** gỡ sản phẩm để danh sách trở lại trống.
- **Điểm nên biết (không thuộc bộ demo, nhưng có thể bị hỏi):** `WISH_03` đang được đánh dấu xfail vì app **cho khách thêm yêu thích mà không cần đăng nhập**, trái với tài liệu test (yêu cầu đăng nhập). Chưa rõ là thiết kế hay lỗi.

### 12. E2E_01: Luồng đầu-cuối
- **Mục đích:** một luồng thực tế liền mạch.
- **Test làm gì:** đăng nhập, kiểm tra giỏ trống, tìm sản phẩm, chọn màu/size, thêm vào giỏ, kiểm tra trong giỏ, xoá khỏi giỏ, đăng xuất.
- **Kiểm tra:** đăng nhập thành công; giỏ có đúng sản phẩm và đúng 1 dòng; sau khi xoá thì giỏ trống.
- **Nên nói:** "Không bấm thanh toán, không tạo đơn hàng."
- **Nên để cuối bộ demo** vì dài nhất và có đăng nhập, đăng xuất.

---

## 4. Kết quả chạy thử ngày 16/12/2026 (trung thực)

Cả bộ demo được chạy thử 5 lần để chuẩn bị. **Lần 5 đạt đủ 12/12** (xác nhận qua kết quả `12 passed` ở terminal); 4 lần đầu chưa đủ.

| Lần | Kết quả | Nguyên nhân các test không đạt |
|---|---|---|
| 1 | 8 đạt, 4 lỗi | LOGIN_01 (đăng xuất chưa kịp), DETAIL_04 (trình xem ảnh chậm), 2 test giỏ hàng (giỏ cần đăng nhập, app đang đăng xuất) |
| 2 | 10 đạt, 2 lỗi | 2 test giỏ hàng: bản kiểm tra đăng nhập cũ nhận nhầm khách là đã đăng nhập |
| 3 | 11 đạt, 1 lỗi | FILTER_01 lỗi ở bước tìm kiếm chuẩn bị (thỉnh thoảng danh sách không hiện) |
| 4 | 11 đạt, 1 lỗi | E2E_01: app báo "Đã xảy ra lỗi hệ thống" lúc đăng nhập |
| 5 (cuối) | **12 đạt** | Không có. Chạy sau khoảng nghỉ hơn một giờ so với lần 4 |

Sau mỗi lần tôi đã sửa nguyên nhân gốc. Cụ thể:
- Đợi trang Thành viên vẽ xong trước khi đăng xuất.
- Kéo dài thời gian chờ trình xem ảnh.
- Kiểm tra đăng nhập đáng tin hơn (vào Hồ sơ và tìm nút "Đăng xuất").
- Tự thử lại một lần khi tìm kiếm không ra danh sách.

**Cả 12 test đã đạt cùng lúc ở lần 5.** Lần 4, E2E_01 lỗi vì app báo lỗi hệ thống lúc đăng nhập (không phải do code test); E2E_01 đã đạt ở lần 1, 2, 3 và 5. Một lần đạt đủ chưa chứng minh là bộ test luôn ổn định, nên đừng nói quá khi được hỏi.

### Hai điều nên biết
1. **Lỗi hệ thống khi đăng nhập:** sau nhiều lần đăng nhập trong thời gian ngắn, app từng trả "Đã xảy ra lỗi hệ thống. Vui lòng thử lại hoặc quay lại sau." (gặp ở lần 4). Nguyên nhân chưa được xác nhận: chỉ biết là nó xuất hiện sau nhiều lần đăng nhập và hết sau một khoảng nghỉ (lần 5 đạt đủ). Dựa theo ghi nhận trước, thường cần chờ **15–30 phút**.
2. **Dấu hiệu "đã đăng nhập" ở tab Thành viên không đáng tin:** tab này hiện bố cục như đã đăng nhập (mã vạch, Hồ sơ, Mã giảm giá) **ngay cả khi chưa đăng nhập**. Cách kiểm tra đáng tin là vào Hồ sơ và thấy nút "Đăng xuất".

---

## 5. Khuyến nghị cho ngày demo

1. **Đã có một lần 12/12 (lần 5).** Nếu muốn chắc thêm, sáng mai chờ ít nhất 30 phút sau lần chạy cuối cùng rồi chạy lại **MỘT** lần, không bắt buộc. Đừng chạy thử nhiều lần liên tiếp.
2. Trước khi chạy: giỏ hàng và danh sách yêu thích phải trống; emulator và Appium đang chạy.
3. Nếu muốn giảm số lần đăng nhập, có thể chạy theo thứ tự này (LOGIN_02 để gần cuối vì nó làm app đăng xuất, các test giỏ hàng và yêu thích cần đăng nhập). Thứ tự này **chưa được chạy thử**:

```powershell
pytest -v -m demo tests/test_login.py::test_LOGIN_01_valid_credentials tests/test_search.py tests/test_filter.py tests/test_product_detail.py tests/test_cart.py tests/test_wishlist.py tests/test_login.py::test_LOGIN_02_wrong_password tests/test_e2e_cart.py
```

4. **Phương án dự phòng:** nếu một test lỗi giữa chừng, chạy riêng nhóm đó, ví dụ `pytest -v tests/test_cart.py`. Nếu app báo lỗi hệ thống khi đăng nhập thì bỏ qua các test cần đăng nhập (LOGIN_01, giỏ hàng, yêu thích, E2E) và demo phần còn lại (tìm kiếm, bộ lọc, chi tiết sản phẩm không cần đăng nhập).
5. Nên **quay video** một lần chạy thành công làm dự phòng nếu emulator trục trặc.
6. Nếu có thể, hãy chạy thử và quan sát một lần các test dài (FILTER_04, CART_02, E2E_01) để biết lúc nào "đứng im" là bình thường, vì chúng đang chờ giao diện WebView.

---

## 6. Câu hỏi có thể gặp và cách trả lời

| Câu hỏi | Trả lời |
|---|---|
| Sao không chạy cả 50 test? | Mất rất lâu và app giới hạn số lần đăng nhập. Bộ demo chọn 1–2 test tiêu biểu mỗi chức năng. |
| Có tạo đơn hàng thật không? | Không. Bộ test không bấm thanh toán và không tạo đơn. |
| Test có để lại dữ liệu trong tài khoản không? | Giỏ hàng và yêu thích được dọn sau test. Từ khoá tìm kiếm thì để lại trong lịch sử của app. |
| Sao có test phải chờ lâu? | Giỏ hàng và bộ lọc là WebView, hiển thị chậm; test chờ cho tới khi trạng thái ổn định thay vì chờ cố định. |
| Test nào chưa đáng tin? | LOGIN_02 chưa kiểm tra nội dung thông báo lỗi; LOGIN_01 chưa kiểm tra tên người dùng; FILTER_01 chỉ kiểm tra sản phẩm đầu; SEARCH_01 không kiểm tra ảnh. |
| Còn thiếu gì? | Thanh toán/xác nhận đơn (làm test tay vì sẽ tạo đơn thật), lịch sử đơn hàng, tìm cửa hàng, MySize, hồ sơ. Một số case Login chưa được xác nhận (LOGIN_09/13/16/17/19). |
| Có bug nào phát hiện được không? | Có một điểm lệch so với tài liệu: khách chưa đăng nhập vẫn thêm được yêu thích (WISH_03). Ngoài ra tab Thành viên hiện bố cục như đã đăng nhập cho cả khách. |
