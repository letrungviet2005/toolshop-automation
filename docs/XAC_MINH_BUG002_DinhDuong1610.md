# Xác minh BUG-002 — Thành tiền dòng trong giỏ hàng sai trên BUGGY

- **Người xác minh:** DinhDuong1610
- **Ngày xác minh:** 2026-12-16 (khoảng 00:38–00:40, UTC+7)
- **Lỗi được xác minh:** BUG-002 trong [BUG_REPORT.md](BUG_REPORT.md)
- **Test:** `tests/ui/test_cart_ui.py::test_cart_line_price_equals_unit_price_times_quantity`
- **Mã nguồn:** nhánh `docs/dinhduong-verify-bug002`, tạo từ `origin/main` tại commit `3735d5e`. Không sửa test hay assertion.

## Môi trường

| Mục | PROD | BUGGY |
| --- | --- | --- |
| `BASE_URL` | `https://practicesoftwaretesting.com` | `https://with-bugs.practicesoftwaretesting.com` |
| `API_URL` | `https://api.practicesoftwaretesting.com` | `https://api-with-bugs.practicesoftwaretesting.com` |
| `ROUTE_PREFIX` | (rỗng) | `/#` |

- Windows 11 Pro, PowerShell 5.1.
- Python **3.11.0** (máy không có 3.12 như ghi trong `requirements.txt`), các gói đúng phiên bản trong `requirements.txt` (pytest 9.2.0, playwright 1.64.1, pytest-playwright 0.10.0).
- Trình duyệt: Chromium headless do Playwright cài.

## Các bước

1. Tạo venv và cài phụ thuộc:
   ```powershell
   py -3.11 -m venv .venv
   .venv\Scripts\python -m pip install -r requirements.txt
   .venv\Scripts\python -m playwright install chromium
   ```
2. Chạy trên PROD:
   ```powershell
   $env:BASE_URL='https://practicesoftwaretesting.com'
   $env:API_URL='https://api.practicesoftwaretesting.com'
   $env:ROUTE_PREFIX=''
   .venv\Scripts\python -m pytest tests/ui/test_cart_ui.py::test_cart_line_price_equals_unit_price_times_quantity --browser chromium --screenshot on --output test-results/prod
   ```
3. Chạy trên BUGGY:
   ```powershell
   $env:BASE_URL='https://with-bugs.practicesoftwaretesting.com'
   $env:API_URL='https://api-with-bugs.practicesoftwaretesting.com'
   $env:ROUTE_PREFIX='/#'
   .venv\Scripts\python -m pytest tests/ui/test_cart_ui.py::test_cart_line_price_equals_unit_price_times_quantity --browser chromium --screenshot on --output test-results/buggy
   ```

Test tự động thực hiện: mở trang chủ → mở **Combination Pliers** → đọc đơn giá → thêm vào giỏ với số lượng `2` → vào giỏ hàng → so thành tiền dòng với `đơn giá × 2`, rồi so tổng giỏ với tổng các dòng.

## Dữ liệu thực tế

| | PROD | BUGGY |
| --- | --- | --- |
| Sản phẩm | Combination Pliers | Combination Pliers |
| Đơn giá (cột Price) | `$14.15` | `$14.15` |
| Số lượng | `2` | `2` |
| Thành tiền dòng (cột Total) | `$28.30` | `$00.00` |
| Tổng giỏ hàng | `$28.30` | `$28.30` |

## Kết quả mong đợi

Thành tiền dòng = `$14.15 × 2 = $28.30`; tổng giỏ hàng bằng tổng các dòng (`$28.30`).

## Kết quả quan sát

- **PROD:** `1 passed`. Cột Total của dòng hiển thị `$28.30`, tổng giỏ `$28.30`.
  ![BUG-002 trên PROD — thành tiền dòng $28.30](screenshots/BUG-002_PROD_DinhDuong1610.png)
- **BUGGY:** `1 failed` tại `tests\ui\test_cart_ui.py:20`:
  ```
  assert cart.line_totals() == [pytest.approx(unit_price * 2)]
  E       assert [0.0] == [28.3 ± 2.8e-05]
  ```
  Cột Total của dòng hiển thị `$00.00`, trong khi tổng giỏ vẫn là `$28.30`.
  ![BUG-002 trên BUGGY — thành tiền dòng $00.00](screenshots/BUG-002_BUGGY_DinhDuong1610.png)

Ghi chú thêm khi quan sát ảnh BUGGY (không phải phạm vi BUG-002):
- Giá trị hiển thị là `$00.00` (hai số 0 trước dấu chấm), BUG_REPORT ghi `$0.00`; giá trị đọc ra vẫn là `0.0` nên kết luận không đổi.
- Tổng giỏ `$28.30` đúng theo đơn giá × số lượng nhưng không bằng tổng các dòng (`$00.00`). Assertion thứ hai của test (dòng 21) không được chạy vì test đã dừng ở dòng 20.
- Toast góc phải hiện `Oeps, something went wrong.` — đây là BUG-001, đã có báo cáo riêng.

## Trở ngại gặp phải

Lần chạy BUGGY đầu tiên dùng Git Bash (`ROUTE_PREFIX=/# ...`) bị `TimeoutError` khi chờ API danh sách sản phẩm và trang trắng. Nguyên nhân: Git Bash (MSYS) tự đổi giá trị `/#` thành đường dẫn Windows, nên URL mở sai. Không phải lỗi của ứng dụng. Chạy lại bằng PowerShell như README thì test chạy đến assertion bình thường. Nếu dùng Git Bash, cần đặt `MSYS_NO_PATHCONV=1`.

## Kết luận

BUG-002 **tái hiện được** trên BUGGY: thành tiền dòng hiển thị `$00.00` thay vì `$28.30` (`$14.15 × 2`). Trên PROD cùng test **xanh** với `$28.30`. Kết quả khớp với BUG_REPORT (PROD `PASSED`, BUGGY `FAILED` với `assert [0.0] == [28.3 ± 2.8e-05]`).

## Phân công kiểm tra

**AI (Claude Code) hỗ trợ:**
- Clone repo, tạo nhánh, dựng venv và cài phụ thuộc.
- Đọc BUG_REPORT và test, chạy test trên PROD và BUGGY bằng lệnh ở trên, chụp ảnh qua `--screenshot on`.
- Tìm nguyên nhân lần chạy BUGGY đầu bị timeout (Git Bash đổi `ROUTE_PREFIX`).
- Soạn tài liệu này từ output test và ảnh chụp.

**DinhDuong1610 trực tiếp kiểm tra:**
- Tự chạy lại test trong PowerShell trên máy mình (2026-12-16) bằng đúng lệnh ở bước 2 và 3, không sửa test:
  - PROD: `1 passed in 6.28s`.
  - BUGGY: `1 failed in 3.97s` tại `tests\ui\test_cart_ui.py:20`, `assert [0.0] == [28.3 ± 2.8e-05]` (trang cuối: `https://with-bugs.practicesoftwaretesting.com/#/checkout`).
- Đối chiếu output tự chạy với kết quả AI ghi ở trên: khớp.
- Đọc lại và duyệt nội dung tài liệu này trước khi commit.
