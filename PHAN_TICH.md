# Phân tích bài toán đối soát VNPAY

## 1. Input và output

Một giao dịch có dạng `["VP1001", 150000]`: phần tử đầu là mã, phần tử sau là số tiền. Mỗi sổ là danh sách giao dịch.

| Chức năng | Input | Output |
|---|---|---|
| 1. Tóm tắt | Hai sổ | Số giao dịch và tổng tiền của từng sổ |
| 2. Thêm giao dịch | Sổ, mã, số tiền | Thêm giao dịch hoặc in thông báo lỗi |
| 3. Đối soát | Hai sổ, chọn giải pháp 1 hoặc 2 | Ba nhóm mã: chỉ có ở hệ thống, chỉ có ở ngân hàng, lệch tiền |
| 4. Benchmark | Các kích thước dữ liệu | Thời gian chạy hai giải pháp |
| 5. Thoát | Chọn `5` | In lời chào tạm biệt và kết thúc |

### Các trường hợp cần lưu ý

| Trường hợp | Cách xử lý |
|---|---|
| Hai sổ ghi khác thứ tự | Ghép giao dịch theo mã, không theo vị trí |
| Một hoặc cả hai sổ rỗng | Trả về các nhóm phù hợp; nhóm trống in `(không có)` |
| Mã sai | Báo `Mã giao dịch phải gồm VP và 4 chữ số trở lên` |
| Mã đã có trong sổ | Báo `Mã <MÃ> đã có trong sổ` |
| Số tiền không phải số nguyên dương | Báo `Số tiền phải là số nguyên dương` |
| Đối soát | Chỉ đọc dữ liệu, không thay đổi hai sổ; kết quả xếp theo mã |
| Lựa chọn menu phụ sai | Báo `Lựa chọn không hợp lệ.` |
| Lựa chọn menu chính sai | Báo `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

## 2. Luồng chương trình

```text
Tạo hai sổ mẫu
Lặp menu chính:
  1: tính và in số giao dịch, tổng tiền
  2: chọn sổ, nhập mã và tiền, kiểm tra rồi thêm
  3: chọn giải pháp đối soát, in ba nhóm
  4: chạy benchmark và in bảng
  5: in lời chào, kết thúc
  lựa chọn khác: báo lỗi và hỏi lại
```

## 3. Hai cách đối soát

Dữ liệu mẫu cho thấy: `VP1005` chỉ có ở hệ thống, `VP1004` chỉ có ở ngân hàng, `VP1003` có tiền `89000` và `98000` nên bị lệch.

### Giải pháp 1: tìm bằng vòng lặp

Với mỗi mã ở sổ hệ thống, lần lượt tìm mã đó trong sổ ngân hàng; sau đó duyệt ngân hàng để tìm mã không có ở hệ thống. Nếu cùng mã nhưng khác tiền thì ghi vào nhóm lệch.

```text
duyệt từng giao dịch hệ thống:
  tìm mã trong toàn bộ sổ ngân hàng
  không thấy -> chỉ có ở hệ thống
  thấy nhưng tiền khác -> lệch tiền

duyệt từng giao dịch ngân hàng:
  không thấy mã trong sổ hệ thống -> chỉ có ở ngân hàng
```

Nếu hai sổ lần lượt có `n` và `m` giao dịch, thời gian khoảng `O(n × m)`.

### Giải pháp 2: tra cứu bằng từ điển

Chuyển mỗi sổ thành từ điển `mã -> số tiền`. Ví dụ:

```text
Hệ thống: {"VP1001": 150000, "VP1003": 89000}
Ngân hàng: {"VP1001": 150000, "VP1003": 98000, "VP1004": 45000}
```

Tra mã trong từ điển để tìm giao dịch thiếu hoặc lệch tiền; cuối cùng sắp xếp các nhóm theo mã.

```text
tạo từ điển cho hai sổ
duyệt mã hệ thống để tìm mã thiếu ở ngân hàng hoặc lệch tiền
duyệt mã ngân hàng để tìm mã thiếu ở hệ thống
sắp xếp ba nhóm và trả kết quả
```

Thời gian trung bình `O(n + m + k log k)`, trong đó `k` là số kết quả cần sắp xếp. Bộ nhớ phụ `O(n + m)` để tạo từ điển.

## 4. So sánh

| Tiêu chí | Giải pháp 1: vòng lặp | Giải pháp 2: từ điển |
|---|---|---|
| Tốc độ | `O(n × m)`; số đo bên dưới | Trung bình `O(n + m + k log k)`; số đo bên dưới |
| Bộ nhớ phụ | `O(1)` ngoài danh sách kết quả | `O(n + m)` cho hai từ điển |
| Dễ đọc | Dễ hình dung cách tìm từng mã | Dễ tra cứu; cần hiểu từ điển |
| Dễ bảo trì | Có nhiều lượt tìm lặp lại | Các bước tìm mã và so tiền rõ ràng |
| Phù hợp ngày sale | Không phù hợp dữ liệu lớn | Phù hợp; đạt yêu cầu 100.000 giao dịch trong 2 giây |

Phiên bản Python: 3.15.2 | OS: Windows-10-10.0.19045-SP0 | CPU: Intel64 Family 6 Model 78 Stepping 3, GenuineIntel

| n | Giải pháp 1 (ms) | Giải pháp 2 (ms) |
|---:|---:|---:|
| 1.000 | 132.6 | 0.4 |
| 2.000 | 508.7 | 0.9 |
| 4.000 | 2150.9 | 1.7 |

Số đo có thể khác theo máy. Chọn giải pháp 2 cho ngày sale vì xử lý dữ liệu lớn nhanh hơn rõ rệt; giải pháp 1 vẫn hữu ích để học cách đối chiếu bằng vòng lặp.
