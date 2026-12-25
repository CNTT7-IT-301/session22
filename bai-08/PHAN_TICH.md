# Phân tích và thiết kế: tốc độ bốc dỡ Gemadept

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem | Không nhập thêm | Mã và số container theo thứ tự đến | Hàng rỗng không in dòng tàu |
| 2. Thêm | Mã và số container (str) | Đã thêm GMD06, tàu vào cuối hàng | Mã tàu phải có dạng GMD và 2 chữ số. Mã tàu đã có: GMD02. Số container phải là số nguyên từ 1 đến 5000 |
| 3. Chọn | "1" hoặc "2" (str) | Đang dùng giải pháp 1 hoặc 2 | Giải pháp phải là 1 hoặc 2. Giữ nguyên lựa chọn cũ khi lỗi |
| 4. Tìm | Số giờ T nhập dạng chuỗi, đổi sang int | Giờ từng tàu, tốc độ nhỏ nhất, tổng giờ, số lần kiểm tra | Số giờ phải là số nguyên từ 1 đến 10000. Chưa có tàu nào. Không thể xong 5 tàu trong 4 giờ |
| 5. Đo | Không nhập thêm | Thời gian và số lần kiểm tra của hai cách cho 100, 200, 400 tàu | Đo trên hàng giả riêng |
| 6. Thoát | Không nhập thêm | Tạm biệt! | Kết thúc vòng lặp |

## 2. Luồng chương trình

1. Tạo hàng mẫu gồm 5 tàu, chọn giải pháp 2.
2. Hiện menu, đọc lựa chọn. Nếu sai, in “Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.” rồi hỏi lại.
3. Khi thêm tàu, bỏ khoảng trắng, đổi mã sang chữ hoa, kiểm tra định dạng, trùng mã và số container trước khi thêm. Khi đổi giải pháp, chỉ cập nhật sau khi chọn hợp lệ.
4. Khi tìm tốc độ, kiểm tra T, hàng rỗng và T < n. Dùng hàm đang chọn để nhận tốc độ và số lần kiểm tra. Tính giờ mỗi tàu rồi cộng để in báo cáo.
5. Lỗi nghiệp vụ được in với tiền tố “Lỗi: ”. Quay lại menu sau mỗi thao tác, thoát khi chọn 6.

## 3. Hai giải pháp: ý tưởng, tính đơn điệu, mã giả

Gọi n là số tàu, M là số container lớn nhất. Mỗi tàu dùng trọn số giờ đã làm tròn lên. Với c container và tốc độ s, số giờ là (c + s − 1) // s. Phải làm tròn riêng vì giờ dư của tàu trước không chuyển cho tàu sau.

| Tốc độ s | Giờ 5 tàu theo thứ tự | Tổng | Kịp 20 giờ? |
|---:|---|---:|---|
| 1 | 340, 125, 610, 90, 455 | 1620 | Không |
| 89 | 4, 2, 7, 2, 6 | 21 | Không |
| 90 | 4, 2, 7, 1, 6 | 20 | Có |
| 91 | 4, 2, 7, 1, 5 | 19 | Có |
| 95 | 4, 2, 7, 1, 5 | 19 | Có |
| 610 | 1, 1, 1, 1, 1 | 5 | Có |

Tăng tốc độ khiến số giờ mỗi tàu giảm hoặc giữ nguyên. Vì vậy nếu s kịp thì mọi tốc độ lớn hơn đều kịp. Hai mức 91 và 95 cho thấy tổng giờ có thể giữ nguyên.

Tốc độ nguyên dương nhỏ nhất là 1. Với s = M, mỗi tàu cần đúng 1 giờ. Nếu T ≥ n thì M chắc chắn đủ. Nếu T < n, dù tăng tốc độ cũng không thể kịp. Hàng rỗng phải báo lỗi trước khi tính max.

**Giải pháp 1.** Sau khi kiểm tra điều kiện, đặt s = 1. Trong khi hours_needed(ships, s) > T, tăng s lên 1. Trả (s, s) vì đã kiểm tra mỗi tốc độ đúng một lần, kể cả lần thành công.

**Giải pháp 2.** Tìm nhị phân trên tốc độ theo mã giả sau.

    Kiểm tra tính khả thi
    lo = 1, hi = M, best = M, checks = 0
    Trong khi lo <= hi:
        mid = (lo + hi) // 2
        h = hours_needed(ships, mid)
        checks = checks + 1
        Nếu h <= T:
            best = mid
            hi = mid - 1
        Ngược lại:
            lo = mid + 1
    Trả (best, checks)

