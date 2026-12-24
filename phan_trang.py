"""Phân trang kết quả tìm chuyến của FUTA."""
KEYS = {"giá tăng": lambda t: t[2], "giờ sớm": lambda t: t[1], "nhiều ghế trống": lambda t: -t[3]}


def normalize(text):
    """Có sẵn. Bỏ khoảng trắng hai đầu, đổi sang chữ thường."""
    return text.strip().lower()


def page_count(total, size):
    """Số trang cần để hiện total chuyến, mỗi trang size chuyến (total = 0 thì 0 trang)."""
    # Số trang = ceil(total / size) = (total + size - 1) // size, dùng chia nguyên nên không cần số thực.
    return (total + size - 1) // size


def get_page(trips, criterion, page, size):
    """List dòng "k. FT101 05:30 250 nghìn, 12 ghế" của trang page (đếm từ 1), hoặc list một dòng thông báo."""
    result = []
    if size < 1 or size > 50:
        return ["Kích thước trang phải từ 1 đến 50"]

    criterion_clean = normalize(criterion)

    if criterion_clean not in KEYS:
        return [f"Tiêu chí không hợp lệ: {criterion_clean}"]

    if len(trips) == 0:
        return ["Không có chuyến"]

    sorted_trips = sorted(trips, key=KEYS[criterion_clean])

    count_page = page_count(len(trips), size)

    if not 1 <= page <= count_page:
        return [f"Trang {page} không tồn tại (có {count_page} trang)"]

    # Trang page (đếm từ 1) bắt đầu ở chỉ số 0-based (page - 1) * size
    # và kết thúc (không tính) ở min(page * size, số chuyến).
    start = (page - 1) * size
    end = min(page * size, len(trips))

    for i in range(start, end):
        result.append(f"{i + 1}. {sorted_trips[i][0]} {sorted_trips[i][1]} {sorted_trips[i][2]} nghìn, {sorted_trips[i][3]} ghế")

    return result


if __name__ == "__main__":
    trips = [("FT105", "13:00", 290, 5), ("FT101", "05:30", 250, 12), ("FT108", "06:30", 290, 12),
             ("FT103", "09:15", 250, 0), ("FT102", "07:00", 310, 20), ("FT110", "10:00", 275, 12),
             ("FT112", "22:00", 250, 8)]
    for page in (1, 2, 3):
        print("Trang", page, "|", " | ".join(get_page(trips, "Giá tăng", page, 3)))
    print(" | ".join(get_page(trips, "nhiều ghế trống", 1, 4)))
    print(get_page(trips, "giá tăng", 4, 3), get_page(trips, "giá tăng", 1, 0))
    print(get_page([], "giờ sớm", 1, 5), get_page(trips, "rẻ nhất", 1, 5))
