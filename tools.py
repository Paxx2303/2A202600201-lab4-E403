from langchain_core.tools import tool

FLIGHTS_DB = {
    ("Hà Nội", "Đà Nẵng"): [
        {"airline": "Vietnam Airlines", "departure": "06:00", "arrival": "07:20", "price": 1_450_000, "class": "economy"},
        {"airline": "Vietnam Airlines", "departure": "14:00", "arrival": "15:20", "price": 2_800_000, "class": "business"},
        {"airline": "VietJet Air",      "departure": "08:30", "arrival": "09:50", "price":   890_000, "class": "economy"},
        {"airline": "Bamboo Airways",   "departure": "11:00", "arrival": "12:20", "price": 1_200_000, "class": "economy"},
    ],
    ("Hà Nội", "Phú Quốc"): [
        {"airline": "Vietnam Airlines", "departure": "07:00", "arrival": "09:15", "price": 2_100_000, "class": "economy"},
        {"airline": "VietJet Air",      "departure": "10:00", "arrival": "12:15", "price": 1_350_000, "class": "economy"},
        {"airline": "VietJet Air",      "departure": "16:00", "arrival": "18:15", "price": 1_100_000, "class": "economy"},
    ],
    ("Hà Nội", "Hồ Chí Minh"): [
        {"airline": "Vietnam Airlines", "departure": "06:00", "arrival": "08:10", "price": 1_600_000, "class": "economy"},
        {"airline": "VietJet Air",      "departure": "07:30", "arrival": "09:40", "price":   950_000, "class": "economy"},
        {"airline": "Bamboo Airways",   "departure": "12:00", "arrival": "14:10", "price": 1_300_000, "class": "economy"},
        {"airline": "Vietnam Airlines", "departure": "18:00", "arrival": "20:10", "price": 3_200_000, "class": "business"},
    ],
    ("Hồ Chí Minh", "Đà Nẵng"): [
        {"airline": "Vietnam Airlines", "departure": "09:00", "arrival": "10:20", "price": 1_300_000, "class": "economy"},
        {"airline": "VietJet Air",      "departure": "13:00", "arrival": "14:20", "price":   780_000, "class": "economy"},
    ],
    ("Hồ Chí Minh", "Phú Quốc"): [
        {"airline": "Vietnam Airlines", "departure": "08:00", "arrival": "09:00", "price": 1_100_000, "class": "economy"},
        {"airline": "VietJet Air",      "departure": "15:00", "arrival": "16:00", "price":   650_000, "class": "economy"},
    ],
}

HOTELS_DB = {
    "Đà Nẵng": [
        {"name": "Mường Thanh Luxury",  "stars": 5, "price_per_night": 1_800_000, "area": "Mỹ Khê",    "rating": 4.5},
        {"name": "Sala Danang Beach",   "stars": 4, "price_per_night": 1_200_000, "area": "Mỹ Khê",    "rating": 4.3},
        {"name": "Fivitel Danang",      "stars": 3, "price_per_night":   650_000, "area": "Sơn Trà",   "rating": 4.1},
        {"name": "Memory Hostel",       "stars": 2, "price_per_night":   250_000, "area": "Hải Châu",  "rating": 4.6},
        {"name": "Christina's Homestay","stars": 2, "price_per_night":   350_000, "area": "An Thượng", "rating": 4.7},
    ],
    "Phú Quốc": [
        {"name": "Vinpearl Resort",  "stars": 5, "price_per_night": 3_500_000, "area": "Bãi Dài",    "rating": 4.4},
        {"name": "Sol by Meliá",     "stars": 4, "price_per_night": 1_500_000, "area": "Bãi Trường", "rating": 4.2},
        {"name": "Lahana Resort",    "stars": 3, "price_per_night":   800_000, "area": "Dương Đông", "rating": 4.0},
        {"name": "9Station Hostel",  "stars": 2, "price_per_night":   200_000, "area": "Dương Đông", "rating": 4.5},
    ],
    "Hồ Chí Minh": [
        {"name": "Rex Hotel",          "stars": 5, "price_per_night": 2_800_000, "area": "Quận 1", "rating": 4.3},
        {"name": "Liberty Central",    "stars": 4, "price_per_night": 1_400_000, "area": "Quận 1", "rating": 4.1},
        {"name": "Cochin Zen Hotel",   "stars": 3, "price_per_night":   550_000, "area": "Quận 3", "rating": 4.4},
        {"name": "The Common Room",    "stars": 2, "price_per_night":   180_000, "area": "Quận 1", "rating": 4.6},
    ],
}

