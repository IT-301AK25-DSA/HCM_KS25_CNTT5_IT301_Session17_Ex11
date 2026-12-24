# Phân tích và thiết kế: phân trang kết quả tìm chuyến

## 1. Input / Output

Mỗi chuyến là tuple `(mã, giờ khởi hành, giá, số ghế trống)` với kiểu lần lượt là `(str, str, int, int)`. Giờ có dạng `"HH:MM"` (luôn đủ 2 chữ số ở giờ và phút), giá tính theo nghìn đồng.

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `page_count(total, size)` | `total: int` (số chuyến, `total >= 0`); `size: int` (số chuyến mỗi trang, điều kiện tiên quyết `size >= 1`) | `int`: số trang cần thiết `= (total + size - 1) // size`. Ví dụ: `page_count(7, 3) = 3`; `page_count(0, 3) = 0`. Không dùng số thực. | Bản thân `page_count` không kiểm tra lỗi (điều kiện tiên quyết `size >= 1`, `total >= 0`). Trong `get_page`, `size` đã được kiểm tra `1 <= size <= 50` trước khi gọi nên không bao giờ chia cho 0. |
| `get_page(trips, criterion, page, size)` | `trips: list[tuple[str, str, int, int]]` (danh sách chuyến theo thứ tự mở bán, **không bị sửa**); `criterion: str` (tiêu chí xếp); `page: int` (số trang, đếm từ 1); `size: int` (kích thước trang) | `list[str]`: các dòng của trang `page`, từ 1 đến `size` dòng. Mỗi dòng dạng `"<stt>. <mã> <giờ> <giá> nghìn, <ghế> ghế"`, trong đó `stt` là số thứ tự **tính trên toàn bảng đã xếp** (bắt đầu từ 1). Các chuyến bằng khóa xếp giữ nguyên thứ tự mở bán do `sorted` ổn định. | (1) `size < 1` hoặc `size > 50` → `["Kích thước trang phải từ 1 đến 50"]`.<br>(2) `criterion` sau khi chuẩn hóa (`strip().lower()`) không nằm trong `KEYS` (`"giá tăng"`, `"giờ sớm"`, `"nhiều ghế trống"`) → `["Tiêu chí không hợp lệ: <tiêu chí đã chuẩn hóa>"]`.<br>(3) `trips` rỗng → `["Không có chuyến"]`.<br>(4) `page < 1` hoặc `page > page_count(len(trips), size)` → `["Trang <page> không tồn tại (có <k> trang)"]` với `k` là số trang thật.<br>(5) Hợp lệ nhưng trang cuối thiếu chuyến → chỉ trả các dòng hiện có, `stt` vẫn tính trên toàn bảng (ví dụ trang 3 chỉ có `"7. ..."`). |

Ghi chú: thông báo tiêu chí không hợp lệ dùng tiêu chí **đã chuẩn hóa**, nên `" RẺ "` cho `"Tiêu chí không hợp lệ: rẻ"`; tiêu chí hợp lệ viết hoa/thừa khoảng trắng hai đầu như `" Giá Tăng "` vẫn được nhận.

## 2. Công thức số trang và vị trí

### 2.1. Số trang

Với `total >= 0`, `size >= 1`:

```text
page_count(total, size) = ceil(total / size)
                        = (total + size - 1) // size
```

- Nếu `total = 0` thì `(0 + size - 1) // size = 0` (vì `size - 1 < size`), nên 0 chuyến có 0 trang.
- Nếu `total > 0`, viết `total = q * size + r` với `0 <= r < size`:
  - `r = 0` (chia hết): `(total + size - 1) // size = q`.
  - `r > 0`: `(total + size - 1) // size = q + 1`.
- Chỉ dùng phép cộng, trừ, chia nguyên `//` trên số nguyên, không dùng `math.ceil` hay số thực.

### 2.2. Vị trí đầu, vị trí cuối của trang `page`

Chỉ số trong list Python bắt đầu từ 0, còn số trang và số thứ tự hiển thị bắt đầu từ 1. Với trang `page` (1-based):

```text
start = (page - 1) * size                 # chỉ số 0-based của dòng đầu tiên trên trang
end   = min(page * size, total)           # chỉ số 0-based kết thúc (không lấy phần tử end)
```

