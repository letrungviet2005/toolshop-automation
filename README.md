# Toolshop Automation Testing — hoàn thiện theo hướng dẫn đồ án

[![CI main](https://github.com/letrungviet2005/toolshop-automation/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/letrungviet2005/toolshop-automation/actions/workflows/ci.yml)

Kiểm thử Toolshop bằng Python 3.12, pytest và Playwright: Page Object Model, API,
route/mock, data-driven, BDD, CI Chromium/Firefox/WebKit và hồi quy trên BUGGY.

**Bản đang hoàn thiện ngày 15/12/2026 có 37 case**: bổ sung phân trang, phản hồi API
500, đăng nhập trả token và kiểm tra đăng ký không lộ password; URL đích tab mới lấy
từ môi trường. Bản 37 case nằm trên nhánh `feature/rubric-completion-20261215`, chưa
được gán kết quả CI của bản 33 case trước đó.

Baseline trên `main` đã merge qua [PR #5](https://github.com/letrungviet2005/toolshop-automation/pull/5)
và [PR #6](https://github.com/letrungviet2005/toolshop-automation/pull/6).
[CI main mới nhất đã đối chiếu](https://github.com/letrungviet2005/toolshop-automation/actions/runs/49103008842)
ở `3735d5e` xanh ba job PROD; job BUGGY đỏ theo kỳ vọng. Bằng chứng lịch sử 33 case
và 5 lỗi độc lập được giữ ở các mục bên dưới.

- [Báo cáo 7 lỗi có chứng cứ](docs/BUG_REPORT.md) (5 lỗi lịch sử và 2 lỗi xác minh cục bộ ngày 15/12).
- [Hướng dẫn Sprint 3](https://github.com/jameboykks/toolshop-practice/blob/main/docs/sprint-3.md).
- [Hướng dẫn tổng hợp của lớp](https://github.com/jameboykks/toolshop-practice/blob/main/docs/do-an-tung-buoc.md).
Không có file đề v4 gốc trong repo; các mục 3.12–3.13, 4, 6 và 7 được đối chiếu qua hai hướng dẫn trên.

## Thành viên và minh chứng công việc

Repo Public (`letrungviet2005/toolshop-automation`). Quyền và review được kiểm tra ngày 13/12/2026:

| Thành viên | Quyền / minh chứng đã xác minh | Phần còn cần nhóm xác nhận |
| --- | --- | --- |
| `letrungviet2005` | Chủ repo, Admin; tác giả PR #1, #2, #3, #4, #5 | Phân chia người trực tiếp viết từng phần code và tái hiện lỗi thủ công |
| `DinhDuong1610` | Write; GitHub ghi nhận APPROVED trên `#1` (lần 1 ở `4c84d47` bị dismiss khi `#3` merge vào `sprint-1/smoke-tests`, sau đó APPROVED lại ở `e28ddf9`), `#2` (`be4c794`, trước merge), `#3` (`298e46a`, trước merge), `#4` (`c27c38b`) và `#5` (`f8f3682`, trước merge vào `main`) | Phần code phụ trách để vấn đáp và xác nhận tái hiện lỗi thủ công |
| `meomeohuhu` | Write; GitHub ghi nhận APPROVED trên `#2` (`be4c794`, sau merge) và `#4` (`525c083`, trước merge) | Phần code phụ trách để vấn đáp và xác nhận tái hiện lỗi thủ công |

Không còn lời mời Pending. Bảng ghi dữ liệu PR/review, không dùng tên tác giả PR để suy ra người viết từng dòng code.

Phân công hoàn thiện cho ba người: `letrungviet2005` phụ trách API/POM/fixture,
`meomeohuhu` phụ trách UI/BDD/route, `DinhDuong1610` phụ trách xác minh lỗi và tài liệu.
Đây là phần việc cần mỗi người tự kiểm tra và ghi nhận, chưa khẳng định cả ba đã có
commit. GitHub contributors ngày 15/12/2026 chỉ có `letrungviet2005` và `meomeohuhu`.
Xem [checklist từng người và câu hỏi vấn đáp](docs/NGHIEM_THU_NHOM.md).

## Cấu trúc và Page Object Model

```text
pages/                     Locator và thao tác của từng trang
  base_page.py             Điều hướng chung, ROUTE_PREFIX, menu và giỏ
  home_page.py             Tìm kiếm, lọc, slider, mở tab mới
  product_page.py          Chi tiết sản phẩm và thêm giỏ
  cart_page.py              Đọc giỏ, tiền dòng và tổng
  login_page.py            Form đăng nhập
  contact_page.py          Form liên hệ và upload
  account_page.py          Trang tài khoản
tests/ui/                  Smoke, catalog, giỏ, xác thực, route và tương tác
tests/api/                 9 hàm / 13 case API bằng APIRequestContext
tests/bdd/features/        cart.feature: 1 Outline, 2 dòng Examples
tests/bdd/test_cart.py     Given/When/Then gọi Page Object
data/search_keywords.json  Dữ liệu cho 4 case API tìm kiếm
toolshop/                  Docker Compose, nginx, script nạp seed và chờ dịch vụ
conftest.py                Cấu hình data-test, URL, tài khoản và storage_state
pytest.ini                 Marker, strict-markers và đường dẫn feature
.github/workflows/ci.yml    PROD ba trình duyệt và BUGGY Chromium
```

Locator/thao tác nằm trong Page Object; assertion nằm trong test/step, không có
`expect`/`assert` trong `pages/`, không dùng `sleep` hoặc `wait_for_timeout` trong test/Page Object.
Fixture có scope session và function; tài khoản/giỏ tạo riêng, storage_state trong thư mục tạm.

Ví dụ từ smoke test thật:

```python
product = HomePage(page).open().open_product("Claw Hammer")
expect(product.name).to_have_text("Claw Hammer")
product.add_to_cart(quantity=3)
expect(product.toast).to_contain_text("Product added to shopping cart")
expect(product.cart_quantity).to_have_text("3")
```

`open_product` trả `ProductPage`; phương thức trang thực hiện thao tác, test kiểm
đúng sản phẩm, thông báo nghiệp vụ và số lượng. Đăng nhập sai dùng email không tồn tại,
không dùng tài khoản dùng chung của lớp.

## Cài đặt và chạy

Yêu cầu Python 3.12, Git; Docker Desktop Linux containers nếu chạy Toolshop nội bộ.
Windows PowerShell, tại thư mục gốc repo:

```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
playwright install chromium
Copy-Item .env.example .env
```

Biến môi trường trong terminal ưu tiên hơn `.env`. Không commit `.env` hay dữ liệu đăng nhập.
Nếu đã có `.env` từ bản cũ, thêm `SOURCE_REPOSITORY_URL` theo `.env.example` để test
tab mới biết đích mong đợi. Chạy tại gốc repo bằng `.venv\Scripts\python.exe -m pytest`
để tránh dùng nhầm môi trường Python của các bài Lab khác.

macOS/Linux dùng cùng cấu hình:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
playwright install chromium firefox webkit
cp .env.example .env
python -m pytest -n 4
python -m pytest -m smoke
BASE_URL=https://with-bugs.practicesoftwaretesting.com API_URL=https://api-with-bugs.practicesoftwaretesting.com ROUTE_PREFIX=/# python -m pytest -n 2 --html=report-buggy.html --self-contained-html --tracing retain-on-failure --screenshot only-on-failure
```

### PROD công khai

```powershell
$env:BASE_URL='https://practicesoftwaretesting.com'
$env:API_URL='https://api.practicesoftwaretesting.com'
$env:ROUTE_PREFIX=''
pytest tests/bdd -v
pytest -m smoke
pytest -n 2
```

### Toolshop PROD cục bộ

Chạy `bash toolshop/start.sh` bằng Git Bash/Bash. Script dựng container, nạp lại seed,
chờ UI và API sẵn sàng; việc nạp seed đặt lại dữ liệu của các container kiểm thử.
Chỉ dùng bản Toolshop Docker này cho kiểm thử nội bộ.

```powershell
$env:BASE_URL='http://localhost:4200'
$env:API_URL='http://localhost:8091'
$env:ROUTE_PREFIX=''
pytest --collect-only -q
pytest tests/bdd -v
pytest -m smoke
pytest -n 2 --tracing retain-on-failure --screenshot only-on-failure --html=report.html --self-contained-html
```

### BUGGY

```powershell
$env:BASE_URL='https://with-bugs.practicesoftwaretesting.com'
$env:API_URL='https://api-with-bugs.practicesoftwaretesting.com'
$env:ROUTE_PREFIX='/#'
pytest -n 2 --tracing retain-on-failure --screenshot only-on-failure --html=report-buggy.html --self-contained-html
```

BUGGY cục bộ: trong Bash chạy `SPRINT=sprint5-with-bugs bash toolshop/start.sh`, rồi
đặt BASE_URL/API_URL localhost như trên và ROUTE_PREFIX `/#`. Giữ nguyên suite và assertion.
BUGGY có ca đỏ và lỗi setup; xem phân loại trong BUG_REPORT, không cộng mọi test đỏ thành lỗi nghiệp vụ.
Script khởi động làm mới nginx sau khi tạo lại API container để tránh giữ địa chỉ
FastCGI cũ khi đổi SPRINT (đã quan sát lỗi 502 rồi xác minh hết lỗi sau khi làm mới).

## Đối chiếu thang điểm của hướng dẫn

Đây là tự đánh giá theo `do-an-tung-buoc.md` người học cung cấp, không thay điểm chấm
của giảng viên. Điểm nhóm tối đa **8,0**, vấn đáp cá nhân tối đa **2,0**.

1. **Page Object (1,0):** bảy lớp trang, BasePage, locator trong POM, không assertion
   trong pages; fixture session cấu hình data-test.
2. **UI (1,5):** 19 case chức năng, đủ sáu nhóm, có slider/upload/tab mới.
3. **Data/fixture (0,5):** ba hàm parametrize, JSON, session/function, storage_state,
   marker smoke/regression/ui/api/bdd.
4. **API (1,0):** 13 case, APIRequestContext, GET/POST, 401/404/422, JSON và bearer token.
5. **Route (0,5):** chặn ảnh, mock danh sách rỗng và HTTP 500, có kiểm giao diện.
6. **BDD (0,5):** Scenario Outline với hai Examples và step gọi POM.
7. **Git/GitHub (0,5):** repo Public, 6 PR đã merge, main bảo vệ bằng một approval và
   ba status check; **chưa xác nhận đủ commit của ba người**. Contributors hiện mới có
   hai người; không tự nhận trọn điểm mục này.
8. **CI (1,0):** ba trigger, ba browser, fail-fast false, hai worker, một rerun PROD,
   HTML/trace/screenshot và artifact riêng; BUGGY không rerun.
9. **Regression BUGGY (1,5):** năm lỗi lịch sử và hai lỗi bổ sung có căn cứ, phân loại
   nguyên nhân độc lập, ảnh và đối chiếu lượt chạy cục bộ mới trong BUG_REPORT.

Trước đợt sửa, URL viết cứng trong test tab mới có nguy cơ **trừ 1,0 điểm**. Theo cách
chấm nghiêm và chưa tính mục Git/GitHub khi thiếu commit thành viên, baseline ước tính
**6,5/8,0**; nếu giảng viên cho một phần mục Git thì có thể cao hơn. Sau khi bỏ URL
và kiểm chứng bản hoàn thiện, mục tiêu kỹ thuật là **7,5/8,0**. Còn 0,5 điểm Git cần
đóng góp thật của thành viên và review/merge; 2,0 điểm vấn đáp phải bảo vệ trực tiếp.
Không suy ra 10/10 từ số test pass.

## Kiểm chứng cục bộ ngày 15/12/2026

- PROD Chromium: **37 passed**.
- PROD Firefox/WebKit: **59 passed** trong một lệnh; API chạy một lần, UI nhân hai,
  BDD chạy ở browser đầu. Bổ sung smoke và BDD riêng trên WebKit: **9 passed**.
- Sau khi sửa neo regex đích tab mới: test footer trên ba browser **3 passed**.
- Sau khi giới hạn fixture kiểm trường đăng ký chỉ trả tên khóa: toàn bộ API và test
  Continue Shopping độc lập trên Chromium **14 passed**.
- BUGGY giữ suite/assertion: **14 failed, 22 passed, 1 error**; phân loại **7 lỗi độc lập**.
- Kiểm tra URL trong mã, sleep, locator trong tests, assertion trong pages, docstring
  ba ý, liên kết ảnh/tài liệu và `git diff --check`: đạt.

Báo cáo HTML nằm ở `report-prod-*.html` và `report-buggy-20261215.html` trên máy chạy,
được ignore khỏi Git. Đây là kết quả cục bộ, không thay thế CI của PR mới.

## BDD và phạm vi bộ kiểm thử

[cart.feature](tests/bdd/features/cart.feature) mô tả luồng tìm sản phẩm → mở chi tiết →
thêm số lượng → mở giỏ → kiểm sản phẩm, số lượng, tiền dòng và tổng.
`pytest.ini` đặt `bdd_features_base_dir = tests/bdd/features`.

| keyword | product | quantity |
| --- | --- | --- |
| pliers | Combination Pliers | 1 |
| hammer | Claw Hammer | 3 |

Mỗi dòng Examples tạo một case pytest. Step trong `tests/bdd/test_cart.py` dùng
HomePage, ProductPage, CartPage; so số tiền bằng `pytest.approx`.

Tổng 37 case: **13 API + 3 route + 2 BDD + 19 UI chức năng**. Marker smoke chọn
**7 case** (sáu nhóm UI: tìm kiếm, bộ lọc, chi tiết, giỏ hàng, xác thực, liên hệ; và
API `/status`). Có test upload, slider và tab mới.
Hai hàm API parametrize tạo 4 case từ JSON và 2 case 4xx; UI sort tạo 2 chiều giá.
Các file API/UI ngoài smoke và các kịch bản BDD có marker `regression`.

## Bảng test case

| ID | Nhóm / Chức năng | Mô tả & Node ID | Các bước | Dữ liệu | Kết quả mong đợi |
| --- | --- | --- | --- | --- | --- |
| TC-01 | API / Health | `tests/api/test_products_api.py::test_status_returns_toolshop` | Gọi GET /status; đọc JSON | — | HTTP 200, `app_name == "Toolshop"` |
| TC-02 | API / Sản phẩm | `tests/api/test_products_api.py::test_products_first_page_has_pagination_and_product_shape` | Gọi GET /products?page=1; kiểm khóa và từng item | `page=1` | Đủ khóa phân trang, `id`/`name`/`price > 0` hợp lệ |
| TC-03 | API / Tìm kiếm | `tests/api/test_products_api.py::test_search_api_returns_only_matching_names` (4 case) | Đọc từng keyword JSON; gọi search; kiểm từng tên | [data/search_keywords.json](data/search_keywords.json) | Danh sách không rỗng, mọi tên chứa từ khóa |
| TC-04 | API / Lỗi 4xx | `tests/api/test_products_api.py::test_protected_or_missing_resource_returns_4xx` (2 case) | Gọi từng path không có Authorization; kiểm status | `/users/me`, `/products/does-not-exist` | Trả về `401` và `404` |
| TC-05 | API / Đăng ký | `tests/api/test_users_api.py::test_register_empty_body_returns_422_with_field_errors` | POST đăng ký với payload rỗng; đọc lỗi | `{}` | HTTP 422, có lỗi `email` và `password` |
| TC-06 | API / Hồ sơ có token | `tests/api/test_users_api.py::test_users_me_with_token_returns_own_profile` | Tạo user/token bằng fixture; GET /users/me | `auth_headers`, `test_user` | HTTP 200, `email` khớp `test_user` |
| TC-07 | API / Giỏ hàng | `tests/api/test_carts_api.py::test_cart_add_product_quantity_two_is_stored` | Tạo giỏ; thêm sản phẩm số lượng 2; GET giỏ | `new_cart`, `quantity=2` | `GET /carts/{id}` có 1 mục, `quantity == 2` |
| TC-08 | Route / Chặn ảnh | `tests/ui/test_network.py::test_home_without_images_still_lists_products` | Đăng ký route.abort ảnh; mở trang chủ | `route.abort()` ảnh | Danh sách sản phẩm vẫn hiển thị, có URL ảnh bị chặn |
| TC-09 | Route / Lưới rỗng | `tests/ui/test_network.py::test_home_with_empty_product_list_shows_no_results` | Mock JSON danh sách rỗng; mở trang chủ | `EMPTY_PAGE` | Hiện `"There are no products found."`, 0 thẻ |
| TC-10 | UI / Tìm kiếm | `tests/ui/test_smoke.py::test_search_pliers_shows_only_matching_products` | Mở trang chủ; tìm pliers; đọc tên kết quả | `pliers` | Mọi sản phẩm trả về chứa `pliers` |
| TC-11 | UI / Tìm không thấy | `tests/ui/test_catalog.py::test_search_unknown_keyword_shows_no_results_message` | Tìm zzz-no-such-tool; kiểm trạng thái rỗng | `zzz-no-such-tool` | Hiện `"There are no products found."`, 0 thẻ |
| TC-12 | UI / Sắp xếp giá | `tests/ui/test_catalog.py::test_sort_by_price_orders_products` (2 case) | Chọn từng chiều sort; đọc dãy giá | `price,asc`, `price,desc` | Danh sách giá đúng thứ tự tăng/giảm |
| TC-13 | UI / Bộ lọc | `tests/ui/test_catalog.py::test_filter_category_hammer_shows_matching_products` | Chọn danh mục Hammer; đọc tên sản phẩm | Danh mục `Hammer` | Mọi sản phẩm hiển thị chứa `hammer` |
| TC-14 | UI / Chi tiết | `tests/ui/test_smoke.py::test_add_three_claw_hammers_updates_cart_badge` | Mở Claw Hammer; nhập 3; thêm giỏ | `Claw Hammer`, SL `3` | Toast thành công, badge giỏ hàng bằng `3` |
| TC-15 | UI / Chi tiết | `tests/ui/test_catalog.py::test_product_detail_displays_matching_name_and_price` | Đọc tên/giá ở catalog; mở chi tiết; đối chiếu | Sản phẩm đầu trang | Tên và đơn giá chi tiết khớp trang chủ |
| TC-16 | UI / Nhãn header | `tests/ui/test_catalog.py::test_header_displays_contact_and_search_labels` | Mở trang chủ; đọc nhãn Contact và Search | — | Menu ghi `Contact`, nút tìm ghi `Search` |
| TC-17 | UI / Giỏ hàng | `tests/ui/test_cart_ui.py::test_cart_line_price_equals_unit_price_times_quantity` | Thêm Combination Pliers số lượng 2; mở giỏ; tính tiền | `Combination Pliers`, SL `2` | Thành tiền dòng = `unit_price * 2`, tổng khớp |
| TC-18 | UI / Giỏ hàng | `tests/ui/test_cart_ui.py::test_cart_continue_shopping_returns_to_home` | Thêm Hammer; đợi giỏ có hàng; bấm Continue Shopping | `Hammer` | Bấm `Continue Shopping` về lại lưới trang chủ |
| TC-19 | UI / Xác thực | `tests/ui/test_smoke.py::test_login_nonexistent_email_shows_error` | Điền email không tồn tại và mật khẩu thử nghiệm; Login | Email không tồn tại | Hiện `"Invalid email or password"`, giữ URL `/auth/login` |
| TC-20 | UI / Xác thực | `tests/ui/test_account_contact.py::test_login_empty_form_shows_required_errors` | Mở Login; gửi form trống | Form trống | Hiện `"Email is required"` và `"Password is required"` |
| TC-21 | UI / Liên hệ | `tests/ui/test_smoke.py::test_empty_contact_form_shows_required_errors` | Mở Contact; gửi form trống | Form trống | Hiện `"Subject is required"` và `"Message is required"` |
| TC-22 | UI / Tài khoản | `tests/ui/test_account_contact.py::test_logged_in_account_page_shows_user_menu` | Tái sử dụng storage_state; mở Account | `logged_in_page` | Mở `/account`, tiêu đề `"My account"`, menu có `"QA Bot"` |
| TC-23 | UI / Liên hệ (AI) | `tests/ui/test_contact_ai.py::test_contact_without_subject_shows_error` | Điền các trường khác hợp lệ; bỏ subject; gửi | Bỏ trống `subject` | Hiện `"Subject is required"` |
| TC-24 | UI / Đính kèm tệp | `tests/ui/test_contact_ai.py::test_contact_non_empty_attachment_shows_error` | Tạo tệp không rỗng; điền form; attach; gửi | `tmp_path/note.txt` (không rỗng) | Hiện `"File should be empty."` |
| TC-25 | UI / Thanh trượt | `tests/ui/test_interactions.py::test_price_slider_max_20_shows_only_products_up_to_20` | Mở catalog; PageDown bốn lần trên thanh trượt; chờ phản hồi | Max 100 → 20 | Max 20, danh sách khớp phản hồi, mọi giá <= 20 |
| TC-26 | UI / Tab mới | `tests/ui/test_interactions.py::test_footer_github_link_opens_in_new_tab` | Bắt page mới; bấm link GitHub footer; kiểm hai tab | Link repo Toolshop | Tab mới đúng repo, tab gốc giữ catalog |
| TC-27 | BDD / Mua hàng | `tests/bdd/test_cart.py` (2 Examples) | Tìm → mở sản phẩm → thêm số lượng → mở giỏ → đối chiếu | pliers / Combination Pliers / 1; hammer / Claw Hammer / 3 | Đúng sản phẩm, số lượng, tiền dòng và tổng |
| TC-28 | UI / Phân trang | `tests/ui/test_catalog.py::test_catalogue_next_page_shows_other_products` | Đọc trang đầu; bấm Next; đợi phản hồi và đối chiếu lưới | Dữ liệu catalog thật | Danh sách khớp phản hồi trang sau và khác trang đầu |
| TC-29 | Route / Lỗi server | `tests/ui/test_network.py::test_home_when_product_api_fails_page_stays_usable` | Mock danh sách trả 500; mở trang và nhập tìm kiếm | HTTP 500 | Route thực sự chạy, lưới rỗng và ô tìm vẫn sửa được |
| TC-30 | API / Đăng nhập | `tests/api/test_users_api.py::test_login_with_own_account_returns_bearer_token` | Đăng nhập tài khoản riêng; kiểm hợp đồng JSON | `test_user` | HTTP 200, token_type bearer và access_token không rỗng |
| TC-31 | API / Dữ liệu nhạy cảm | `tests/api/test_users_api.py::test_register_response_does_not_expose_password` | Đối chiếu JSON đăng ký do fixture nhận được | Tài khoản riêng mới | Không trả trường password; assertion chỉ ghi tên khóa, không in mật khẩu |

## CI, artifact và bảo vệ main

Workflow có ba trigger: push `main`, `pull_request`, `workflow_dispatch`. PROD chạy toàn bộ
suite trên Chromium, Firefox, WebKit, `fail-fast: false`, `-n 2 --reruns 1`.
Mỗi job dựng Toolshop Docker riêng, nạp seed/chờ sẵn sàng; dùng BASE_URL localhost:4200 và API_URL localhost:8091.

- `report-chromium`, `report-firefox`, `report-webkit`: HTML tự chứa `report.html` và `test-results/` khi có lỗi.
- `report-buggy`: `report-buggy.html`, trace và screenshot của suite BUGGY; job có `continue-on-error: true`, SPRINT `sprint5-with-bugs`, ROUTE_PREFIX `/#`, không rerun.
- Upload dùng `if: always()`, mỗi artifact giữ 7 ngày. Test pass không giữ trace khi dùng retain-on-failure.
- Tải tại Actions → lượt chạy → Artifacts, giải nén ngoài repo, mở HTML. Mở trace bằng `playwright show-trace <duong-dan>/trace.zip`.

`main` yêu cầu PR, một approval và ba check `test (chromium)`, `test (firefox)`,
`test (webkit)`; áp dụng cả admin, dismiss stale reviews. BUGGY không phải check bắt buộc.
Giới hạn hai worker để tránh quá tải và dùng một rerun để chẩn đoán dao động PROD; không dùng rerun che lỗi BUGGY.

### Bằng chứng đã xác minh

- **Trên `main` (hiện hành):** [CI main 49100942835](https://github.com/letrungviet2005/toolshop-automation/actions/runs/49100942835),
  commit `4c02f80`, ngày 13/12/2026: 3 job PROD (`test (chromium)`, `test (firefox)`, `test (webkit)`) đều xanh với **33 Passed** trong từng báo cáo HTML;
  `report-buggy` ghi nhận **13 Failed, 19 Passed, 1 Error**, có **14 trace, 12 screenshot**.
- **Mốc lịch sử PR #4:** [CI 48807007186](https://github.com/letrungviet2005/toolshop-automation/actions/runs/48807007186),
  commit `525c083`, ngày 11/12/2026: HTML từng trình duyệt có **33 Passed**;
  BUGGY **13 Failed, 19 Passed, 1 Error**, có **14 trace, 12 screenshot**.

Tổng lỗi có đủ cơ sở là **5**: BUG-001, BUG-002, BUG-004, BUG-005, BUG-006.
Hai BDD case đỏ trùng BUG-002. BUG-003 và slider chưa cộng vào tổng; các ca setup,
khác dữ liệu/môi trường được phân loại riêng trong [BUG_REPORT](docs/BUG_REPORT.md).
Tái hiện thủ công bởi thành viên khác còn cần nhóm xác nhận.

### Ảnh minh chứng

![CI ba trình duyệt xanh trên nhánh main](docs/images/ci-main-green.png)

Ảnh chụp trực tiếp lượt chạy trên `main` ([CI 49100942835](https://github.com/letrungviet2005/toolshop-automation/actions/runs/49100942835), commit `4c02f80`), hiển thị nhánh `main` và cả 3 job `test (chromium)`, `test (firefox)`, `test (webkit)` xanh (job `regression on BUGGY` đỏ theo kỳ vọng với `continue-on-error: true`).

![Trace Viewer của kịch bản Claw Hammer số lượng 3](docs/images/trace-viewer.png)

Trace từ lượt BDD cục bộ bật `--tracing on`, đã pass, hiển thị đơn giá 11.48,
số lượng 3 và tổng 34.44. Đây là trace minh họa cục bộ, không gán là trace lỗi CI.
Trace lỗi thật để chẩn đoán nằm trong artifact report-buggy.

## Sử dụng AI

Lịch sử giữ [bản nháp 0e8c3ea](https://github.com/letrungviet2005/toolshop-automation/commit/0e8c3ea)
và [bản sửa 1f597ad](https://github.com/letrungviet2005/toolshop-automation/commit/1f597ad).
Commit không ghi tên sản phẩm/công cụ cụ thể; bảng mô tả phần code có thể đối chiếu trong Git.

| Test | AI viết gì | Sai hoặc thiếu ở đâu | Sửa gì | Commit |
| --- | --- | --- | --- | --- |
| `test_contact_without_subject_shows_error` | Bản nháp Contact dùng page.goto và locator trực tiếp, chỉ kiểm subject-error hiển thị | Không qua ROUTE_PREFIX/POM; chỉ kiểm hiện diện; thiếu docstring ba ý | Dùng ContactPage.open/submit và thuộc tính trang, kiểm nội dung Subject is required, thêm docstring | 0e8c3ea → 1f597ad |
| `test_contact_non_empty_attachment_shows_error` | Không có trong bản nháp | Chưa kiểm quy tắc tệp rỗng của Toolshop | Bản sửa tạo tệp tmp_path có nội dung, gọi ContactPage.attach, kiểm File should be empty. | 1f597ad |

### Bổ sung ngày 15/12/2026 — công cụ OpenAI Codex

Commit `e0b2ec5` giữ nguyên bản **AI draft** của đợt hoàn thiện. AI thêm bốn test
TC-28–TC-31, sửa fixture đăng nhập qua POM, loại URL khỏi test, bổ sung marker,
siết assertion và mẫu PR. Sau khi đọc lại, bổ sung neo đầu regex URL, smoke cho nhóm
giỏ hàng và tài liệu nghiệm thu. Test rò rỉ trường đăng ký được sửa để nhận danh sách
tên khóa từ fixture, tránh đưa giá trị tài khoản vào phần introspection của lỗi.
Script khởi động được sửa sau khi quan sát lỗi nginx giữ IP cũ. Xem commit kế tiếp
trên nhánh hoàn thiện để đối chiếu.

Chạy nhiều `--browser` trong một lệnh phát cảnh báo ở BDD do fixture được tạo động;
đã chạy bổ sung BDD trên WebKit riêng. CI dùng mỗi trình duyệt một job nên tránh vấn
đề này. Kết quả chạy và các giới hạn được ghi riêng, không suy diễn đã có CI mới.

AI hỗ trợ soạn phân công và tài liệu ôn; mỗi người cần tự xác nhận phần mình. Các
commit do trợ lý tạo dùng danh tính Git đã cấu hình của `letrungviet2005`, không gán
cho hai thành viên khác.

## PR nghiệm thu và trạng thái trên main

| Buổi | PR | Trạng thái được kiểm tra ngày 13/12/2026 | Actions |
| --- | --- | --- | --- |
| 1 | [#1](https://github.com/letrungviet2005/toolshop-automation/pull/1) | Đã đóng/merged vào `main` (`13/12/2026`) khi `#5` gộp `e28ddf9`; review cũ của `DinhDuong1610` ở `4c84d47` bị dismiss khi `#3` merge vào `sprint-1/smoke-tests`, sau đó `DinhDuong1610` Approved lại ở commit cuối `e28ddf9` | [30 pass/browser](https://github.com/letrungviet2005/toolshop-automation/actions/runs/48810303104) |
| 2 | [#3](https://github.com/letrungviet2005/toolshop-automation/pull/3) | Đã merge vào `sprint-1/smoke-tests` (`e28ddf9`); `DinhDuong1610` Approved ở `298e46a` trước merge | [30 pass/browser](https://github.com/letrungviet2005/toolshop-automation/actions/runs/48807007687) |
| 3 | [#2](https://github.com/letrungviet2005/toolshop-automation/pull/2) | Đã merge vào `sprint-2/api-route-data` (`8746bd1`); `DinhDuong1610` Approved ở `be4c794` trước merge (`meomeohuhu` Approved sau merge) | [30 pass/browser](https://github.com/letrungviet2005/toolshop-automation/actions/runs/48801926527) |
| 4 | [#4](https://github.com/letrungviet2005/toolshop-automation/pull/4) | Đã merge vào `sprint-2/bdd-ci` (`f1735cb`); `DinhDuong1610` Approved ở `c27c38b`, `meomeohuhu` Approved ở commit cuối `525c083` trước merge | [33 pass/browser + BUGGY](https://github.com/letrungviet2005/toolshop-automation/actions/runs/48807007186) |
| FINAL | [#5](https://github.com/letrungviet2005/toolshop-automation/pull/5) | Đã merge từ `final/submission` (`f8f3682`) vào `main` (`4c02f80`, `13/12/2026`); `DinhDuong1610` Approved ở commit cuối `f8f3682` trước merge | PR: [48819567971](https://github.com/letrungviet2005/toolshop-automation/actions/runs/48819567971) / `main`: [49100942835](https://github.com/letrungviet2005/toolshop-automation/actions/runs/49100942835) |

Repo thực hành cá nhân tách riêng tại [toolshop-practice](https://github.com/letrungviet2005/toolshop-practice).
Mốc 13/23/6 của bài cá nhân không dùng làm số test của đồ án nhóm.
