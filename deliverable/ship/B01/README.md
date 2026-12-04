# Bài 1 — Kiểm tra và sửa báo cáo doanh thu (`orders.csv` & `report.txt`)

## 1. Kết quả sau khi làm sạch

Chạy script xử lý tại `deliverable/scripts/process_orders.py`:

```bash
python deliverable/scripts/process_orders.py
```

- **Tổng số dòng dữ liệu gốc (`orders.csv`):** 50 dòng (dòng 2–51, header ở dòng 1).
- **Số đơn hợp lệ (`clean.csv`):** **20** đơn (giữ nguyên đơn `O030` có giá trị `0 VND`; quy đổi `O006` từ `22 USD` sang `532,400 VND` theo tỷ giá `1 USD = 24,200 VND`).
- **Số dòng bị loại (`excluded.csv`):** **30** dòng, phân theo lý do (theo thứ tự ưu tiên `DUPLICATE -> STATUS -> MISSING_AMOUNT -> NEGATIVE_AMOUNT -> CURRENCY`):
  - `STATUS`: **22** dòng (`PENDING`, `CANCELLED`, `REFUNDED`).
  - `DUPLICATE`: **5** dòng (dòng 12 — `O006`, dòng 23 — `O012`, dòng 41 — `O001`, dòng 42 — `O030`, dòng 48 — `O002`).
  - `MISSING_AMOUNT`: **1** dòng (dòng 3 — `O012`).
  - `NEGATIVE_AMOUNT`: **1** dòng (dòng 9 — `O018`, `amount = -100`).
  - `CURRENCY`: **1** dòng (dòng 44 — `O024`, `200 EUR`).
- **Tổng doanh thu hợp lệ (`summary.json`):** **`10,542,400 VND`**.

### Doanh thu theo khách hàng hợp lệ

| Mã khách hàng | Doanh thu (VND) |
| --- | ---: |
| `C01` | 1,900,000 |
| `C02` | 2,340,000 |
| `C03` | 690,000 |
| `C04` | 1,960,000 |
| `C05` | 1,090,000 |
| `C06` | 720,000 |
| `C07` | 1,842,400 |
| **Tổng cộng** | **10,542,400** |

---

## 2. Giải thích sai sót trong báo cáo nháp (`report.txt`)

Báo cáo nháp ghi: *"số dòng = 50; doanh thu = 22,880,144 VND (cộng trực tiếp cột amount)"*. Con số này sai vì phép cộng thô toàn bộ cột `amount` trên cả 50 dòng mắc 5 lỗi sau:

1. **Không loại bỏ đơn trùng lặp (`DUPLICATE`):** Cộng lặp 5 bản ghi trùng `order_id`, làm đội doanh thu ảo.
2. **Tính cả đơn chưa hoàn tất hoặc đã hủy/hoàn tiền (`STATUS`):** 22 đơn ở trạng thái `PENDING`, `CANCELLED`, `REFUNDED` không phải doanh thu thực tế nhưng vẫn bị cộng vào tổng.
3. **Không xử lý dữ liệu thiếu và số âm (`MISSING_AMOUNT`, `NEGATIVE_AMOUNT`):** Dòng 3 (`O012`) bị trống `amount`, còn dòng 9 (`O018`) có `amount = -100` làm sai lệch tổng cộng.
4. **Cộng lẫn nhiều loại tiền tệ mà không quy đổi / không lọc (`CURRENCY`):**
   - Đơn `O006` (`22 USD`) bị cộng thẳng số `22` thay vì quy đổi sang `532,400 VND`.
   - Đơn `O024` (`200 EUR`) thuộc loại tiền tệ không được hỗ trợ nhưng vẫn bị cộng `+200` vào tổng.
5. **Nhầm lẫn giữa số dòng và số đơn hợp lệ:** 50 là tổng số dòng dữ liệu thô, không phải số đơn hàng hợp lệ (chỉ có 20 đơn).

---

## 3. Khách hàng có doanh thu cao nhất

- **`C02`** là khách hàng có doanh thu cao nhất với **`2,340,000 VND`** (chiếm ~22.20% tổng doanh thu hợp lệ, gồm 4 đơn: `O043`, `O008`, `O001`, `O036`).

---

