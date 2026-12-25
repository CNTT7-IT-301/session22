"""Chương trình menu dòng lệnh tính tốc độ bốc dỡ Gemadept. Chạy: python main.py"""
from toc_do_boc_do import make_ships, hours_needed, check_hours, choose, add_ship, benchmark


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== GEMADEPT - TỐC ĐỘ BỐC DỠ NHỎ NHẤT =====")
    print("1. Xem hàng chờ cập bến")
    print("2. Thêm tàu")
    print("3. Chọn giải pháp")
    print("4. Tìm tốc độ nhỏ nhất")
    print("5. Đo so sánh hai giải pháp")
    print("6. Thoát")


def main():
    """Vòng lặp menu; bắt đầu với giải pháp 2; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    ships = make_ships()
    which = "2"
    find = choose(which)
    while True:
        show_menu()
        try:
            option = input("Chọn chức năng (1-6): ").strip()
            if option == "1":
                for code, count in ships:
                    print(f"{code} | {count} container")
            elif option == "2":
                code = input("Mã tàu: ")
                count = input("Số container: ")
                print(f"Đã thêm {add_ship(ships, code, count)}")
            elif option == "3":
                print("1. Thử lần lượt")
                print("2. Tìm nhị phân trên tốc độ")
                new_choice = input("Chọn giải pháp (1-2): ").strip()
                # Chỉ đổi lựa chọn sau khi xác nhận hợp lệ.
                find = choose(new_choice)
                which = new_choice
                print(f"Đang dùng giải pháp {which}")
            elif option == "4":
                hours = check_hours(input("Số giờ cho phép: "))
                speed, checks = find(ships, hours)
                total = 0
                for code, count in ships:
                    duration = (count + speed - 1) // speed
                    total += duration
                    print(f"{code} | {count} container | {duration} giờ")
                print(f"Tốc độ nhỏ nhất: {speed} container/giờ, tổng {total}/{hours} giờ")
                print(f"Giải pháp {which}: {checks} lần kiểm tra")
            elif option == "5":
                print("n | giải pháp 1 (ms) | giải pháp 2 (ms) | kiểm tra 1 | kiểm tra 2")
                for n, ms1, ms2, k1, k2 in benchmark():
                    print(f"{n} | {ms1:.1f} | {ms2:.1f} | {k1} | {k2}")
            elif option == "6":
                print("Tạm biệt!")
                break
            else:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.")
        except ValueError as error:
            print(f"Lỗi: {error}")
        except EOFError:
            break


if __name__ == "__main__":
    main()
