# Bài 3 — Phiên bản v2 (`solution_v2.py`)

## Phần đã thay đổi so với v1

1. **Bổ sung và kiểm tra trường `eligible`:**
   - `eligible` là trường bắt buộc ở đầu vào, phải là số nguyên (`int`, không nhận `bool`, `float`, `str`, `null`) nằm trong đoạn `[0, subtotal]`.
   - Nếu thiếu hoặc sai ràng buộc, trả về `{"id": ..., "error": "INVALID_INPUT"}`.
2. **Tách cơ sở tính ưu đãi (`eligible`) khỏi cơ sở tính giao hàng & tổng đơn (`subtotal`):**
   - **Giảm tự động:** kiểm tra điều kiện `eligible > 440,000` và tính `10%` trên `eligible` (làm tròn xuống, tối đa `75,000 VND`).
   - **Voucher:** kiểm tra `voucher == true` và `eligible >= 680,000`, áp dụng trần tổng hợp `17%` trên `eligible` (làm tròn xuống), cắt phần voucher nếu vượt trần.
   - **Miễn phí giao hàng & Tổng thanh toán:** giữ nguyên dựa trên `subtotal` đầy đủ (`subtotal >= 960,000` thì `shipping = 0`; `total = subtotal - automatic_discount - voucher_discount + shipping`).
3. **Tương thích ngược với v1:**
   - Khi `eligible == subtotal`, toàn bộ kết quả đầu ra của `v2` trùng khớp 100% với `v1` (đã kiểm chứng bằng test đối chiếu `test_backward_compatibility_when_eligible_equals_subtotal`).

## Cách chạy

Từ thư mục gốc repository:

```bash
# Đọc từ file JSON
python deliverable/ship/B03/solution_v2.py sample_v2.json

# Đọc từ stdin
python deliverable/ship/B03/solution_v2.py < sample_v2.json
```

## Chạy kiểm thử tự động

```bash
python deliverable/ship/B03/test_v2.py
```

## Kết quả chạy thực tế

### 1. Chạy với `sample_v2.json`

```json
[
  {
    "id": "S1",
    "automatic_discount": 0,
    "voucher_discount": 0,
    "shipping": 30000,
    "total": 30000
  },
  {
    "id": "S2",
    "automatic_discount": 0,
    "voucher_discount": 0,
    "shipping": 30000,
    "total": 30000
  },
  {
    "id": "S3",
    "automatic_discount": 0,
    "voucher_discount": 0,
    "shipping": 30000,
    "total": 30001
  }
]
```

### 2. Kết quả `test_v2.py`

- `Ran 4 tests in 0.168s — OK` (bao gồm kiểm tra `sample_v2.json` qua file & `stdin`, `eligible < subtotal`, dữ liệu `eligible` không hợp lệ, và đối chiếu tương thích ngược với `solution_v1.py` khi `eligible == subtotal`).
