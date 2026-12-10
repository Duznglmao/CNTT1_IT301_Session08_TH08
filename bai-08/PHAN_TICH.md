# Phân tích và thiết kế: quầy thu ngân Co.opmart

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem hai quầy | — | `Quầy 1: 101 -> 104 -> 105 -> 109 -> None` và `Quầy 2: 103 -> 106 -> 107 -> 108 -> 110 -> None` | Quầy rỗng in `None` |
| 2. Khách vào quầy — `join(store, lane_text)` | `lane_text` chuỗi "1" hoặc "2" | `Khách số <số> vào quầy <k>.`, trả về số vừa cấp | Khác 1/2 (kể cả rỗng, chữ) → `Lỗi: Quầy phải là 1 hoặc 2` |
| 3. Đóng quầy 2 — `merge_v1` / `merge_v2` | Chọn giải pháp trong menu phụ: 1 hoặc 2 | `Đã chuyển <k> khách sang quầy 1.`, quầy 2 thành rỗng | Lựa chọn khác → `Lựa chọn không hợp lệ.` và về menu chính |
| 4. Phục vụ khách — `serve(store, lane_text)` | `lane_text` chuỗi "1" hoặc "2" | `Quầy <k> phục vụ khách số <số>.` (lấy khách đầu hàng) | Quầy trống → `Lỗi: Quầy <k> không có khách`; khác 1/2 → `Lỗi: Quầy phải là 1 hoặc 2` |
| 5. Đo so sánh | — | Dòng tiêu đề `n \| giải pháp 1 (ms) \| giải pháp 2 (ms)` rồi từng dòng `n \| ms \| ms` (n = 500, 1.000, 2.000) | — |
| 6. Thoát | — | `Co.opmart cảm ơn quý khách!` | Menu chính nhập khác 1–6 → `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.` |

## 2. Luồng chương trình

1. `store = make_store()` — quầy 1: 101, 104, 105, 109; quầy 2: 103, 106, 107, 108, 110; số kế tiếp 111.
2. Lặp: in menu chính, đọc **một** dòng lựa chọn, `match`:
   - `"1"`: in hai dòng `Quầy 1: ...` / `Quầy 2: ...` bằng `to_text()`.
   - `"2"`: đọc quầy, gọi `join`; `ValueError` → `Lỗi: ...`; hợp lệ → `Khách số <số> vào quầy <k>.`
   - `"3"`: in menu phụ 1/2, đọc **một** dòng; gọi `merge_v1` hoặc `merge_v2` rồi in `Đã chuyển <k> khách sang quầy 1.`; khác → `Lựa chọn không hợp lệ.`, về menu chính.
   - `"4"`: đọc quầy, gọi `serve`; lỗi in `Lỗi: ...`; hợp lệ in `Quầy <k> phục vụ khách số <số>.`
   - `"5"`: in tiêu đề, đo `benchmark((500, 1000, 2000))`, in từng dòng.
   - `"6"`: in lời cảm ơn, `return`.
3. Mọi thao tác sai chỉ in `Lỗi: ...`, không dừng chương trình.

## 3. Hai giải pháp

### Giải pháp 1

Ý tưởng: quầy 2 đã có khách theo số tăng dần; lấy lần lượt từng node đầu của quầy 2, đi từ `head` quầy 1 để tìm vị trí chèn rồi nối node vào. Mỗi khách quầy 2 phải đi lại từ đầu quầy 1 nên chậm khi hai quầy đông; đổi lại mã ngắn và dễ hình dung như thao tác "chèn một khách vào hàng".

Sơ đồ con trỏ trên dữ liệu mẫu (quầy 1: 101 -> 104 -> 105 -> 109, quầy 2: 103 -> 106 -> 107 -> 108 -> 110):

```text
chèn 103: 101 -> [103] -> 104 -> 105 -> 109
chèn 106: 101 -> 103 -> 104 -> 105 -> [106] -> 109
chèn 107: 101 -> 103 -> 104 -> 105 -> 106 -> [107] -> 109
chèn 108: 101 -> 103 -> 104 -> 105 -> 106 -> 107 -> [108] -> 109
chèn 110: ... -> 108 -> 109 -> [110]   (tail đổi sang 110)
```

Mã giả:

```text
merge_v1(a, b)
    moved = 0; node = b.head
    khi node khac None:
        nxt = node.next
        neu a.head is None: node.next = None; a.head = a.tail = node
        neu node.value < a.head.value: node.next = a.head; a.head = node
        khong thi: prev = a.head
                  khi prev.next khac None va prev.next.value < node.value: prev = prev.next
                  node.next = prev.next; prev.next = node
                  neu node.next is None: a.tail = node
        moved += 1; node = nxt
    b.head = None; b.tail = None
    tra ve moved
```

