# BUG_REPORT - Toolshop BUGGY (Sprint 3)

Một lỗi chỉ được tính khi: chạy **xanh trên PROD**, **đỏ trên BUGGY**, sai hành vi nghiệp vụ (không do khác dữ liệu, khác môi trường hay test viết sai), có bằng chứng kèm theo và mô tả rõ kỳ vọng so với thực tế. Nhiều test đỏ do cùng một nguyên nhân nghiệp vụ được gộp thành 1 lỗi.

**Cập nhật ngày 15/12/2026: 7 lỗi độc lập** — năm lỗi lịch sử bên dưới và hai lỗi
BUG-007/BUG-008 mới được trợ lý tái hiện trên Docker nội bộ. Đây là lỗi trong ứng dụng
Toolshop dành cho thực hành kiểm thử, không phải phát hiện về Google AI Pro.
Lượt chạy mới: PROD Chromium 37 passed; Firefox/WebKit tổng 59 passed, sau đó bổ sung
BDD WebKit và smoke (9 passed). BUGGY: **14 failed, 22 passed, 1 error** trong 37 case.
Chi tiết môi trường, phạm vi và bằng chứng ở cuối file; chưa khẳng định thành viên
khác trong nhóm đã tái hiện thủ công.

- **Lượt chạy đối chiếu cục bộ**: `BASE_URL=https://with-bugs.practicesoftwaretesting.com API_URL=https://api-with-bugs.practicesoftwaretesting.com ROUTE_PREFIX=/# pytest -n 2 -v --screenshot only-on-failure --tracing retain-on-failure`, ngày `2026-12-11`, nhánh `sprint-3/buggy-ci` (`10 failed, 18 passed, 1 error` trên BUGGY; toàn bộ `29 passed` trên PROD).
- **Tổng số lỗi lịch sử có cơ sở sau audit 11–13/12**: **5 lỗi** (`BUG-001`, `BUG-002`, `BUG-004`, `BUG-005`, `BUG-006`). `BUG-003` không tính; xem phân loại bên dưới.

| Mã lỗi | Chức năng | Tiêu đề | Mức độ | Test phát hiện |
| --- | --- | --- | --- | --- |
| BUG-001 | Chi tiết sản phẩm / Thêm vào giỏ | Thông báo thêm vào giỏ hiện lỗi `"Oeps, something went wrong."` thay vì xác nhận thành công | High | `tests/ui/test_smoke.py::test_add_three_claw_hammers_updates_cart_badge` |
| BUG-002 | Giỏ hàng | Thành tiền dòng sản phẩm trong giỏ hiển thị `$0.00` thay vì `đơn giá × số lượng` | Critical | `tests/ui/test_cart_ui.py::test_cart_line_price_equals_unit_price_times_quantity` |
| BUG-004 | Đăng nhập | Gửi form đăng nhập trống không hiện lỗi bắt buộc từng ô mà hiện `"Invalid email or password"` | High | `tests/ui/test_account_contact.py::test_login_empty_form_shows_required_errors` |
| BUG-005 | API tìm kiếm sản phẩm | `GET /products/search?q=wrench` trả về cả các sản phẩm không phải cờ lê | High | `tests/api/test_products_api.py::test_search_api_returns_only_matching_names[wrench]` |
| BUG-006 | Thanh điều hướng & Tìm kiếm | Nhãn nút/menu bị sai chính tả: `"Contakt"` thay vì `"Contact"` và `"Serch"` thay vì `"Search"` | Low | `tests/ui/test_catalog.py::test_header_displays_contact_and_search_labels` |
| BUG-007 | API đăng ký | Phản hồi thành công trả về trường password với giá trị không rỗng | High | `tests/api/test_users_api.py::test_register_response_does_not_expose_password` |
| BUG-008 | Bộ lọc giá | Mức giá tối đa 20 vẫn hiển thị Bolt Cutters giá 48.41 | Medium | `tests/ui/test_interactions.py::test_price_slider_max_20_shows_only_products_up_to_20` |

---

## BUG-001 - Thông báo thêm vào giỏ hiện lỗi "Oeps, something went wrong." thay vì xác nhận thành công

- **Chức năng:** Chi tiết sản phẩm — Thêm vào giỏ hàng
- **Môi trường:** `https://with-bugs.practicesoftwaretesting.com` (xanh trên PROD `https://practicesoftwaretesting.com`)
- **Các bước tái hiện:**
  1. Mở trang chủ `https://with-bugs.practicesoftwaretesting.com/#/`.
  2. Chọn sản phẩm **Claw Hammer** để mở trang chi tiết.
  3. Nhập số lượng `3` và bấm **Add to cart**.
  4. Quan sát thông báo toast xuất hiện ở góc trên bên phải.