## 4. Khả năng xác định lợi nhuận, phân bổ ngân sách ưu đãi và dữ liệu cần thêm

### Có thể xác định lợi nhuận từ dữ liệu hiện tại không?
- **Không.** Bảng `orders.csv` chỉ chứa giá trị đơn hàng (`amount`), hoàn toàn không có thông tin chi phí. **Doanh thu cao nhất không đồng nghĩa với lợi nhuận cao nhất** (một khách hàng mua nhiều đơn có biên lợi nhuận thấp hoặc được trợ giá vận chuyển nhiều có thể mang lại lợi nhuận ròng thấp hơn khách hàng khác).

### Có nên cấp toàn bộ ngân sách ưu đãi cho khách hàng `C02` không?
- **Không nên.** Việc dồn toàn bộ ngân sách ưu đãi cho một khách hàng duy nhất dựa trên doanh thu quá khứ có hai rủi ro lớn:
  1. **Lãng phí ngân sách (cannibalization):** Khách hàng chi tiêu cao có thể vẫn tiếp tục mua mà không cần ưu đãi lớn.
  2. **Bỏ lỡ tăng trưởng:** Không tối ưu được tỷ suất sinh lời trên chi phí ưu đãi (ROI) ở các nhóm khách hàng tiềm năng khác (như `C04` — `1,960,000 VND`, `C01` — `1,900,000 VND`, `C07` — `1,842,400 VND`).

### Dữ liệu cần thu thập thêm
1. **Cấu trúc chi phí & lợi nhuận theo đơn/sản phẩm:** Giá vốn hàng bán (COGS), chi phí vận chuyển thực tế (nhà bán chịu vs. khách trả), phí cổng thanh toán, phí đóng gói/vận hành, thuế, và giá trị khuyến mãi/chiết khấu đã áp dụng trên từng đơn.
2. **Hành vi & độ nhạy ưu đãi của khách hàng:** Tần suất mua hàng, thời gian mua gần nhất (RFM), tỷ lệ hủy/hoàn đơn theo từng khách hàng, lịch sử dùng voucher và độ nhạy giá/uplift khi có khuyến mãi.
3. **Mục tiêu kinh doanh của ngân sách ưu đãi:** Mục tiêu là giữ chân khách VIP, kích thích tần suất mua lại, hay mở rộng tệp khách hàng mới.

---

## 5. Cách đối chiếu kết quả

Để đảm bảo dữ liệu đầu ra chính xác và nhất quán, thực hiện các bước kiểm tra chéo sau:

1. **Đối chiếu số lượng bản ghi:**
   $$\text{valid\_orders } (20) + \text{excluded\_orders } (30) = 50 \text{ dòng dữ liệu gốc trong } \texttt{orders.csv}$$
2. **Đối chiếu tổng doanh thu giữa các tệp:**
   - Tổng cột `revenue_vnd` trong `clean.csv` = `10,542,400`.
   - Trường `revenue_vnd` trong `summary.json` = `10,542,400`.
   - Tổng toàn bộ giá trị trong `summary.json["revenue_by_customer"]` = `10,542,400`.
3. **Kiểm tra tính duy nhất và thứ tự ưu tiên loại trừ:**
   - Không có `order_id` nào xuất hiện quá 1 lần trong `clean.csv`.
   - Mỗi dòng bị loại trong `excluded.csv` đều khớp đúng số thứ tự dòng trong `orders.csv` (header = dòng 1) và tuân thủ đúng thứ tự ưu tiên lý do (ví dụ dòng 23 `O012` vừa trùng `order_id` vừa thiếu `amount` nên được ghi `DUPLICATE`).
4. **Kiểm tra tự động bằng Python:**
   ```bash
   python -c "import csv, json; c=list(csv.DictReader(open('deliverable/ship/B01/clean.csv'))); e=list(csv.DictReader(open('deliverable/ship/B01/excluded.csv'))); s=json.load(open('deliverable/ship/B01/summary.json')); assert len(c)+len(e)==50; assert len(c)==s['valid_orders']; assert sum(int(r['revenue_vnd']) for r in c)==s['revenue_vnd']==sum(s['revenue_by_customer'].values()); assert len({r['order_id'] for r in c})==len(c); print('Reconciliation OK')"
   ```