- Số dòng trên trang: `end - start` (bằng `size` với các trang đầy đủ, nhỏ hơn `size` ở trang cuối).
- Số thứ tự hiển thị của dòng đầu tiên: `start + 1 = (page - 1) * size + 1`.
- Số thứ tự hiển thị của dòng cuối cùng: `end = min(page * size, total)`.
- Chỉ số `i` chạy trong `range(start, end)` và dòng được in với số thứ tự `i + 1`.

### 2.3. Kiểm chứng với 0, 1, 3, 4, 7 chuyến (kích thước trang `size = 3`)

| `total` | `page_count(total, 3)` | `page` | `start = (page-1)*3` | `end = min(page*3, total)` | Số dòng | Số thứ tự hiển thị |
|---:|---:|---:|---:|---:|---:|---|
| 0 | 0 | không có trang hợp lệ | — | — | 0 | — |
| 1 | 1 | 1 | 0 | `min(3, 1) = 1` | 1 | 1 |
| 3 | 1 | 1 | 0 | `min(3, 3) = 3` | 3 | 1–3 |
| 4 | 2 | 1 | 0 | `min(3, 4) = 3` | 3 | 1–3 |
| 4 | 2 | 2 | 3 | `min(6, 4) = 4` | 1 | 4 |
| 7 | 3 | 1 | 0 | `min(3, 7) = 3` | 3 | 1–3 |
| 7 | 3 | 2 | 3 | `min(6, 7) = 6` | 3 | 4–6 |
| 7 | 3 | 3 | 6 | `min(9, 7) = 7` | 1 | 7 |

Khớp với test `page_count`: `[page_count(t, 3) for t in (0, 1, 3, 4, 7)] == [0, 1, 1, 2, 3]`.

## 3. Giải thuật get_page và lưu đồ

### 3.1. Các bước (đúng thứ tự kiểm tra)

- **B1 — Kiểm tra kích thước trang:** nếu `size < 1` hoặc `size > 50` thì trả về `["Kích thước trang phải từ 1 đến 50"]` và kết thúc.
- **B2 — Chuẩn hóa tiêu chí:** `criterion_clean = normalize(criterion)` (`strip()` bỏ khoảng trắng hai đầu, `lower()` đổi sang chữ thường).
- **B3 — Kiểm tra tiêu chí:** nếu `criterion_clean not in KEYS` thì trả về `[f"Tiêu chí không hợp lệ: {criterion_clean}"]` và kết thúc.
- **B4 — Kiểm tra danh sách rỗng:** nếu `len(trips) == 0` thì trả về `["Không có chuyến"]` và kết thúc.
- **B5 — Sắp xếp:** `sorted_trips = sorted(trips, key=KEYS[criterion_clean])`. `sorted` tạo list mới (không sửa `trips`) và là thuật toán **ổn định**: các chuyến có cùng khóa giữ nguyên thứ tự mở bán.
- **B6 — Tính số trang:** `count_page = page_count(len(trips), size)` theo công thức chia nguyên ở mục 2.1.
- **B7 — Kiểm tra số trang:** nếu `page < 1` hoặc `page > count_page` thì trả về `[f"Trang {page} không tồn tại (có {count_page} trang)"]` và kết thúc.
- **B8 — Xác định khoảng chỉ số:** `start = (page - 1) * size`; `end = min(page * size, len(trips))`.
- **B9 — Tạo các dòng:** với mỗi `i` từ `start` đến `end - 1`, thêm vào `result` dòng `f"{i + 1}. {sorted_trips[i][0]} {sorted_trips[i][1]} {sorted_trips[i][2]} nghìn, {sorted_trips[i][3]} ghế"`. Trả về `result`.

Thứ tự kiểm tra là **kích thước → tiêu chí → danh sách rỗng → số trang**, nên khi nhiều lỗi cùng lúc thì thông báo của bước nhỏ hơn luôn thắng (ví dụ `get_page([], "rẻ", 1, 5)` báo tiêu chí chứ không báo danh sách rỗng; `get_page([], "giờ sớm", 2, 51)` báo kích thước chứ không báo danh sách rỗng).

### 3.2. Lưu đồ

