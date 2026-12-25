"""Sao kê tài khoản BIDV theo ngày: sổ giao dịch luôn xếp theo ngày; tra khoảng ngày bằng bisect; đo so với cách duyệt cả sổ."""
from bisect import bisect_left, bisect_right
import random
import timeit


def make_rows():
    """Có sẵn. Dữ liệu mẫu: list (ngày, mã, số tiền, nội dung) xếp theo ngày; cùng ngày theo thứ tự phát sinh."""
    return [("2026-12-01", "GD0001", 15000000, "Nhận lương"), ("2026-12-01", "GD0002", -350000, "Thanh toán điện"),
            ("2026-12-03", "GD0003", -1200000, "Chuyển khoản"), ("2026-12-05", "GD0004", -89000, "Mua sắm online"),
            ("2026-12-05", "GD0005", 2000000, "Nhận chuyển khoản"), ("2026-12-05", "GD0006", -45000, "Cà phê"),
            ("2026-12-08", "GD0007", -5000000, "Gửi tiết kiệm"), ("2026-12-10", "GD0008", -150000, "Nạp điện thoại")]


def money(value):
    """Có sẵn. -350000 -> "-350.000đ"."""
    return "{:,}".format(value).replace(",", ".") + "đ"


def check_date(text):
    """Có sẵn. Ngày dạng YYYY-MM-DD (tháng 01-12, ngày 01-31); trả chuỗi đã bỏ khoảng trắng."""
    t = text.strip()
    p = t.split("-")
    if len(t) != 10 or len(p) != 3 or not all(x.isdigit() for x in p) or len(p[0]) != 4 \
            or not 1 <= int(p[1]) <= 12 or not 1 <= int(p[2]) <= 31:
        raise ValueError("Ngày phải có dạng YYYY-MM-DD")
    return t


def period_scan(rows, start, end):
    """Có sẵn. Bản cũ: duyệt cả sổ, trả các giao dịch có start <= ngày <= end."""
    return [r for r in rows if start <= r[0] <= end]


class Statement:
    """Sổ giao dịch luôn xếp theo ngày; dates là list ngày song song với rows (dates[i] == rows[i][0])."""

    def __init__(self, rows=()):
        self.rows = list(rows)
        self.dates = [r[0] for r in self.rows]
        self.next_no = len(self.rows) + 1

    def add(self, date_text, amount_text, note):
        """Thêm giao dịch; cùng ngày thì đứng sau các giao dịch đã có của ngày đó. Trả (mã mới, vị trí đã chèn)."""
        date = check_date(date_text)
        text = amount_text.strip()
        digits = text[1:] if text.startswith(("+", "-")) else text
        error = "Số tiền phải là số nguyên khác 0, từ -500000000 đến 500000000"
        if not digits.isdecimal():
            raise ValueError(error)
        try:
            amount = int(text)
        except ValueError:
            raise ValueError(error) from None
        if amount == 0 or abs(amount) > 500000000:
            raise ValueError(error)
        note = note.strip()
        if not 1 <= len(note) <= 30:
            raise ValueError("Nội dung phải có từ 1 đến 30 ký tự")

        # Chỉ thay đổi sổ khi mọi dữ liệu đều hợp lệ.
        i = bisect_right(self.dates, date)
        code = f"GD{self.next_no:04d}"
        self.rows.insert(i, (date, code, amount, note))
        self.dates.insert(i, date)
        self.next_no += 1
        return code, i

    def bounds(self, start_text, end_text):
        """Trả (vị trí đầu, vị trí sau cuối) của khoảng ngày [start, end] (gồm cả hai đầu). Dùng bisect, không vòng lặp."""
        start = check_date(start_text)
        end = check_date(end_text)
        if start > end:
            raise ValueError(f"Khoảng ngày không hợp lệ: {start} - {end}")
        # Lát cắt dừng trước j nên j phải nằm sau ngày cuối.
        return bisect_left(self.dates, start), bisect_right(self.dates, end)

    def period(self, start_text, end_text):
        """Các giao dịch trong khoảng ngày (list MỚI)."""
        i, j = self.bounds(start_text, end_text)
        return self.rows[i:j]

    def summary(self, start_text, end_text):
        """Trả (số giao dịch, tổng tiền vào, tổng tiền ra) trong khoảng ngày; tiền ra là số âm."""
        i, j = self.bounds(start_text, end_text)
        income = expense = 0
        for k in range(i, j):
            amount = self.rows[k][2]
            if amount > 0:
                income += amount
            else:
                expense += amount
        return j - i, income, expense


def fake_rows(rng, count):
    """Có sẵn. Sổ giả: count giao dịch trong năm 2026, xếp theo ngày."""
    days = sorted("2026-%02d-%02d" % (rng.randint(1, 12), rng.randint(1, 28)) for _ in range(count))
    return [(d, "GD%06d" % k, rng.choice((-1, 1)) * rng.randint(1, 500) * 1000, "x") for k, d in enumerate(days)]


def benchmark(sizes=(20000, 40000, 80000), queries=200):
    """Mỗi n một dòng (n, ms duyệt cả sổ, ms bisect) cho cùng queries khoảng ngày ngẫu nhiên; hạt giống 20."""
    rng = random.Random(20)
    def random_day():
        return f"2026-{rng.randint(1, 12):02d}-{rng.randint(1, 28):02d}"

    # Dùng lại cùng các khoảng cho mọi kích thước sổ.
    ranges = [sorted((random_day(), random_day())) for _ in range(queries)]
    results = []
    for n in sizes:
        book = Statement(fake_rows(rng, n))

        def scan():
            for start, end in ranges:
                period_scan(book.rows, start, end)

        def search():
            for start, end in ranges:
                book.bounds(start, end)

        slow = timeit.timeit(scan, number=1) * 1000
        fast = timeit.timeit(search, number=1) * 1000
        results.append((n, slow, fast))
    return results
