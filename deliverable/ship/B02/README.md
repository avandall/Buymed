# Bài 2 — Phiên bản v1 (`solution_v1.py`)

## Cách chạy

Từ thư mục gốc repository:

```bash
# Đọc từ file JSON
python deliverable/ship/B02/solution_v1.py sample_v1.json

# Đọc từ stdin
python deliverable/ship/B02/solution_v1.py < sample_v1.json
```

## Chạy kiểm thử tự động

```bash
python deliverable/ship/B02/test_v1.py
```

## Kết quả chạy thực tế

### 1. Chạy với `sample_v1.json`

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

### 2. Kết quả `test_v1.py`

- `Ran 5 tests in 0.168s — OK`
