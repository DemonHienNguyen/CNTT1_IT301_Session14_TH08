# Phân tích và thiết kế: tồn kho Coolmate

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| Tra tồn | Mã SKU dạng chuỗi | `<SKU>: tồn <k>` | `Lỗi: Không có mã <SKU>` |
| Nhập kho | Dòng `SKU xSỐ`, số 1-10000 | `Đã nhập <số> <SKU>. Tồn: <k>` | `Lỗi: Dòng hàng sai dạng: <dòng>` |
| Xuất kho | Dòng `SKU xSỐ`, số 1-10000 | `Đã xuất <số> <SKU>. Tồn: <k>` | Thiếu mã hoặc tồn không đủ |
| Chọn giải pháp | Phím 1, 2 hoặc 3 ở menu phụ | Thông báo giải pháp đang dùng và số mã | `Lựa chọn không hợp lệ.` |
| Đo | Không nhập dữ liệu riêng | Bảng thời gian với n 2000, 4000, 8000 | Không áp dụng |
| Thoát | Chọn 6 | `Sổ tồn có <n> mã. Tạm biệt!` | Không áp dụng |

## 2. Luồng chương trình

- Mở kho mẫu; lặp in menu chính và đọc lựa chọn.
- Chọn 1: nhập SKU, tra tồn, bắt `ValueError`.
- Chọn 2: đọc dòng hàng, gọi `parse`, nhập kho, bắt `ValueError`.
- Chọn 3: đọc dòng hàng, gọi `parse`, xuất kho, bắt `ValueError`.
- Chọn 4: mở menu phụ, đổi `StockV1`/`StockV2` bằng `switch`, hoặc quay lại.
- Chọn 5: gọi `benchmark(SIZES)` và in bảng.
- Chọn 6: in tổng mã và kết thúc.

## 3. Số đo trên máy của bạn

| n | giải pháp 1 (ms) | giải pháp 2 (ms) |
|---|---|---|
| 2000 | 528.93 | 27.20 |
| 4000 | 2052.78 | 30.38 |
| 8000 | 9594.49 | 59.40 |

Các số trên là một lần đo trên máy hiện tại và có thể thay đổi giữa các lần chạy. Khi n tăng gấp đôi, giải pháp 1 tăng mạnh hơn tuyến tính do tra trên list. Giải pháp 2 gần tuyến tính hơn nhờ bảng băm và chaining.

## 4. Giải pháp 1

Giải pháp 1 lưu `_rows` là list các cặp `[SKU, tồn]`. Kho mẫu có:

```text
[["AT-BASIC-M",120], ["AT-BASIC-L",80], ["QJ-SHORT-M",45],
 ["TAT-COTTON",300], ["AK-GIO-XL",12], ["QL-JOG-L",0]]
```

`add`, `take`, `qty` duyệt list đến khi gặp SKU. Mỗi thao tác có thể duyệt O(n) cặp.

## 5. Giải pháp 2 (các ô của bảng băm)

Giải pháp 2 dùng `_buckets`, mỗi ô là một chain list. Ví dụ 8 ô:

```text
bucket0=[]; bucket1=[]; ...; bucket7=[]
```

Hash polynomial dịch từng ký tự và `% capacity`; khi hệ số tải vượt 0,75, bảng gấp đôi và rehash các cặp sang bucket mới. Với load <=0,75 trung bình mỗi thao tác tra nhanh hơn nhiều; trường hợp xấu vẫn duyệt chain trong bucket.

## 6. So sánh 5 tiêu chí và lựa chọn

| Tiêu chí | List | Bảng băm chaining |
|---|---|---|
| Thời gian tra trung bình | O(n) | Gần O(1) |
| Thời gian tra xấu nhất | O(n) | O(n) |
| Bộ nhớ | O(n) | O(n), thêm mảng bucket |
| Cài đặt | Đơn giản | Phức tạp hơn, cần resize/rehash |
| Ổn định với n lớn | Chậm rõ | Tốt hơn khi hash/resize hợp lý |

Giải pháp 2 là lựa chọn hợp lý cho kho lớn vì thao tác tra, nhập và xuất được giảm đáng kể; cần giữ hệ số tải và hash phân phối tốt. Nếu dùng `dict`, ta chọn `dict` lưu `SKU -> tồn` vì API tra/cập nhật trung bình O(1), code rõ và được tối ưu native; nhưng bài yêu cầu tự cài bảng băm nên không dùng `dict/set`.
