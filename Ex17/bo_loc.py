"""Bộ lọc sắp xếp nhiều tiêu chí trên trang tìm kiếm Lazada."""

CRITERIA = {"giá tăng": ("price", 1), "giá giảm": ("price", -1),
            "đánh giá giảm": ("rating", -1), "bán chạy": ("sold", -1)}
FIELDS = ("code", "price", "rating", "sold")


def check_criteria(criteria):
    """Trả về (list tiêu chí đã bỏ trùng, giữ thứ tự, chuẩn hóa chữ thường; dòng lỗi hoặc None)."""
    normalized = []
    seen = set()
    for raw in criteria:
        cleaned = raw.strip().lower()
        if cleaned not in CRITERIA:
            return [], f"Tiêu chí không hợp lệ: {raw}"
        # Bỏ tiêu chí lặp, chỉ giữ lần xuất hiện đầu tiên
        if cleaned not in seen:
            seen.add(cleaned)
            normalized.append(cleaned)
    return normalized, None


def _first_missing_field(product):
    """Trả về tên trường thiếu đầu tiên theo thứ tự code, price, rating, sold."""
    for field in FIELDS:
        if field not in product or product[field] is None:
            return field
    return None


def _is_before(prod_a, prod_b, criteria_list):
    """Trả về True nếu prod_a phải đứng trước prod_b theo list tiêu chí ưu tiên."""
    for criterion in criteria_list:
        field, direction = CRITERIA[criterion]
        val_a = prod_a[field]
        val_b = prod_b[field]
        if val_a != val_b:
            # direction == 1 là tăng dần; direction == -1 là giảm dần
            return val_a < val_b if direction == 1 else val_a > val_b
    # Bằng nhau ở mọi tiêu chí đã chọn (hoặc không có tiêu chí): mã nhỏ hơn đứng trước
    return prod_a["code"] < prod_b["code"]


def sort_products(products, criteria):
    """List dòng kết quả: mã sản phẩm theo thứ tự lọc, rồi các dòng "Bỏ qua ..."; tiêu chí sai thì một dòng lỗi."""
    valid_criteria, error = check_criteria(criteria)
    if error is not None:
        return [error]

    valid_products = []
    skipped_lines = []

    for product in products:
        missing = _first_missing_field(product)
        if missing is not None:
            code = product.get("code", "?")
            skipped_lines.append(f"Bỏ qua {code}: thiếu trường {missing}")
        else:
            valid_products.append(product)

    # Sắp xếp chèn (Insertion Sort) trên bản sao hợp lệ, không sửa products gốc
    for i in range(1, len(valid_products)):
        current = valid_products[i]
        j = i - 1
        while j >= 0 and _is_before(current, valid_products[j], valid_criteria):
            valid_products[j + 1] = valid_products[j]
            j -= 1
        valid_products[j + 1] = current

    result = [item["code"] for item in valid_products]
    result.extend(skipped_lines)
    return result


if __name__ == "__main__":
    products = [
        {"code": "SP301", "price": 199, "rating": 4.5, "sold": 120},
        {"code": "SP302", "price": 149, "rating": 4.8, "sold": 80},
        {"code": "SP303", "price": 199, "rating": 4.9, "sold": 45},
        {"code": "SP304", "price": 149, "rating": 4.8, "sold": 300},
        {"code": "SP305", "price": 99, "rating": 4.1},
        {"code": "SP306", "price": 199, "rating": 4.5, "sold": 120},
    ]
    print(sort_products(products, ["giá tăng", "đánh giá giảm"]))
    print(sort_products(products, ["Bán chạy ", "giá tăng", "bán chạy"]))
    print(sort_products(products, []))
    print(sort_products(products, ["giá tăng", "mới nhất"]))