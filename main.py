"""Chương trình menu dòng lệnh tồn kho Coolmate. Chạy: python main.py"""
from ton_kho import StockV1, StockV2, make_store, parse, switch, benchmark

SIZES = (2000, 4000, 8000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== COOLMATE - TỒN KHO =====")
    print("1. Tra tồn theo mã")
    print("2. Nhập kho")
    print("3. Xuất kho")
    print("4. Chọn giải pháp sổ tồn")
    print("5. Đo so sánh hai giải pháp")
    print("6. Thoát")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-6; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    store = make_store(StockV1)
    while True:
        show_menu()
        try:
            choice = int(input("Chọn chức năng (1-6): "))
        except ValueError:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.")
            continue

        if choice == 1:
            sku = input("Mã SKU: ").strip()
            try:
                print(f"{sku.upper()}: tồn {store.stock.qty(sku)}")
            except ValueError as error:
                print(f"Lỗi: {error}")
        elif choice == 2:
            text = input("Hàng nhập: ").strip()
            try:
                sku, qty = parse(text)
                remaining = store.stock.add(sku, qty)
                print(f"Đã nhập {qty} {sku}. Tồn: {remaining}")
            except ValueError as error:
                print(f"Lỗi: {error}")
        elif choice == 3:
            text = input("Hàng xuất: ").strip()
            try:
                sku, qty = parse(text)
                remaining = store.stock.take(sku, qty)
                print(f"Đã xuất {qty} {sku}. Tồn: {remaining}")
            except ValueError as error:
                print(f"Lỗi: {error}")
        elif choice == 4:
            while True:
                print("1. Giải pháp 1")
                print("2. Giải pháp 2")
                print("3. Quay lại")
                try:
                    solution = int(input("Chọn giải pháp (1-3): "))
                except ValueError:
                    print("Lựa chọn không hợp lệ.")
                    continue

                if solution == 1:
                    switch(store, StockV1)
                    print(f"Đang dùng giải pháp 1, giữ {store.stock.size()} mã.")
                    break
                if solution == 2:
                    switch(store, StockV2)
                    print(f"Đang dùng giải pháp 2, giữ {store.stock.size()} mã.")
                    break
                if solution == 3:
                    print("Lựa chọn không hợp lệ.")
                    break
                print("Lựa chọn không hợp lệ.")
        elif choice == 5:
            print("n | giải pháp 1 (ms) | giải pháp 2 (ms)")
            for n, list_ms, set_ms in benchmark(SIZES):
                print(f"{n} | {list_ms} | {set_ms}")
        elif choice == 6:
            print(f"Sổ tồn có {store.stock.size()} mã. Tạm biệt!")
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.")


if __name__ == "__main__":
    main()