- **Kết quả mong đợi:** Hiện thông báo xác nhận chứa `Product added to shopping cart`.
- **Kết quả thực tế:** Hiện toast lỗi màu đỏ (`bg-danger`) với nội dung `Oeps, something went wrong.` dù sản phẩm vẫn được thêm vào giỏ.
- **Test phát hiện:** `tests/ui/test_smoke.py::test_add_three_claw_hammers_updates_cart_badge`
- **Đối chiếu PROD / BUGGY:** PROD: `PASSED` | BUGGY: `FAILED` (`Locator expected to contain text 'Product added to shopping cart'`, actual: `" Oeps, something went wrong. "`).
- **Bằng chứng:** ![BUG-001 - Toast lỗi khi thêm vào giỏ](screenshots/BUG-001.png) — trace đầy đủ trong artifact `report-buggy`.

---

## BUG-002 - Thành tiền dòng sản phẩm trong giỏ hiển thị $0.00 thay vì đơn giá × số lượng

- **Chức năng:** Giỏ hàng — Tính thành tiền theo dòng
- **Môi trường:** `https://with-bugs.practicesoftwaretesting.com` (xanh trên PROD `https://practicesoftwaretesting.com`)
- **Các bước tái hiện:**
  1. Mở trang chủ `https://with-bugs.practicesoftwaretesting.com/#/`.
  2. Mở sản phẩm **Combination Pliers** (đơn giá `$14.15`).
  3. Nhập số lượng `2` và bấm **Add to cart**.
  4. Bấm biểu tượng giỏ hàng trên thanh điều hướng để vào `/#/checkout`.
- **Kết quả mong đợi:** Cột thành tiền dòng sản phẩm hiển thị `$28.30` (`$14.15 × 2`) và tổng giỏ hàng bằng tổng các dòng.
- **Kết quả thực tế:** Cột thành tiền dòng sản phẩm hiển thị `$0.00` (`cart.line_totals() == [0.0]`).
- **Test phát hiện:** `tests/ui/test_cart_ui.py::test_cart_line_price_equals_unit_price_times_quantity`
- **Đối chiếu PROD / BUGGY:** PROD: `PASSED` (`[28.3]`) | BUGGY: `FAILED` (`assert [0.0] == [28.3 ± 2.8e-05]`).
- **Bằng chứng:** ![BUG-002 - Thành tiền dòng hiển thị $0.00](screenshots/BUG-002.png) — trace đầy đủ trong artifact `report-buggy`.

---

## BUG-004 - Gửi form đăng nhập trống không báo lỗi bắt buộc từng trường

- **Chức năng:** Xác thực — Kiểm tra hợp lệ form đăng nhập
- **Môi trường:** `https://with-bugs.practicesoftwaretesting.com` (xanh trên PROD `https://practicesoftwaretesting.com`)
- **Các bước tái hiện:**
  1. Mở trang đăng nhập `https://with-bugs.practicesoftwaretesting.com/#/auth/login`.
  2. Để trống cả hai ô **Email** và **Password**.
  3. Bấm nút **Login**.
- **Kết quả mong đợi:** Hiển thị thông báo lỗi bắt buộc cho từng trường: `Email is required` và `Password is required`.
- **Kết quả thực tế:** Không hiển thị `email-error` hay `password-error`; trang hiển thị thông báo sai ngữ cảnh `Invalid email or password`.
- **Test phát hiện:** `tests/ui/test_account_contact.py::test_login_empty_form_shows_required_errors`
- **Đối chiếu PROD / BUGGY:** PROD: `PASSED` | BUGGY: `FAILED` (`get_by_test_id("email-error")` not found).
- **Bằng chứng:** ![BUG-004 - Form đăng nhập trống thiếu lỗi bắt buộc từng trường](screenshots/BUG-004.png) — trace đầy đủ trong artifact `report-buggy`.

---

## BUG-005 - API tìm kiếm GET /products/search?q=wrench trả về sản phẩm không liên quan

