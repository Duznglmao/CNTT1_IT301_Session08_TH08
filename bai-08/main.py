"""Chương trình menu dòng lệnh quầy thu ngân Co.opmart. Chạy: python main.py"""
from quay_thu_ngan import make_store, join, serve, merge_v1, merge_v2, benchmark

SIZES = (500, 1000, 2000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== CO.OPMART - QUẦY THU NGÂN =====")
    print("1. Xem hai quầy")
    print("2. Khách vào quầy")
    print("3. Đóng quầy 2, chuyển khách sang quầy 1")
    print("4. Phục vụ khách")
    print("5. Đo so sánh hai giải pháp")
    print("6. Thoát")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-6; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    store = make_store()
    while True:
        show_menu()
        choice = input("Chọn chức năng (1-6): ").strip()
        match choice:
            case "1":
                print(f"Quầy 1: {store.lanes[0].to_text()}")
                print(f"Quầy 2: {store.lanes[1].to_text()}")
            case "2":
                text = input("Quầy: ")
                try:
                    number = join(store, text)
                except ValueError as error:
                    print(f"Lỗi: {error}")
                    continue
                print(f"Khách số {number} vào quầy {text.strip()}.")
            case "3":
                print("1. Giải pháp 1")
                print("2. Giải pháp 2")
                pick = input("Chọn giải pháp: ").strip()
                if pick == "1":
                    moved = merge_v1(store.lanes[0], store.lanes[1])
                elif pick == "2":
                    moved = merge_v2(store.lanes[0], store.lanes[1])
                else:
                    print("Lựa chọn không hợp lệ.")
                    continue
                print(f"Đã chuyển {moved} khách sang quầy 1.")
            case "4":
                text = input("Quầy: ")
                try:
                    number = serve(store, text)
                except ValueError as error:
                    print(f"Lỗi: {error}")
                    continue
                print(f"Quầy {text.strip()} phục vụ khách số {number}.")
            case "5":
                print("n | giải pháp 1 (ms) | giải pháp 2 (ms)")
                for n, ms_1, ms_2 in benchmark(SIZES):
                    print(f"{n} | {ms_1:.2f} | {ms_2:.2f}")
            case "6":
                print("Co.opmart cảm ơn quý khách!")
                return
            case _:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.")


if __name__ == "__main__":
    main()