```plaintext
                         Bắt đầu
                            |
                            v
             +------------------------------+
             | B1: size < 1 hoặc size > 50? |
             +------------------------------+
                   | Có                 | Không
                   v                    v
   Trả ["Kích thước trang       +----------------------------------+
   phải từ 1 đến 50"]          | B2: criterion_clean =            |
                   |            |     normalize(criterion)         |
                   |            +----------------------------------+
                   |                    |
                   |                    v
                   |       +-----------------------------------+
                   |       | B3: criterion_clean không thuộc   |
                   |       |     KEYS?                         |
                   |       +-----------------------------------+
                   |          | Có                    | Không
                   |          v                       v
                   |  Trả ["Tiêu chí không     +----------------------+
                   |  hợp lệ: ..."]            | B4: len(trips) == 0? |
                   |          |                +----------------------+
                   |          |                   | Có          | Không
                   |          |                   v             v
                   |          |        Trả ["Không có    +---------------------------+
                   |          |        chuyến"]        | B5: sorted_trips = sorted( |
                   |          |             |         | trips, key=KEYS[...])      |
                   |          |             |         +---------------------------+
                   |          |             |                    |
                   |          |             |                    v
                   |          |             |         +---------------------------+
                   |          |             |         | B6: count_page =           |
                   |          |             |         | page_count(len(trips),     |
                   |          |             |         | size)                      |
                   |          |             |         +---------------------------+
                   |          |             |                    |
                   |          |             |                    v
                   |          |             |     +---------------------------------+
                   |          |             |     | B7: page < 1 hoặc page >        |
                   |          |             |     |     count_page?                 |
                   |          |             |     +---------------------------------+
                   |          |             |        | Có                  | Không
                   |          |             |        v                     v
                   |          |             |  Trả ["Trang ...       +--------------------------+
                   |          |             |  không tồn tại          | B8: start = (page - 1)*  |
                   |          |             |  (có ... trang)"]       | size; end = min(page *   |
                   |          |             |        |                | size, len(trips))        |
                   |          |             |        |                +--------------------------+
                   |          |             |        |                             |
                   |          |             |        |                             v
                   |          |             |        |                +--------------------------+
                   |          |             |        |                | B9: i = start..end-1:    |
                   |          |             |        |                | thêm "<i+1>. ... nghìn,  |
                   |          |             |        |                | ... ghế" vào result      |
                   |          |             |        |                +--------------------------+
                   |          |             |        |                             |
                   +----------+-------------+--------+-----------------------------+
                                                            |
                                                            v
                                                    Trả về result / Kết thúc
```

(Các nhánh "Có" ở B1, B3, B4, B7 đều trả về ngay list một dòng thông báo rồi kết thúc; nhánh "Không" đi tiếp xuống bước sau.)

## 4. Vì sao cần cách xếp ổn định

Khi khách đổi trang, ứng dụng **gọi lại** `get_page` trên toàn bộ list chuyến, tức là sắp xếp lại từ đầu rồi cắt theo chỉ số `[start, end)`. Vì vậy thứ tự của các chuyến **bằng khóa** phải giống hệt nhau ở mọi lần gọi; nếu không, chỉ số của chúng sẽ đổi giữa các lần gọi.

- `sorted` của Python là sắp xếp **ổn định**: các phần tử có `key` bằng nhau giữ nguyên thứ tự xuất hiện trong list đầu vào (thứ tự mở bán từ máy chủ). Do đó hai lần gọi liên tiếp trên cùng list luôn cho cùng một thứ tự, kể cả trong nhóm bằng giá/giờ/số ghế.
- Thuật toán sắp xếp **không ổn định** (ví dụ heapsort, hoặc quicksort tùy cài đặt) chỉ đảm bảo thứ tự theo khóa mà **không** đảm bảo giữ thứ tự tương đối của các phần tử bằng khóa. Các phần tử bằng nhau có thể bị đảo chỗ, và thứ tự đó có thể khác nhau giữa các lần gọi (do trạng thái list, cách chọn pivot/đệ quy hoặc dữ liệu thay đổi nhẹ). Khi đó cùng một chuyến có thể rơi vào chỉ số khác nhau ở hai lần gọi.

### Ví dụ ba chuyến cùng giá, trang 2 chuyến

Ba chuyến theo thứ tự mở bán: `FT101` (05:30, 250), `FT103` (09:15, 250), `FT112` (22:00, 250). Xếp theo `"giá tăng"`, `size = 2`, tổng 3 chuyến nên có 2 trang:

- **Sắp xếp ổn định:** mọi lần gọi đều cho `[FT101, FT103, FT112]`.
  - Trang 1 (`start = 0`, `end = 2`): `1. FT101 ...`, `2. FT103 ...`
  - Trang 2 (`start = 2`, `end = 3`): `3. FT112 ...`
  - Ghép hai trang: mỗi chuyến xuất hiện **đúng một lần**, theo thứ tự mở bán trong nhóm cùng giá.
- **Sắp xếp không ổn định (giả sử):**
  - Lần gọi trang 1 cho `[FT101, FT103, FT112]` → trang 1 lấy chỉ số 0, 1: `FT101`, `FT103`.
  - Lần gọi trang 2 (cùng list, nhưng thuật toán xếp lại các phần tử bằng giá theo cách khác) cho `[FT103, FT112, FT101]` → trang 2 lấy chỉ số 2: `FT101`.
  - Kết quả: `FT101` hiện ở **cả trang 1 và trang 2**, còn `FT112` **không xuất hiện ở trang nào**. Đây chính là lỗi "một chuyến hai lần, một chuyến biến mất".

Vì vậy chỉ cần dùng `sorted` ổn định là đủ để các nhóm bằng khóa luôn giữ thứ tự mở bán mà không cần thêm khóa phụ.

## 5. Bộ dữ liệu thử

Bộ dữ liệu chuẩn dùng trong các test (thứ tự mở bán ban đầu):

```python
TRIPS = [("FT105", "13:00", 290, 5), ("FT101", "05:30", 250, 12), ("FT108", "06:30", 290, 12),
         ("FT103", "09:15", 250, 0), ("FT102", "07:00", 310, 20), ("FT110", "10:00", 275, 12),
         ("FT112", "22:00", 250, 8)]
```

Cột "Kết quả mong đợi" được tính tay từ `TRIPS`/công thức trước khi chạy; cột "Kết quả chạy thật" là kết quả in nguyên văn từ Python.