- **Chức năng:** API tìm kiếm sản phẩm (`GET /products/search`)
- **Môi trường:** `https://api-with-bugs.practicesoftwaretesting.com` (xanh trên PROD `https://api.practicesoftwaretesting.com`)
- **Các bước tái hiện:**
  1. Gửi yêu cầu HTTP `GET https://api-with-bugs.practicesoftwaretesting.com/products/search?q=wrench` với header `Accept: application/json`.
  2. Kiểm tra trường `name` của từng phần tử trong mảng `data` trả về.
- **Kết quả mong đợi:** Mọi sản phẩm trả về đều có tên chứa từ khóa `wrench` (không phân biệt hoa thường).
- **Kết quả thực tế:** API trả về 4 sản phẩm gồm `['Adjustable Wrench', 'Angled Spanner', 'Phillips Screwdriver', 'Circular Saw']` — có 3 sản phẩm không chứa `wrench`.
- **Test phát hiện:** `tests/api/test_products_api.py::test_search_api_returns_only_matching_names[wrench]`
- **Đối chiếu PROD / BUGGY:** PROD: `PASSED` | BUGGY: `FAILED` (`AssertionError: ['Adjustable Wrench', 'Angled Spanner', 'Phillips Screwdriver', 'Circular Saw']`).
- **Bằng chứng:** Log phản hồi JSON trong `report-buggy.html` (artifact `report-buggy`) và log pytest của lượt đối chiếu BUGGY. [Ảnh trích nguyên văn assertion của lượt chạy mới](screenshots/BUG-005-api.png); ảnh là bản trình bày đoạn log JUnit, không phải ảnh giao diện ứng dụng.

---

## BUG-006 - Nhãn thanh điều hướng và nút tìm kiếm sai chính tả ("Contakt", "Serch")

- **Chức năng:** Giao diện trang chủ — Thanh điều hướng và thanh tìm kiếm
- **Môi trường:** `https://with-bugs.practicesoftwaretesting.com` (xanh trên PROD `https://practicesoftwaretesting.com`)
- **Các bước tái hiện:**
  1. Mở trang chủ `https://with-bugs.practicesoftwaretesting.com/#/`.
  2. Quan sát liên kết liên hệ trên thanh điều hướng (`data-test="nav-contact"`) và nút tìm kiếm ở cột trái (`data-test="search-submit"`).
- **Kết quả mong đợi:** Liên kết điều hướng hiển thị `Contact` và nút tìm kiếm hiển thị `Search`.
- **Kết quả thực tế:** Liên kết hiển thị `Contakt` và nút tìm kiếm hiển thị `Serch`.
- **Test phát hiện:** `tests/ui/test_catalog.py::test_header_displays_contact_and_search_labels`
- **Đối chiếu PROD / BUGGY:** PROD: `PASSED` | BUGGY: `FAILED` (`Expected: 'Contact'`, `Actual: 'Contakt'`).
- **Bằng chứng:** ![BUG-006 - Nhãn Contakt và Serch trên trang chủ BUGGY](screenshots/BUG-006.png) — trace đầy đủ trong artifact `report-buggy`.

---

## BUG-007 - Phản hồi đăng ký trả trường password

- **Chức năng:** API đăng ký tài khoản.
- **Môi trường:** Docker nội bộ `sprint5-with-bugs:2.5`, API `http://localhost:8091`;
  đối chiếu `sprint5:2.5` trên cùng máy. Tái hiện ngày 15/12/2026.
- **Các bước tái hiện:**
  1. Đăng ký tài khoản mới do nhóm tự tạo bằng payload mà fixture `register_user` hỗ trợ.
  2. Kiểm tra status 201 và danh sách khóa trong JSON phản hồi.
  3. Kiểm tra trường `password` có tồn tại và có rỗng không, không công bố giá trị.
- **Kết quả mong đợi:** Phản hồi đăng ký không có trường `password`, kể cả bản dẫn xuất.
- **Kết quả thực tế:** Khóa trả về chứa `password`; kiểm tra bổ sung ghi nhận chuỗi
  64 ký tự hex, không rỗng, khác mật khẩu gửi lên. Không kết luận thuật toán băm và
  không mô tả đây là lộ mật khẩu rõ.
- **Test phát hiện:** `tests/api/test_users_api.py::test_register_response_does_not_expose_password`.
- **Đối chiếu:** PROD passed; BUGGY failed với
  `Registration must omit password; returned keys: ['first_name', 'last_name', 'address', 'phone', 'dob', 'password', 'email', 'city', 'state', 'country', 'postcode', 'role', 'id']`.