Với m khách quầy 2, khách thứ k phải đi qua k node quầy 1 trước khi chèn → tổng số bước ≈ m(m+1)/2, tức O(n·m).

### Giải pháp 2

Ý tưởng: gộp kiểu merge sort — hai con trỏ chạy song song, `curr` trên quầy 1, `node` trên quầy 2; mỗi bước nối node có số nhỏ hơn, con trỏ chỉ tiến một chiều nên mỗi node bị đi qua đúng một lần. Không cần đi lại từ đầu, tổng số bước đúng bằng số khách hai quầy.

Sơ đồ con trỏ trên dữ liệu mẫu:

```text
a:  101 -> 104 -> 105 -> 109        b:  103 -> 106 -> 107 -> 108 -> 110
     ^curr                               ^node

node 103 < 104: nối 103 trước 104;  curr 101, node 106
node 106 > 105: curr nhảy tới 105;  nối 106 sau 105;  node 107
...

kết quả: 101 -> 103 -> 104 -> 105 -> 106 -> 107 -> 108 -> 109 -> 110
```

Mã giả:

```text
merge_v2(a, b)
    moved = 0; old_tail = a.tail; prev = None; curr = a.head; node = b.head
    khi node khac None:
        nxt = node.next
        khi curr khac None va curr.value < node.value: prev = curr; curr = curr.next
        neu prev is None: node.next = a.head; a.head = node
        khong thi: node.next = curr; prev.next = node
        prev = node; moved += 1; node = nxt
    neu curr is None: a.tail = prev
    khong thi: a.tail = old_tail
    b.head = None; b.tail = None
    tra ve moved
```

Với n khách quầy 1 và m khách quầy 2, mỗi con trỏ đi một chiều đúng một lần → n + m bước, O(n + m).

## 4. So sánh

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Tốc độ (Big-O, số đo) | O(n·m) — mỗi khách quầy 2 đi lại từ head quầy 1; đo n = 500 / 1.000 / 2.000: **10,6 / 42,9 / 174,9 ms**, gấp đôi n thì chậm ×4 | O(n + m) — mỗi node đi qua một lần; đo cùng bộ: **0,06 / 0,11 / 0,23 ms**, gấp đôi n tăng ×2; hai quầy 100.000 khách hết **21 ms** |
| Bộ nhớ phụ | O(1) — vài con trỏ `node`, `nxt`, `prev` | O(1) — vài con trỏ `node`, `curr`, `prev`, `old_tail` |
| Độ dễ đọc | Dễ hình dung: "chèn từng khách vào đúng chỗ" | Cần hiểu hai con trỏ chạy song song kiểu trộn hai dãy đã sắp |
| Dễ bảo trì | Ít nhánh hơn nhưng vẫn phải tự xử lý ba trường hợp đầu/giữa/cuối và cập nhật `tail` | Một vòng lặp thống nhất, xử lý được quầy rỗng tự nhiên; nhánh `tail` lúc kết thúc phải tính kỹ |
| Phù hợp ngày đông khách | Kém: 2.000 khách mỗi quầy đã 175 ms | Rất tốt: 100.000 khách mỗi quầy chỉ 21 ms, dư sức trong 1 giây |

Phiên bản Python, máy đo: Python 3.14.10, laptop i5-13420H (Intel UHD), Linux.

| n | Giải pháp 1 (ms) | Giải pháp 2 (ms) |
|---|---|---|
| 500 | 10,6 | 0,06 |
| 1.000 | 42,9 | 0,11 |
| 2.000 | 174,9 | 0,23 |

Lựa chọn và lý do: chọn **giải pháp 2** cho chức năng đóng quầy. Bảng so sánh cho thấy hai cách cùng đúng, cùng O(1) bộ nhớ phụ và cùng giữ node, nhưng với dữ liệu mẫu (hai quầy xen kẽ số chẵn – lẻ) giải pháp 2 nhanh hơn khoảng 100–800 lần ở 500–2.000 khách vì mỗi khách quầy 2 mà giải pháp 1 phải dò lại từ đầu quầy 1 còn giải pháp 2 chỉ bị đi qua đúng một lần. Yêu cầu bẫy 4 (hai quầy 100.000 khách trong 1 giây) chỉ giải pháp 2 đáp ứng: đo được 21 ms.
