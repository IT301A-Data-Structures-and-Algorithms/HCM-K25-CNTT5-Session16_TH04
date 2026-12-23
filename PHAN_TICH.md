# Phân tích và thiết kế: thứ tự lên máy bay Vietjet

Mỗi hành khách là một list `[mã vé, nhóm, ghế]`, ví dụ `["VJ1004", "Hỗ trợ đặc biệt", "18B"]`. Danh sách `passengers` giữ **thứ tự check-in**; khi xem, chương trình xếp trên **bản chép**.

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem thứ tự | – | Mỗi khách một dòng `1. VJ1004 \| Hỗ trợ đặc biệt \| ghế 18B` theo thứ tự lên máy bay | Danh sách rỗng: `Không còn khách chờ`. Bẫy 1: `31A` trước `31F`, hàng 31 trước hàng 12 (cùng nhóm Thường). Bẫy 5: xem bao nhiêu lần, `passengers` vẫn giữ thứ tự check-in. |
| 2. Check-in | Mã vé (str), nhóm (str), ghế (str) | `Đã check-in VJ1007` | Bẫy 2: `vj1007`, `thường`, `25d` hợp lệ, lưu `VJ1007`, `Thường`, `25D`. Mã sai (`VN1008`, `VJ12`): `Lỗi: Mã vé phải có dạng VJ và 4 chữ số`. Bẫy 3: mã trùng: `Lỗi: Hành khách đã check-in: VJ1002`. Nhóm `VIP`: `Lỗi: Nhóm phải là một trong: Hỗ trợ đặc biệt, SkyBoss, Thường`. Ghế `0A`, `41A`, `12G`, `A12`, `12`: `Lỗi: Ghế phải gồm hàng 1-40 và chữ A-F, ví dụ 31F`. Bẫy 3: ghế `31f` đã có: `Lỗi: Ghế 31F đã có người`. Lỗi thì không thêm. |
| 3. Mời k khách | k (str → int) | `Mời lên máy bay: VJ1004, VJ1002`; họ bị xóa khỏi danh sách chờ | Bẫy 4: `0`, lớn hơn số khách chờ, chữ: `Lỗi: Số khách phải từ 1 đến <n>` (n là số khách đang chờ). Mời hết thì danh sách rỗng, xem lại in `Không còn khách chờ`. |
| 4. Thoát | – | `Còn <n> khách chờ. Tạm biệt!` | – |
| Menu chính sai | Chuỗi khác 1–4 | – | `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.` |

Các hàm nghiệp vụ (`parse_seat`, `group_rank`, `check_in`, `boarding_order`, `board`) **không** gọi `input()`/`print()`: dữ liệu sai thì `raise ValueError(<thông báo>)`; `main.py` bắt lỗi và in `Lỗi: <thông báo>`.

## 2. Luồng chương trình

```
passengers ← make_passengers()
LẶP:
    in menu chính
    choice ← nhập "Chọn chức năng (1-4): "
    THỬ:
        nếu choice = "4": in "Còn <len> khách chờ. Tạm biệt!", DỪNG
        nếu choice = "1":
            order ← boarding_order(passengers)        # bản chép đã xếp
            nếu order rỗng: in "Không còn khách chờ"
            ngược lại: in từng dòng "<stt>. <mã> | <nhóm> | ghế <ghế>"
        nếu choice = "2":
            nhập mã vé, nhóm, ghế; code ← check_in(...); in "Đã check-in code"
        nếu choice = "3":
            nhập k; ds ← board(passengers, k); in "Mời lên máy bay: " + nối ds bằng ", "
        ngược lại: in "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4."
    BẮT ValueError e: in "Lỗi: " + e        # không dừng chương trình
```

`check_in` kiểm tra theo thứ tự: dạng mã vé → mã trùng → nhóm → dạng ghế → ghế trùng. Chỉ khi tất cả hợp lệ mới `append` khách ở dạng chuẩn.
`board`: kiểm tra k (1..n) → lấy k khách đầu của `boarding_order` → xóa họ khỏi `passengers` (sửa tại chỗ bằng `passengers[:] = ...`).

## 3. Khóa so sánh ba tiêu chí

| Thứ tự ưu tiên | Tiêu chí | Chiều | Giá trị trong khóa |
|---|---|---|---|
| 1 | Nhóm | Hỗ trợ đặc biệt → SkyBoss → Thường | `group_rank(nhóm)`: 0, 1, 2 (tăng dần) |
| 2 | Hàng ghế | **Lớn trước** (cuối máy bay lên trước) | `-hàng` (tăng dần của số âm = giảm dần của hàng) |
| 3 | Chữ ghế | A → F | `chữ` (tăng dần) |

```python
def boarding_key(passenger):
    row, letter = parse_seat(passenger[2])
    return (group_rank(passenger[1]), -row, letter)
```