# ---------------------------------------------------------------------------
# HELPER
# ---------------------------------------------------------------------------

def _fmt_price(amount: int) -> str:
    """1450000 → '1.450.000đ'"""
    return f"{amount:,}đ".replace(",", ".")


def _expenses_hint(label: str, price: int) -> str:
    """Tạo chuỗi expenses sẵn để dùng với calculate_budget."""
    return f"{label.lower().replace(' ', '_')}:{price}"


# ---------------------------------------------------------------------------
# TOOL 1 — search_flights
# Đầu ra: danh sách chuyến bay + gợi ý expenses string cho calculate_budget
# ---------------------------------------------------------------------------
@tool
def search_flights(origin: str, destination: str) -> str:
    """
    Tìm kiếm các chuyến bay giữa hai thành phố.
    Tham số:
    - origin: thành phố khởi hành (VD: 'Hà Nội')
    - destination: thành phố đến (VD: 'Đà Nẵng')
    """
    try:
        if not origin or not destination:
            return "❌ Lỗi: Vui lòng cung cấp đầy đủ cả điểm khởi hành và điểm đến."

        flights = FLIGHTS_DB.get((origin, destination))

        if flights is None:
            # Kiểm tra chiều ngược để thông báo rõ ràng, không swap
            reversed_flights = FLIGHTS_DB.get((destination, origin))
            if reversed_flights:
                return (
                    f"❌ Không tìm thấy chuyến bay từ {origin} → {destination}.\n"
                    f"💡 Gợi ý: Hệ thống có chuyến bay chiều ngược "
                    f"({destination} → {origin}). "
                    f"Bạn có muốn tìm chiều đó không?"
                )
            return f"❌ Không tìm thấy chuyến bay nào kết nối giữa {origin} và {destination} trong hệ thống."

        lines = [f"✈️  Chuyến bay từ {origin} → {destination}:\n"]

        for i, f in enumerate(flights, 1):
            class_label   = "Thương gia" if f["class"] == "business" else "Phổ thông"
            expenses_hint = _expenses_hint(f"vé_{f['airline'].replace(' ', '_')}", f["price"])

            lines.append(
                f"  [{i}] {f['airline']}\n"
                f"      🕐 {f['departure']} → {f['arrival']}   💺 {class_label}\n"
                f"      💰 Giá: {_fmt_price(f['price'])}\n"
                f"      📋 expenses string: \"{expenses_hint}\"\n"
            )

        return "\n".join(lines)

    except Exception as e:
        return f"❌ Đã xảy ra lỗi hệ thống khi tìm chuyến bay: {str(e)}"


# ---------------------------------------------------------------------------
# TOOL 2 — calculate_budget
# Đầu vào: tổng ngân sách + expenses từ search_flights (và các khoản khác)
# Đầu ra: số tiền còn lại + gợi ý ngưỡng giá cho search_hotels
# ---------------------------------------------------------------------------

