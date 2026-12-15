# Nghiệm thu nhóm và ôn vấn đáp

Phân công dưới đây là kế hoạch hoàn thiện đã thống nhất có ba thành viên. Nó không
thay thế bằng chứng người thực hiện trong Git. Mỗi người nhận phần, đọc mã, tự chạy
lệnh và sửa kết quả theo quan sát của mình trước khi commit bằng tài khoản của mình.

## letrungviet2005 — API, fixture và Page Object

- Giải thích `api` là `APIRequestContext`, scope session; `test_user` tạo tài khoản riêng.
- Kiểm tra đăng nhập trả token và đăng ký không trả trường password.
- Chạy `python -m pytest tests/api -v` và ghi số passed/failed thực tế vào PR.
- Giải thích vì sao fixture đăng nhập dùng `LoginPage`, còn assertion nằm ngoài `pages/`.

## meomeohuhu — UI, route và BDD

- Kiểm tra phân trang chờ phản hồi đúng trang và đối chiếu toàn bộ tên trong lưới.
- Chạy `python -m pytest tests/ui tests/bdd -v` trên PROD.
- Chạy riêng `python -m pytest tests/ui/test_cart_ui.py -k continue -v` để chứng minh độc lập.
- Giải thích ba tương tác slider, upload, tab mới và cách mock lỗi HTTP 500.
- Tự sửa vấn đề quan sát được; ghi lệnh và kết quả trong PR rồi commit phần đã kiểm tra.

## DinhDuong1610 — báo cáo lỗi, tài liệu và kiểm tra nghiệm thu

- Đọc `BUG_REPORT.md`; chọn một lỗi và tái hiện thủ công ở cả PROD và BUGGY.
- Ghi ngày, môi trường, thao tác, expected/actual và ảnh do mình ghi nhận.
- Kiểm tra các liên kết ảnh, CI và trace trong README; bổ sung bằng chứng còn thiếu.
- Hoàn thiện phần xác minh của báo cáo bằng quan sát của mình, commit thay đổi tài liệu
  có nội dung thực tế và mở PR để một thành viên khác review.

Ở lần kiểm tra GitHub ngày 15/12/2026, contributors mới có `letrungviet2005` và
`meomeohuhu`; review APPROVED của `DinhDuong1610` là minh chứng review, chưa thay cho
tiêu chí mỗi thành viên có commit. Chỉ đánh dấu mục này hoàn thành sau khi commit thật
của thành viên được merge và đối chiếu được với tài khoản GitHub.

## Quy trình review

1. Dùng nhánh riêng từ `main` hiện hành. Xem `git diff` trước khi commit.
2. Mỗi người dùng danh tính Git và quyền đăng nhập của chính mình, ghi công cụ AI đã dùng.
3. Mô tả thay đổi, lệnh/kết quả và CI run theo mẫu Pull Request của repo.
4. Thành viên khác kiểm tra diff, CI ba trình duyệt và review trước khi merge.
5. Không hạ branch protection hoặc làm giả commit/review để hoàn thành checklist.

## Câu hỏi vấn đáp gắn với mã của nhóm

1. **Vì sao dùng Page Object?** Locator và thao tác được gom theo trang; khi giao diện
   đổi, sửa một lớp. Test mô tả hành vi và giữ assertion để lỗi chỉ rõ kỳ vọng nghiệp vụ.
2. **`data-test` được cấu hình ở đâu?** Fixture autouse scope session trong `conftest.py`
   gọi `set_test_id_attribute("data-test")`; không phải tùy chọn `test_id` trong pytest.ini.
3. **Session và function khác nhau thế nào?** Session dùng lại API context/tài khoản
   trong mỗi worker; function tạo context hoặc giỏ mới để các test không phụ thuộc thứ tự.
4. **Tại sao không sleep?** Sleep chờ một thời gian tùy ý. `expect` chờ đúng trạng thái;
   `expect_response`/`expect_page` đăng ký trước thao tác để không lỡ phản hồi/sự kiện.
5. **Vì sao phải chờ badge trước mở giỏ?** Click thêm hàng và cập nhật giỏ bất đồng bộ.
   Badge đạt số lượng mong đợi mới cho biết có thể chuyển trang mà không gặp race.
6. **`storage_state` lưu gì?** Cookie và localStorage, không lưu sessionStorage.
   Vì vậy test khôi phục phiên có thể lỗi trên BUGGY do khác cách lưu token.
7. **API test kiểm gì ngoài status?** Cấu trúc/kiểu JSON, nội dung tìm kiếm, danh tính
   tài khoản qua token và dữ liệu giỏ sau POST rồi GET. HTTP 200 riêng lẻ chưa đủ.
8. **Mock có chứng minh server thật hoạt động không?** Không. Route test chứng minh UI
   phản ứng với phản hồi chủ động tạo, độc lập với kiểm thử API thật.
9. **Scenario Outline tạo mấy ca?** Mỗi dòng Examples tạo một ca độc lập. Hai ca BDD
   cùng hỏng do thành tiền bằng 0 chỉ chứng minh một lỗi tính tiền, không phải hai lỗi.
10. **Vì sao BUGGY đỏ mà CI vẫn thành công?** Job BUGGY có `continue-on-error: true`;
    các job PROD bắt buộc vẫn phải xanh. Phải đọc từng kết quả, không chỉ dấu tổng workflow.
11. **Vì sao `-n 2`, rerun 1 và `fail-fast: false`?** Giới hạn hai worker để không quá tải;
    PROD chỉ thử lại một lần khi mạng dao động; các trình duyệt còn lại vẫn hoàn thành
    để có bằng chứng đầy đủ. BUGGY không rerun để quan sát lỗi ổn định.
12. **Một test đỏ có được tính là bug không?** Chỉ sau khi đối chiếu PROD/BUGGY,
    expected/actual và bằng chứng; loại timeout, locator sai và khác dữ liệu/môi trường.

Mỗi người cần tự trình bày một lỗi và một quyết định thiết kế. Điểm vấn đáp do giảng
viên đánh giá trực tiếp; việc có tài liệu ôn không bảo đảm 2/2 điểm.
