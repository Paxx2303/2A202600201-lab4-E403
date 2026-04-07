search_flights("Hà Nội", "Đà Nẵng")
        │
        │  → trả về: giá vé + 📋 expenses string  (VD: "vé_vietjet_air:890000")
        ▼
calculate_budget(total_budget=5_000_000, expenses="vé_vietjet_air:890000,ăn_uống:500000")
        │
        │  → trả về: còn lại 3.610.000đ
        │            → gợi ý max_price_per_night = 1.203.333đ (3 đêm)
        ▼
search_hotels("Đà Nẵng", max_price_per_night=1_203_333)
        │
        │  → trả về: danh sách khách sạn phù hợp + 📋 expenses string khách sạn
        ▼
calculate_budget(...)   ← gọi lại lần cuối để xác nhận tổng chi