- **Tác động và đề xuất:** API trả dữ liệu liên quan mật khẩu không cần thiết cho client;
  loại trường này trong serialization/resource. Cần xác minh thuật toán và cách sử dụng
  giá trị trước khi kết luận thêm về khả năng khai thác.
- **Bằng chứng:** [Ảnh trích assertion thực tế](screenshots/BUG-007-password-field.png)
  được trình bày từ log JUnit; dữ liệu tài khoản đã lược bỏ. Báo cáo nguồn là
  `report-buggy-20261215.html` và `test-results/buggy-20261215.xml` (không commit kết quả chạy).

## BUG-008 - Mức giá tối đa 20 vẫn hiển thị giá 48.41

- **Chức năng:** Bộ lọc khoảng giá trên catalog.
- **Môi trường:** Docker nội bộ `sprint5-with-bugs:2.5`, UI `http://localhost:4200/#/`;
  PROD là `sprint5:2.5`. Tái hiện ngày 15/12/2026.
- **Các bước tái hiện:**
  1. Mở trang chủ bằng context mới, không chọn bộ lọc khác.
  2. Focus tay nắm tối đa và nhấn PageDown bốn lần như test.
  3. Chờ phản hồi cuối và lưới hiển thị đúng danh sách tên của phản hồi.
  4. Kiểm tra `aria-valuenow=20` rồi đọc giá tất cả thẻ đang hiển thị.
- **Kết quả mong đợi:** Danh sách không rỗng và tất cả giá <= 20.
- **Kết quả thực tế:** Giá trị slider đã là 20 nhưng danh sách giá là
  `[14.15, 12.01, 48.41, 14.24, 9.17, 13.41, 12.58, 11.48, 11.14]`.
  Sản phẩm Bolt Cutters có giá 48.41. Không kết luận nguyên nhân nằm ở UI hay API
  chỉ từ assertion này.
- **Test phát hiện:** `tests/ui/test_interactions.py::test_price_slider_max_20_shows_only_products_up_to_20`.
- **Đối chiếu:** PROD passed ở ba browser; BUGGY failed tại assertion giới hạn giá,
  sau khi assertion giá trị slider và danh sách tên đã passed. Trợ lý chạy lại thao tác
  độc lập, thu được cùng chín giá; đây không phải bản ghi tái hiện của thành viên khác.
- **Tác động và đề xuất:** Kết quả lọc không đúng mức giá người dùng chọn. Xác minh
  tham số lọc gửi đi và điều kiện truy vấn phía API; giữ test hiện tại làm regression.
- **Bằng chứng:** [Ảnh toàn trang khi tái hiện](screenshots/BUG-008-slider.png), hiển thị
  đồng thời slider 20 và Bolt Cutters 48.41. Trace của test nằm trong thư mục node tương
  ứng thuộc `test-results/buggy-20261215/`.

## Không tính (Phân loại các test đỏ không phải lỗi nghiệp vụ độc lập)

Theo mục 4.3 bài đọc buổi 4 và hướng dẫn Sprint 3, các test đỏ dưới đây đã được kiểm tra log và **không tính** vào tổng số lỗi có cơ sở:

| Node ID | Trạng thái BUGGY | Phân loại | Lý do loại trừ |
| --- | --- | --- | --- |
| `tests/ui/test_catalog.py::test_search_unknown_keyword_shows_no_results_message` | FAILED | Không tính BUG-003: khác thông báo/locator | Snapshot CI vẫn có `0 products found for 'zzz-no-such-tool'`; không đủ cơ sở nói thiếu thông báo nghiệp vụ. Test đang đòi đúng `data-test=no-results` và chuỗi của PROD |
| `tests/ui/test_network.py::test_home_with_empty_product_list_shows_no_results` | FAILED | Không tính: cùng giả định về thông báo/locator | Chưa chứng minh lỗi nghiệp vụ độc lập; không cộng vào số lỗi |
| `tests/api/test_carts_api.py::test_cart_add_product_quantity_two_is_stored` | ERROR | Khác môi trường | Bản BUGGY (`sprint5-with-bugs`) lưu giỏ hàng ở `sessionStorage`, không có endpoint `POST /carts` (trả HTTP 404) |
| `tests/ui/test_account_contact.py::test_logged_in_account_page_shows_user_menu` | FAILED | Khác môi trường | Bản BUGGY lưu token đăng nhập ở `sessionStorage` thay vì `localStorage`, nên `storage_state` không khôi phục phiên đăng nhập |
| `tests/ui/test_cart_ui.py::test_cart_continue_shopping_returns_to_home` | FAILED | Khác môi trường | Trang giỏ hàng bản BUGGY không gắn thuộc tính `data-test="continue-shopping"` như bản PROD |
| `tests/ui/test_contact_ai.py::test_contact_non_empty_attachment_shows_error` | FAILED | Khác môi trường / hành vi form cũ | Form liên hệ bản BUGGY báo `Subject is required` dù đã chọn `webmaster` trước khi kiểm tra tệp đính kèm; cần xác minh thêm trước khi tính thành lỗi riêng |


