# Phân tích và thiết kế: sao kê BIDV

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem | Không nhập thêm | Ngày, mã, số tiền và nội dung theo thứ tự ngày | Sổ rỗng không in dòng giao dịch |
| 2. Thêm | Ngày, số tiền có thể có dấu, nội dung (3 chuỗi) | Đã thêm GD0009 ở vị trí 6 với giao dịch mẫu ngày 05/12 | Lỗi ngày, tiền hoặc nội dung như bên dưới. Không thay đổi sổ hay số mã |
| 3. Tra | Hai ngày YYYY-MM-DD (str) | Các dòng trong khoảng, số giao dịch, tiền vào dương, tiền ra âm | Khoảng trống hoặc sổ rỗng in Có 0 giao dịch \| tiền vào 0đ \| tiền ra 0đ. Khoảng ngược báo lỗi |
| 4. Đo | Không nhập thêm | Ba dòng thời gian theo ms cho 200 truy vấn mỗi cỡ sổ | Dùng sổ giả riêng, không thay đổi sổ đang xem |
| 5. Thoát | Không nhập thêm | Số giao dịch và lời chào | Không cần sổ có dữ liệu |

Các lỗi nghiệp vụ có tiền tố “Lỗi: ”, được kiểm tra theo thứ tự nhập.

- Ngày phải có dạng YYYY-MM-DD
- Số tiền phải là số nguyên khác 0, từ -500000000 đến 500000000
- Nội dung phải có từ 1 đến 30 ký tự
- Khoảng ngày không hợp lệ: 2026-12-08 - 2026-12-01

Hàm check_date gốc kiểm tra tháng 1–12, ngày 1–31, chưa xét số ngày thực tế của từng tháng.

## 2. Luồng chương trình

1. Tạo Statement từ 8 giao dịch mẫu đã xếp theo ngày. Tạo dates và cấp số tiếp theo là 9.
2. In menu rồi đọc lựa chọn. Nếu ngoài 1–5, in “Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.” rồi hỏi lại.
3. Khi thêm, kiểm tra ngày, số tiền và nội dung đã bỏ khoảng trắng. Tìm vị trí, chèn đồng thời vào hai danh sách rồi mới tăng số mã.
4. Khi tra, kiểm tra hai ngày và thứ tự trước khi in. Lấy lát cắt, cộng riêng các khoản dương và âm. Khi đo, tạo dữ liệu bên ngoài phần tính giờ.
5. Nếu gặp ValueError, in lý do rồi quay về menu. Chỉ mục 5 kết thúc phiên tương tác bình thường.

## 3. Chọn bisect_left / bisect_right; bảng hai mốc

Ngày đầu cần vị trí đầu tiên có ngày ≥ start. Ngày cuối cần vị trí đầu tiên có ngày > end vì Python bỏ phần tử tại chỉ số dừng. Do đó i = bisect_left(dates, start), j = bisect_right(dates, end). Lấy rows[i:j] sẽ đủ cả hai đầu và có j − i giao dịch.

| Khoảng ngày năm 2026 trên sổ ban đầu | i | j | Số dòng | Mã |
|---|---:|---:|---:|---|
| 01/12 – 05/12 | 0 | 6 | 6 | GD0001 đến GD0006 |
| 05/12 – 05/12 | 3 | 6 | 3 | GD0004 đến GD0006 |
| 06/12 – 07/12 | 6 | 6 | 0 | Không có |
| 01/11 – 30/11 | 0 | 0 | 0 | Không có |
| Sổ rỗng, khoảng hợp lệ | 0 | 0 | 0 | Không có |

Khi thêm ngày 05/12, bisect_right trả 6. GD0009 đứng sau GD0006 và trước GD0007. Thêm khoản −120.000đ xong, riêng ngày 05/12 có 4 giao dịch, tiền vào 2.000.000đ, tiền ra −254.000đ.

## 4. List dates song song

Mỗi rows[i] là một tuple còn khóa tra là chuỗi. Tách dates giúp so sánh trực tiếp các chuỗi ngày theo thứ tự năm, tháng, ngày. Có thể dùng key trên rows, nhưng dates theo mẫu giúp tránh trích lại khóa trong từng lần tra.

Luôn giữ dates[i] == rows[i][0]. Tạo dates tốn O(n) thời gian và O(n) bộ nhớ cho các tham chiếu. Tìm vị trí thêm tốn O(log n), sau đó hai lần insert có thể dịch chuyển O(n) phần tử. Chèn ở đầu sổ tốn nhiều công nhất.

## 5. Số đo và Big-O

Phiên bản Python, máy đo: CPython 3.14.5, Windows x64, Intel Family 6 Model 186. Đo bằng timeit, seed 20, cùng 200 khoảng cho mỗi cỡ sổ, bỏ thời gian sinh dữ liệu.

| n | period_scan (ms) | bounds (ms) |
|---:|---:|---:|
| 20.000 | 1210,8 | 1,63 |
| 40.000 | 1946,4 | 1,81 |
| 80.000 | 4532,0 | 1,49 |

Khi n tăng gấp đôi, thời gian quét tăng khoảng 1,61 rồi 2,33 lần. Hai mốc tìm bằng bisect dao động quanh 1,5–1,8 ms cho 200 lượt. Số đo ngắn chịu ảnh hưởng của tải máy.

- period_scan duyệt n dòng, tốn O(n) thời gian và O(k) bộ nhớ kết quả với k dòng khớp.
- bounds chỉ trả hai chỉ số, tốn O(log n) thời gian và O(1) bộ nhớ phụ. Bộ kiểm tra đã xác nhận 20.000 lượt trên 200.000 dòng trong giới hạn đề.
- period cần thêm O(k) để sao chép. summary cộng trực tiếp trên các chỉ số nên tổng thời gian O(log n + k), bộ nhớ phụ O(1).

Bảng đo so sánh việc tạo cả danh sách với việc tìm hai mốc. Nếu phải hiển thị cả sổ thì vẫn cần đọc và in n dòng.