@tool
def calculate_budget(total_budget: int, expenses: str) -> str:
    """
    Tính ngân sách còn lại sau khi trừ các khoản chi phí.

    Tham số:
    - total_budget : tổng ngân sách (VNĐ)
    - expenses     : 'tên_khoản:số_tiền,tên_khoản:số_tiền,...'
                     (expenses string lấy thẳng từ kết quả search_flights)

    Trả về:
    - Bảng chi tiết từng khoản
    - Số tiền còn lại
    - Nếu dương → gợi ý ngưỡng max_price_per_night cho search_hotels
                  (giả sử chuyến đi 3 đêm)
    - Nếu âm    → cảnh báo vượt ngân sách
    """
    DEFAULT_NIGHTS = 3  # giả định số đêm khi chia budget khách sạn

    # --- Parse ---
    parsed: dict[str, int] = {}
    try:
        for item in expenses.split(","):
            item = item.strip()
            if not item:
                continue
            parts = item.split(":")
            if len(parts) != 2:
                raise ValueError(f"Khoản '{item}' sai định dạng (cần 'tên:số_tiền').")
            name   = parts[0].strip().replace("_", " ").capitalize()
            amount = int(parts[1].strip())
            if amount < 0:
                raise ValueError(f"Số tiền âm không hợp lệ: '{item}'.")
            parsed[name] = parsed.get(name, 0) + amount  # cộng dồn nếu trùng tên
    except ValueError as e:
        return (
            f"❌ Lỗi định dạng expenses: {e}\n"
            "   Ví dụ đúng: 'vé_vietjet_air:890000,ăn_uống:500000'"
        )

    total_spent = sum(parsed.values())
    remaining   = total_budget - total_spent

    # --- Bảng chi tiết ---
    lines = ["📊  Bảng chi phí:\n"]
    for name, amount in parsed.items():
        lines.append(f"  - {name:<30} {_fmt_price(amount):>15}")

    lines.append("  " + "─" * 48)
    lines.append(f"  {'Tổng chi phí':<30} {_fmt_price(total_spent):>15}")
    lines.append(f"  {'Ngân sách ban đầu':<30} {_fmt_price(total_budget):>15}")
    lines.append(f"  {'Còn lại':<30} {_fmt_price(abs(remaining)):>15} {'✅' if remaining >= 0 else '❌'}")

    # --- Gợi ý bước tiếp → mối liên hệ với search_hotels ---
    if remaining > 0:
        per_night = remaining // DEFAULT_NIGHTS
        lines.append(
            f"\n💡 Bước tiếp theo: Bạn còn {_fmt_price(remaining)}.\n"
            f"   Nếu ở {DEFAULT_NIGHTS} đêm → có thể chi tối đa "
            f"{_fmt_price(per_night)}/đêm cho khách sạn.\n"
            f"   → Gọi: search_hotels(city='<điểm đến>', "
            f"max_price_per_night={per_night})"
        )
    else:
        lines.append(
            f"\n⚠️  Vượt ngân sách {_fmt_price(abs(remaining))}!\n"
            "   Hãy chọn chuyến bay rẻ hơn hoặc tăng tổng ngân sách,\n"
            "   rồi gọi lại calculate_budget trước khi tìm khách sạn."
        )

    return "\n".join(lines)


# ---------------------------------------------------------------------------
# TOOL 3 — search_hotels
# Đầu vào: city + max_price_per_night (lấy từ kết quả calculate_budget)
# ---------------------------------------------------------------------------

@tool
def search_hotels(city: str, max_price_per_night: int = 99_999_999) -> str:
    """
    Tìm khách sạn tại thành phố, lọc theo ngân sách tối đa mỗi đêm.
    Tham số:
    - city: tên thành phố
    - max_price_per_night: giá tối đa/đêm (VNĐ)
    """
    try:
        if not city:
            return "❌ Vui lòng cung cấp tên thành phố để tìm khách sạn."

        all_hotels = HOTELS_DB.get(city)
        if all_hotels is None:
            return f"❌ TravelBuddy hiện chưa có dữ liệu khách sạn tại '{city}'. Bạn có muốn thử Đà Nẵng, Phú Quốc hay Hồ Chí Minh không?"

        # Lọc theo giá
        filtered = [h for h in all_hotels if h["price_per_night"] <= max_price_per_night]

        if not filtered:
            cheapest = min(all_hotels, key=lambda h: h["price_per_night"])
            return (
                f"❌ Rất tiếc, không có khách sạn nào tại {city} dưới mức {_fmt_price(max_price_per_night)}/đêm.\n"
                f"💡 Lựa chọn tiết kiệm nhất hiện có là: {cheapest['name']} với giá {_fmt_price(cheapest['price_per_night'])}/đêm."
            )

        # Sắp xếp theo rating
        filtered.sort(key=lambda h: h["rating"], reverse=True)

        lines = [f"🏨  Danh sách khách sạn phù hợp tại {city} (Giá ≤ {_fmt_price(max_price_per_night)}/đêm):\n"]
        for i, h in enumerate(filtered, 1):
            stars = "⭐" * h["stars"]
            expenses_hint = _expenses_hint(f"khách_sạn_{h['name'].replace(' ', '_')}", h["price_per_night"])
            lines.append(
                f"  [{i}] {h['name']} {stars}\n"
                f"      📍 {h['area']} - Đánh giá: {h['rating']}/5\n"
                f"      💰 Giá: {_fmt_price(h['price_per_night'])}/đêm\n"
                f"      📋 expenses string: \"{expenses_hint}\"\n"
            )

        return "\n".join(lines)

    except Exception as e:
        return f"❌ Lỗi hệ thống khi tìm khách sạn: {str(e)}"