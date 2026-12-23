"""Chương trình menu dòng lệnh thứ tự lên máy bay Vietjet Air. Chạy: python main.py"""
from len_may_bay import make_passengers, check_in, boarding_order, board


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== VIETJET AIR - THỨ TỰ LÊN MÁY BAY =====")
    print("1. Xem thứ tự lên máy bay")
    print("2. Check-in hành khách")
    print("3. Mời khách lên máy bay")
    print("4. Thoát")


def view_order(passengers):
    """Chức năng 1: in thứ tự lên máy bay (không sửa danh sách check-in)."""
    order = boarding_order(passengers)
    if not order:
        print("Không còn khách chờ")
        return
    for position, (ticket, group, seat) in enumerate(order, start=1):
        print(f"{position}. {ticket} | {group} | ghế {seat}")


def check_in_menu(passengers):
    """Chức năng 2: nhập mã vé, nhóm, ghế rồi gọi check_in."""
    ticket = input("Mã vé: ")
    group = input("Nhóm (Hỗ trợ đặc biệt / SkyBoss / Thường): ")
    seat = input("Ghế: ")
    ticket_code = check_in(passengers, ticket, group, seat)
    print(f"Đã check-in {ticket_code}")


def board_menu(passengers):
    """Chức năng 3: nhập số khách k rồi mời k khách đầu lên máy bay."""
    k_text = input("Số khách mời lên: ")
    boarded = board(passengers, k_text)
    print("Mời lên máy bay: " + ", ".join(boarded))


def main():
    """Vòng lặp menu; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    passengers = make_passengers()
    actions = {"1": view_order, "2": check_in_menu, "3": board_menu}
    while True:
        show_menu()
        try:
            choice = input("Chọn chức năng (1-4): ").strip()
            if choice == "4":
                print(f"Còn {len(passengers)} khách chờ. Tạm biệt!")
                break
            if choice in actions:
                actions[choice](passengers)
            else:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.")
        except ValueError as error:
            # Lỗi dữ liệu từ hàm nghiệp vụ: báo và quay lại menu, không dừng chương trình
            print(f"Lỗi: {error}")
        except EOFError:
            # Hết dữ liệu nhập: thoát êm
            print()
            print(f"Còn {len(passengers)} khách chờ. Tạm biệt!")
            break


if __name__ == "__main__":
    main()