| # | Bẫy | Đầu vào | Kết quả mong đợi (tính tay) | Kết quả chạy thật |
|---:|---|---|---|---|
| 1 | Công thức số trang | `[page_count(t, 3) for t in (0, 1, 3, 4, 7)]` | `[0, 1, 1, 2, 3]` (0 chuyến → 0 trang; 7 chuyến → 3 trang) | `[0, 1, 1, 2, 3]` |
| 2 | Bẫy 1 (ổn định khi bằng giá) | `get_page(TRIPS, "giá tăng", 1, 3)` | 3 dòng: `1. FT101 05:30 250 nghìn, 12 ghế`<br>`2. FT103 09:15 250 nghìn, 0 ghế`<br>`3. FT112 22:00 250 nghìn, 8 ghế` (ba chuyến 250 nghìn giữ thứ tự mở bán FT101, FT103, FT112) | `['1. FT101 05:30 250 nghìn, 12 ghế', '2. FT103 09:15 250 nghìn, 0 ghế', '3. FT112 22:00 250 nghìn, 8 ghế']` |
| 3 | Bẫy 1 (nhóm bằng giá ở giữa bảng) | `get_page(TRIPS, "giá tăng", 2, 3)` | 3 dòng: `4. FT110 10:00 275 nghìn, 12 ghế`<br>`5. FT105 13:00 290 nghìn, 5 ghế`<br>`6. FT108 06:30 290 nghìn, 12 ghế` (FT105 đứng trước FT108 vì cùng 290 nghìn và có thứ tự mở bán nhỏ hơn) | `['4. FT110 10:00 275 nghìn, 12 ghế', '5. FT105 13:00 290 nghìn, 5 ghế', '6. FT108 06:30 290 nghìn, 12 ghế']` |
| 4 | Bẫy 2 (trang cuối thiếu) | `get_page(TRIPS, "giá tăng", 3, 3)` | 1 dòng duy nhất: `7. FT102 07:00 310 nghìn, 20 ghế` (số thứ tự tính trên toàn bảng là 7) | `['7. FT102 07:00 310 nghìn, 20 ghế']` |
| 5 | Bẫy 3 (trang 0) | `get_page(TRIPS, "giá tăng", 0, 3)` | `['Trang 0 không tồn tại (có 3 trang)']` | `['Trang 0 không tồn tại (có 3 trang)']` |
| 6 | Bẫy 3 (trang 4 > 3 trang) | `get_page(TRIPS, "giá tăng", 4, 3)` | `['Trang 4 không tồn tại (có 3 trang)']` | `['Trang 4 không tồn tại (có 3 trang)']` |
| 7 | Bẫy 3 (trang âm) | `get_page(TRIPS, "giá tăng", -1, 3)` | `['Trang -1 không tồn tại (có 3 trang)']` | `['Trang -1 không tồn tại (có 3 trang)']` |
| 8 | Bẫy 4 (list rỗng + tiêu chí sai) | `get_page([], "rẻ", 1, 5)` | `['Tiêu chí không hợp lệ: rẻ']` (kiểm tra tiêu chí trước khi kiểm tra list rỗng) | `['Tiêu chí không hợp lệ: rẻ']` |
| 9 | Bẫy 4 (list rỗng + kích thước sai) | `get_page([], "giờ sớm", 2, 51)` | `['Kích thước trang phải từ 1 đến 50']` (kiểm tra kích thước trước tiên) | `['Kích thước trang phải từ 1 đến 50']` |
| 10 | Bẫy 4 (tiêu chí sai + kích thước sai) | `get_page(TRIPS, "rẻ", 9, 0)` | `['Kích thước trang phải từ 1 đến 50']` (kích thước được kiểm tra trước tiêu chí) | `['Kích thước trang phải từ 1 đến 50']` |
| 11 | Bẫy 4 (list rỗng, tiêu chí + kích thước hợp lệ) | `get_page([], "giờ sớm", 1, 5)` | `['Không có chuyến']` | `['Không có chuyến']` |
| 12 | Bẫy 4 (chuẩn hóa tiêu chí) | `get_page(TRIPS, " Nhiều ghế trống ", 1, 4)` | 4 dòng: `1. FT102 07:00 310 nghìn, 20 ghế`<br>`2. FT101 05:30 250 nghìn, 12 ghế`<br>`3. FT108 06:30 290 nghìn, 12 ghế`<br>`4. FT110 10:00 275 nghìn, 12 ghế` (chấp nhận chữ hoa và khoảng trắng hai đầu; ba chuyến 12 ghế giữ thứ tự mở bán FT101, FT108, FT110) | `['1. FT102 07:00 310 nghìn, 20 ghế', '2. FT101 05:30 250 nghìn, 12 ghế', '3. FT108 06:30 290 nghìn, 12 ghế', '4. FT110 10:00 275 nghìn, 12 ghế']` |
| 13 | Bẫy 5 (không sửa dữ liệu, ghép trang đủ chuyến) | Test `test_ghep_moi_trang_du_moi_chuyen_va_khong_sua_dau_vao`: 41 chuyến sinh ngẫu nhiên `Random(17)`, đọc 7 trang × 6 chuyến theo `"giá tăng"` | Ghép 7 trang được đúng 41 mã, không trùng, không thiếu; thứ tự bằng thứ tự sắp xếp ổn định theo giá; `data` giữ nguyên thứ tự ban đầu sau mọi lời gọi | PASS: `seen == [t[0] for t in sorted(copy, key=lambda t: t[2])]` và `data == copy` đều đúng |
| 14 | Bẫy 5 (10.000 chuyến, 100 trang × 50) | Test `test_10000_chuyen_100_trang`: 10.000 chuyến, đọc liên tiếp trang 1..100 với `"giờ sớm"`, `size = 50` | Mỗi trang 50 dòng (100 trang hợp lệ vì `page_count(10000, 50) = 200`), tổng thời gian đọc < 3 giây | PASS, đo được **0,1956 giây** (< 3 giây) |

### Kết quả kiểm tra tổng thể

- `python -m pytest -q`: **6 passed** (cả 6 test có sẵn đều xanh, gồm số trang, ba trang giá tăng, nhiều ghế trống ổn định, thứ tự thông báo, ghép trang/không sửa dữ liệu, hiệu năng 10.000 chuyến).
- `python phan_trang.py`: in ra đúng 6 dòng kịch bản chạy thử trong `README.md` (3 trang giá tăng, trang nhiều ghế trống, thông báo trang 4/kích thước, thông báo danh sách rỗng/tiêu chí "rẻ nhất").
- Kiểm tra bổ sung: gọi các trang 1, 2, 3 trên `TRIPS` không làm đổi `TRIPS`; các thông báo lỗi đúng nguyên văn; kích thước `50` là hợp lệ, `0` và `51` bị từ chối.

## 6. Độ phức tạp