## Bằng chứng CI và phạm vi xác minh

Lượt CI [48731604539](https://github.com/letrungviet2005/toolshop-automation/actions/runs/48731604539), commit `85e3904`, ngày 11/12/2026:
- Ba artifact PROD `report-chromium`, `report-firefox`, `report-webkit`: mỗi báo cáo 29 Passed.
- `report-buggy`: 10 Failed, 18 Passed, 1 Error; 11 trace và 9 screenshot.
- BUG-005 có log phản hồi và `test-results/tests-api-test-products-api-py-test-search-api-returns-only-matching-names-wrench/trace.zip` trong artifact.
- BUG-003 được loại sau khi đọc toàn bộ snapshot; giữ mã để truy vết lịch sử, không đánh số lại các lỗi còn lại.
- Năm lỗi đủ cơ sở tương ứng ngưỡng từ 5 lỗi trong rubric (1,5 điểm); việc tái hiện thủ công bởi thành viên khác còn chờ xác nhận.

Kết quả trên là baseline trước tích hợp BDD và hai tương tác UI; không dùng số 29 để mô tả suite tích hợp mới.


## Đối chiếu suite tích hợp 33 case

Lượt [48802339933](https://github.com/letrungviet2005/toolshop-automation/actions/runs/48802339933), commit `6bc5deb`, ngày 11/12/2026:

| Môi trường / artifact | Kết quả đọc từ HTML |
| --- | --- |
| PROD / report-chromium | 33 Passed |
| PROD / report-firefox | 33 Passed |
| PROD / report-webkit | 33 Passed |
| BUGGY / report-buggy | 13 Failed, 19 Passed, 1 Error; 14 trace và 12 screenshot |

Các lỗi BUG-001, BUG-002, BUG-004, BUG-005, BUG-006 vẫn được test tương ứng phát hiện. Tổng lỗi được giữ ở **5**, không cộng theo số test đỏ.

- Hai Examples BDD cùng đỏ vì tiền dòng bằng 0 (`0.0` so với `14.15` và `34.44`): cùng nguyên nhân BUG-002, không tính thêm lỗi.
- Hai ca kiểm trạng thái rỗng vẫn không tính BUG-003, theo phân tích snapshot và giả định chuỗi/locator ở phần trên.
- API giỏ hàng không tồn tại, phiên đăng nhập không khôi phục, locator Continue Shopping và hành vi form upload cũ vẫn thuộc phần khác môi trường/chưa đủ cơ sở đã phân loại.
- Test thanh trượt mới: giá trị max đạt 20 và danh sách khớp phản hồi, nhưng có giá `48.41` nên assertion giới hạn giá thất bại. Giữ là ứng viên cần thành viên tái hiện, chưa đưa vào danh sách 5 lỗi đã báo cáo.
- Test mở tab mới pass trên BUGGY. Không sửa assertion hoặc bỏ test để làm job BUGGY xanh.

Tải artifact `report-buggy` của lượt trên để xem HTML, screenshot và trace theo node ID. Kết quả này bổ sung cho baseline 29 case; số case khác nhau do đã tích hợp BDD và hai tương tác UI.


## Minh chứng hiện hành cho bản FINAL

- **Lượt CI trên `main`:** [CI main 49100942835](https://github.com/letrungviet2005/toolshop-automation/actions/runs/49100942835),
  nhánh `main`, commit `4c02f80` (sau khi merge [PR #5](https://github.com/letrungviet2005/toolshop-automation/pull/5)), ngày 13/12/2026, đã đọc từng HTML artifact:
  PROD mỗi trình duyệt (`report-chromium`, `report-firefox`, `report-webkit`) đạt **33 Passed**,
  BUGGY (`report-buggy`) đạt **13 Failed / 19 Passed / 1 Error**, có **14 trace và 12 screenshot**.
- **Mốc PR #4 trước tích hợp:** [CI 48807007186](https://github.com/letrungviet2005/toolshop-automation/actions/runs/48807007186),
  commit `525c083`, ngày 11/12/2026, PROD mỗi trình duyệt 33 Passed, BUGGY 13 Failed / 19 Passed / 1 Error, 14 trace và 12 screenshot. Cây mã commit merge `f1735cb` giống hệt `525c083`. Các lượt CI nêu trước đó được giữ làm bằng chứng lịch sử của từng mốc.

Bảng đối chiếu dưới đây giữ **5 nguyên nhân độc lập**, không cộng theo số case:

| Lỗi | Test PROD/BUGGY được đối chiếu | Bằng chứng |
| --- | --- | --- |
| BUG-001 | test_add_three_claw_hammers_updates_cart_badge | screenshots/BUG-001.png; trace node tương ứng trong report-buggy |
| BUG-002 | test_cart_line_price_equals_unit_price_times_quantity và hai Examples BDD | screenshots/BUG-002.png; 3 trace cùng nguyên nhân tiền dòng bằng 0 |
| BUG-004 | test_login_empty_form_shows_required_errors | screenshots/BUG-004.png; trace node tương ứng |
| BUG-005 | test_search_api_returns_only_matching_names[wrench] | Log AssertionError chứa bốn tên sản phẩm; trace API trong report-buggy |
| BUG-006 | test_header_displays_contact_and_search_labels | screenshots/BUG-006.png; trace node tương ứng |

Tất cả test trên pass ở PROD và fail ở BUGGY trong cùng lượt CI. BUG-003 và ứng viên slider
vẫn ngoài tổng; chưa xác minh thành viên khác đã tái hiện thủ công năm lỗi.

## Lượt xác minh mới ngày 15/12/2026 — bản 37 case

Các mục CI trước đó là lịch sử bản 33 case. Ở lần cập nhật này, slider đã được xác
minh lại và chuyển từ ứng viên thành BUG-008; không áp dụng ngược kết luận vào lịch sử.

- Môi trường Python 3.12.10, dependency đúng `requirements.txt`; Docker image tag 2.5.
- PROD: `pytest --browser chromium -n 2` kèm trace/screenshot/HTML: **37 passed**.
- PROD Firefox và WebKit trong một lệnh: **59 passed**; API dùng chung, 22 UI được
  nhân theo browser, hai BDD chạy trên browser đầu. Do cảnh báo multi-browser của plugin,
  đã chạy bổ sung `pytest -m 'smoke or bdd' --browser webkit`: **9 passed**.
- Sau khi neo regex URL, test footer được chạy lại trên ba browser: **3 passed**.
- BUGGY: cùng suite và assertion, chỉ đổi `ROUTE_PREFIX=/#` và Docker SPRINT;
  **14 failed, 22 passed, 1 error**. Có **14 trace và 12 screenshot** trong thư mục
  `test-results/buggy-20261215/`.
- Báo cáo gốc: `report-prod-chromium.html`, `report-prod-firefox-webkit.html`,
  `report-prod-smoke-bdd-webkit.html`, `report-prod-footer.html`,
  `report-buggy-20261215.html` và JUnit `test-results/buggy-20261215.xml`.
  Các file chạy cục bộ được ignore; chỉ đưa ảnh đã kiểm tra vào Git.
- Năm lỗi lịch sử tái hiện lại, thêm BUG-007 và BUG-008 thành **7 lỗi độc lập**.
  Hai BDD trùng BUG-002; các ca trong phần Không tính giữ nguyên phân loại.
- Lỗi 502 khi đổi Docker SPRINT là lỗi môi trường: nginx giữ IP upstream cũ.
  Đã sửa script khởi động và chạy lại thành công trước khi chạy suite BUGGY;
  không tính 502 là lỗi nghiệp vụ của Toolshop.

Các kết quả trên là chạy cục bộ của trợ lý. Chưa dùng chúng làm bằng chứng CI mới,
chưa xác nhận người khác đã tái hiện thủ công và chưa nhận thay điểm của giảng viên.

Sau khi sửa fixture của BUG-007 để chỉ đưa tên khóa vào traceback, test được chạy
lại riêng trên BUGGY và vẫn failed đúng trường password; không in giá trị tài khoản.
Chuyển Docker về PROD bằng script đã sửa rồi chạy toàn bộ API và ca Continue Shopping
độc lập: **14 passed**. Báo cáo bổ sung là `report-buggy-password-check.html` và
`report-prod-final-api-cart.html` (ignore khỏi Git).