**Hàng giảm dần trong khi các tiêu chí khác tăng dần: làm thế nào?** Python so sánh tuple lần lượt từng phần tử, từ trái sang phải. Ta muốn *mọi* phần tử đều được so sánh "nhỏ trước", nên đổi dấu hàng: hàng 31 → `-31`, hàng 12 → `-12`. Vì `-31 < -12`, khách hàng 31 có khóa nhỏ hơn và đứng trước khách hàng 12. Nhóm và chữ ghế giữ nguyên nên vẫn tăng dần.

Ví dụ: `VJ1005 (Thường, 31A)` → `(2, -31, 'A')`; `VJ1003 (Thường, 31F)` → `(2, -31, 'F')`; `VJ1001 (Thường, 12C)` → `(2, -12, 'C')`. Xếp tăng dần: `31A`, `31F`, `12C` (đúng Bẫy 1).

## 4. Insertion sort: giải thuật, lưu đồ, chạy tay

### Giải thuật từng bước

1. `order ← bản chép từng khách của passengers` (không sửa danh sách gốc).
2. Với `i` từ `1` đến `n − 1`:
   1. `current ← order[i]`; `key ← boarding_key(current)`; `j ← i − 1`.
   2. Trong khi `j ≥ 0` và `boarding_key(order[j]) > key`: dời `order[j]` sang `order[j+1]`, `j ← j − 1`.
   3. `order[j+1] ← current` (chèn vào chỗ trống).
3. Trả `order`.

Điều kiện dời là `>` (không phải `≥`) nên hai khách có khóa bằng nhau giữ thứ tự check-in: thuật toán **ổn định**. Khi danh sách **gần như đã xếp** (khách check-in thêm vài người), mỗi phần tử chỉ dời ít bước, chi phí gần `O(n)`: đây là lý do chọn Insertion sort.

### Lưu đồ

```mermaid
flowchart TD
    A([Bắt đầu]) --> B["order ← bản chép passengers<br/>i ← 1"]
    B --> C{"i < n ?"}
    C -- Không --> Z([Trả order])
    C -- Có --> D["current ← order[i]<br/>key ← boarding_key(current)<br/>j ← i − 1"]
    D --> E{"j ≥ 0 và<br/>boarding_key(order[j]) > key ?"}
    E -- Có --> F["order[j+1] ← order[j]<br/>j ← j − 1"]
    F --> E
    E -- Không --> G["order[j+1] ← current<br/>i ← i + 1"]
    G --> C
```

### Chạy tay trên 6 khách mẫu

Khóa của từng khách (theo thứ tự check-in):

| Mã | Nhóm | Ghế | Khóa |
|---|---|---|---|
| VJ1001 | Thường | 12C | `(2, -12, 'C')` |
| VJ1002 | SkyBoss | 2A | `(1, -2, 'A')` |
| VJ1003 | Thường | 31F | `(2, -31, 'F')` |
| VJ1004 | Hỗ trợ đặc biệt | 18B | `(0, -18, 'B')` |
| VJ1005 | Thường | 31A | `(2, -31, 'A')` |
| VJ1006 | SkyBoss | 1C | `(1, -1, 'C')` |

Ban đầu: `[1001, 1002, 1003, 1004, 1005, 1006]` (viết tắt bỏ `VJ`).

| i | Khách chèn (khóa) | Các khách bị dời sang phải | Chèn vào vị trí | List sau bước |
|---|---|---|---|---|
| 1 | 1002 `(1,-2,A)` | 1001 | 0 | `1002, 1001, 1003, 1004, 1005, 1006` |
| 2 | 1003 `(2,-31,F)` | 1001 | 1 | `1002, 1003, 1001, 1004, 1005, 1006` |
| 3 | 1004 `(0,-18,B)` | 1001, 1003, 1002 | 0 | `1004, 1002, 1003, 1001, 1005, 1006` |
| 4 | 1005 `(2,-31,A)` | 1001, 1003 | 2 | `1004, 1002, 1005, 1003, 1001, 1006` |
| 5 | 1006 `(1,-1,C)` | 1001, 1003, 1005 | 2 | `1004, 1002, 1006, 1005, 1003, 1001` |

Ở bước `i = 4`, VJ1005 dừng sau VJ1002 vì `(1,-2,A) < (2,-31,A)` (nhóm SkyBoss đứng trước). Ở bước `i = 5`, VJ1006 dừng sau VJ1002 vì `(1,-2,A) < (1,-1,C)` (hàng 2 lớn hơn hàng 1 nên lên trước).

Kết quả: `VJ1004, VJ1002, VJ1006, VJ1005, VJ1003, VJ1001`, khớp màn hình mẫu. Danh sách `passengers` gốc vẫn là `1001..1006`.