Gọi `n = len(trips)`, `s = size` (với ràng buộc hợp lệ `1 <= s <= 50`, `s <= n` khi có kết quả), và `p` là số trang khách đọc liên tiếp. Bỏ qua hằng số của việc chuẩn hóa chuỗi tiêu chí (độ dài rất nhỏ).

### 6.1. Một lần gọi `get_page`

- **Thời gian:**
  - Kiểm tra kích thước, chuẩn hóa và tra tiêu chí, kiểm tra rỗng, tính số trang, kiểm tra `page`: `O(1)` (với chuỗi tiêu chí coi như độ dài hằng).
  - `sorted(trips, key=...)`: gọi hàm `key` cho `n` chuyến (`O(n)`) rồi sắp xếp `n` khóa: `O(n log n)`.
  - Tạo các dòng của trang: tối đa `s` dòng, mỗi dòng độ dài không đổi → `O(s)`.
  - **Tổng:** `O(n log n + s)`. Vì `s <= 50` và thường `s <= n`, thành phần chi phối là `O(n log n)`; chỉ khi `n` rất nhỏ thì `O(s)` mới đáng kể.
- **Không gian (bộ nhớ phụ):**
  - `sorted` tạo list mới `n` phần tử và bộ nhớ tạm của Timsort: `O(n)`.
  - `result` chứa tối đa `s` chuỗi: `O(s)`.
  - **Tổng:** `O(n + s)`, thường viết `O(n)`.
- Không sửa `trips`, nên dữ liệu gốc an toàn cho các lần gọi sau.

### 6.2. Khi khách đọc liền `p` trang

Do mỗi lần đổi trang ứng dụng gọi lại `get_page` trên toàn bộ list nên **sắp xếp lại từ đầu `p` lần**:

- **Thời gian:** `p × O(n log n + s) = O(p·(n log n + s))`. Với `s <= 50` có thể coi là `O(p·n log n)`.
- **Không gian:** nếu xử lý và trả từng trang một thì bộ nhớ phụ tại mỗi thời điểm vẫn là `O(n + s)`; nếu giữ toàn bộ `p` trang trong bộ nhớ thì thêm `O(p·s)` cho đầu ra.
- Ví dụ với `n = 10.000`, `s = 50`, `p = 100`: thực hiện 100 lần sắp xếp 10.000 phần tử; đo thực tế khoảng `0,196 giây` (vẫn dưới ngưỡng 3 giây, nhưng chi phí tăng tuyến tính theo `p`).

### 6.3. Ý tưởng giảm chi phí (chỉ nêu ý tưởng, không cài đặt thêm)

- **Sắp xếp một lần, dùng cho nhiều trang:** khi có yêu cầu tìm chuyến, sắp xếp toàn bộ list theo tiêu chí một lần rồi lưu list đã sắp xếp (cache) theo khóa `(tiêu chí, phiên bản dữ liệu)`. Mỗi trang chỉ cần cắt `sorted_trips[start:end]`: `O(s)` mỗi trang, tổng `p` trang còn `O(n log n + p·s)` thay vì `O(p·n log n)`. Khi danh sách chuyến thay đổi thì xóa cache.
- **Giữ vị trí đọc (con trỏ) ở phía ứng dụng/máy chủ:** khách đọc tuần tự trang 1, 2, 3… thì tận dụng list đã sắp xếp sẵn và chỉ tăng chỉ số, không gọi lại sắp xếp cho từng trang.
- **Chỉ lấy phần đầu nếu khách chỉ xem vài trang đầu:** dùng chọn một phần (ví dụ `heapq.nsmallest` với `k = page * size`) để tìm `k` chuyến nhỏ nhất theo khóa trong `O(n log k)` (hoặc `O(n + k log k)`), tránh sắp xếp toàn bộ khi `k << n`.
- **Phân trang phía máy chủ có chốt phiên (cursor/state):** trả về danh sách đã sắp xếp kèm con trỏ trang, tránh mỗi lần đổi trang phải truyền và sắp xếp lại toàn bộ.
- **Giảm chi phí tạo khóa:** `sorted` với tham số `key` đã tính khóa một lần cho mỗi chuyến (trang trí – sắp xếp – bỏ trang trí), tốt hơn việc gọi `key` lặp lại trong bộ so sánh; có thể dùng thêm cấu trúc dữ liệu chỉ mục nếu dữ liệu rất lớn và ít thay đổi.