## 4. Giải pháp 2: bất biến, chạy tay 20 giờ

Bất biến trước mỗi vòng lặp là best luôn kịp và là tốc độ nhỏ nhất đã biết chắc kịp. Mọi tốc độ nhỏ hơn best có thể cải thiện đáp án đều còn trong [lo, hi]. Ban đầu M chắc chắn kịp theo điều kiện T ≥ n.

Nếu mid kịp, lưu mid và chỉ tìm bên trái. Nếu mid trễ, loại mid cùng toàn bộ tốc độ nhỏ hơn. Đoạn tìm giảm sau từng bước. Khi lo > hi, không còn ứng viên nào tốt hơn best.

| Lần | lo | hi | mid | Giờ | best sau bước | Cập nhật |
|---:|---:|---:|---:|---:|---:|---|
| 1 | 1 | 610 | 305 | 8 | 305 | hi = 304 |
| 2 | 1 | 304 | 152 | 13 | 152 | hi = 151 |
| 3 | 1 | 151 | 76 | 24 | 152 | lo = 77 |
| 4 | 77 | 151 | 114 | 16 | 114 | hi = 113 |
| 5 | 77 | 113 | 95 | 19 | 95 | hi = 94 |
| 6 | 77 | 94 | 85 | 22 | 95 | lo = 86 |
| 7 | 86 | 94 | 90 | 20 | 90 | hi = 89 |
| 8 | 86 | 89 | 87 | 22 | 90 | lo = 88 |
| 9 | 88 | 89 | 88 | 21 | 90 | lo = 89 |
| 10 | 89 | 89 | 89 | 21 | 90 | lo = 90 |

Dừng vì 90 > 89. Kết quả là 90 container/giờ sau 10 lần kiểm tra. Tốc độ 89 cần 21 giờ, nên 90 là nhỏ nhất. Khi T = 5, tàu 610 container phải hoàn thành trong một giờ nên đáp án là 610.

## 5. So sánh 5 tiêu chí và số đo

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Tốc độ | O(n × s) với s là đáp án, xấu nhất O(nM) | O(n log(M + 1)), gồm tìm max và các lần tính giờ |
| Bộ nhớ phụ | O(1) | O(1), dùng vòng lặp |
| Dễ đọc | Thử tăng từng đơn vị | Cần hiểu hai biên và best |
| Dễ bảo trì | Dễ kiểm tra với dữ liệu nhỏ | Cần giữ tính đơn điệu và cập nhật đúng biên |
| Phù hợp bối cảnh | Đối chứng khi kiểm thử | Tính nhanh cho hàng chờ lớn |

Phiên bản Python, máy đo: CPython 3.14.5, Windows x64, Intel Family 6 Model 186. Dùng timeit.default_timer, khởi tạo lại seed 20 cho mỗi n, T = 3n. Mỗi cặp phép đo dùng chung một hàng chờ, bỏ thời gian tạo dữ liệu và in kết quả.

| n | Giải pháp 1 (ms) | Giải pháp 2 (ms) | Kiểm tra 1 | Kiểm tra 2 |
|---:|---:|---:|---:|---:|
| 100 | 17,3 | 0,3 | 894 | 13 |
| 200 | 31,7 | 0,7 | 876 | 13 |
| 400 | 66,3 | 0,9 | 941 | 12 |

Hai giải pháp trả cùng tốc độ trên 300 hàng chờ ngẫu nhiên trong bộ kiểm tra. Với 100.000 tàu, giải pháp 2 đạt giới hạn 3 giây và tối đa 13 lần kiểm tra. Mốc 10.000 giờ áp dụng cho nhập liệu menu. Hàm thuật toán nhận trực tiếp ngân sách lớn hơn cho phép thử tải.

## 6. Lựa chọn

Chọn giải pháp 2 cho điều độ. Với 400 tàu, số lần duyệt cả hàng giảm từ 941 xuống 12. Giữ giải pháp 1 để kiểm tra chéo trên dữ liệu nhỏ. Nếu quy tắc tính giờ thay đổi, cần kiểm tra lại tính đơn điệu trước khi tiếp tục dùng tìm nhị phân.
