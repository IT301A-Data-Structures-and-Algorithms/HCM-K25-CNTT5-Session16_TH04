"""Thứ tự lên máy bay của Vietjet Air: theo nhóm ưu tiên, rồi hàng ghế từ cuối máy bay lên."""

GROUPS = ["Hỗ trợ đặc biệt", "SkyBoss", "Thường"]

# Thông báo lỗi dùng chung (đúng từng chữ như đề)
SEAT_ERROR = "Ghế phải gồm hàng 1-40 và chữ A-F, ví dụ 31F"
GROUP_ERROR = "Nhóm phải là một trong: Hỗ trợ đặc biệt, SkyBoss, Thường"
TICKET_ERROR = "Mã vé phải có dạng VJ và 4 chữ số"
SEAT_LETTERS = "ABCDEF"


def make_passengers():
    """Có sẵn. Dữ liệu mẫu: list hành khách [mã vé, nhóm, ghế] theo thứ tự check-in."""
    return [["VJ1001", "Thường", "12C"], ["VJ1002", "SkyBoss", "2A"], ["VJ1003", "Thường", "31F"],
            ["VJ1004", "Hỗ trợ đặc biệt", "18B"], ["VJ1005", "Thường", "31A"], ["VJ1006", "SkyBoss", "1C"]]


def parse_seat(text):
    """Ghế dạng <hàng 1-40><chữ A-F>, ví dụ 31F; trả (hàng, chữ); sai thì ValueError."""
    seat_text = text.strip().upper()
    # Ít nhất 2 ký tự: phần hàng (chữ số) + đúng 1 chữ ghế ở cuối
    if len(seat_text) < 2:
        raise ValueError(SEAT_ERROR)
    row_text, letter = seat_text[:-1], seat_text[-1]
    if not row_text.isdigit() or letter not in SEAT_LETTERS:
        raise ValueError(SEAT_ERROR)
    row = int(row_text)
    if row < 1 or row > 40:
        raise ValueError(SEAT_ERROR)
    return row, letter


def group_rank(name):
    """Hạng của nhóm (0, 1, 2), không phân biệt hoa thường; sai thì ValueError."""
    wanted = name.strip().casefold()
    for rank in range(len(GROUPS)):
        if GROUPS[rank].casefold() == wanted:
            return rank
    raise ValueError(GROUP_ERROR)


def check_ticket(ticket):
    """Mã vé dạng VJ + 4 chữ số (không phân biệt hoa thường); trả mã đã viết hoa."""
    ticket_code = ticket.strip().upper()
    if len(ticket_code) != 6 or not ticket_code.startswith("VJ") or not ticket_code[2:].isdigit():
        raise ValueError(TICKET_ERROR)
    return ticket_code


def check_in(passengers, ticket, group, seat):
    """Thêm hành khách; trả mã vé đã viết hoa."""
    # 1. Mã vé đúng dạng và chưa check-in
    ticket_code = check_ticket(ticket)
    for passenger in passengers:
        if passenger[0] == ticket_code:
            raise ValueError(f"Hành khách đã check-in: {ticket_code}")
    # 2. Nhóm hợp lệ -> lưu tên nhóm dạng chuẩn
    group_name = GROUPS[group_rank(group)]
    # 3. Ghế hợp lệ -> lưu dạng chuẩn (viết hoa), rồi kiểm tra trùng ghế
    row, letter = parse_seat(seat)
    seat_code = f"{row}{letter}"
    for passenger in passengers:
        if passenger[2].upper() == seat_code:
            raise ValueError(f"Ghế {seat_code} đã có người")
    # Chỉ thêm khi mọi dữ liệu đều hợp lệ
    passengers.append([ticket_code, group_name, seat_code])
    return ticket_code


def boarding_key(passenger):
    """Khóa xếp (nhóm, -hàng, chữ ghế): so sánh tuple tăng dần cho ra hàng GIẢM dần nhờ dấu trừ."""
    row, letter = parse_seat(passenger[2])
    return (group_rank(passenger[1]), -row, letter)


def boarding_order(passengers):
    """List MỚI theo thứ tự lên máy bay; Insertion sort, không sửa passengers."""
    order = [passenger[:] for passenger in passengers]  # bản chép từng khách
    for i in range(1, len(order)):
        current = order[i]
        current_key = boarding_key(current)
        j = i - 1
        # Dời các khách có khóa lớn hơn sang phải một ô (dừng khi gặp khóa <= : giữ ổn định)
        while j >= 0 and boarding_key(order[j]) > current_key:
            order[j + 1] = order[j]
            j -= 1
        order[j + 1] = current  # chèn khách hiện tại vào chỗ trống
    return order


def board(passengers, k_text):
    """Mời k khách đầu theo thứ tự lên máy bay (k từ 1 đến số khách đang chờ); xóa họ khỏi danh sách; trả list mã vé."""
    waiting = len(passengers)
    k_error = f"Số khách phải từ 1 đến {waiting}"
    k_text = k_text.strip()
    if not k_text.isdigit():
        raise ValueError(k_error)
    k = int(k_text)
    if k < 1 or k > waiting:
        raise ValueError(k_error)
    # k khách đầu theo thứ tự lên máy bay
    boarded_tickets = [passenger[0] for passenger in boarding_order(passengers)[:k]]
    # Xóa họ khỏi danh sách chờ (sửa tại chỗ để bên gọi thấy thay đổi)
    remaining = [passenger for passenger in passengers if passenger[0] not in boarded_tickets]
    passengers[:] = remaining
    return boarded_tickets
