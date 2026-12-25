
# Phân tích và thiết kế: bộ lọc sắp xếp nhiều tiêu chí

## 1. Input / Output

| Hàm           | Đầu vào (kiểu dữ liệu)              | Trả về khi hợp lệ                                                                            | Trả về trong các bẫy                                                                                                                                                           |
| -------------- | ----------------------------------------- | ------------------------------------------------------------------------------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| check_criteria | criteria: list[str]                       | (list[str], None) — đã bỏ khoảng trắng, viết thường, bỏ trùng (giữ lần đầu)       | Bẫy 1: giữ lần đầu. Bẫy 2 (sai): ([], "Tiêu chí không hợp lệ: <tên>").                                                                                                 |
| sort_products  | products: list[dict], criteria: list[str] | list[str] — mã SP đã xếp, nối tiếp các dòng "Bỏ qua <mã>: thiếu trường <trường>" | Bẫy 2: [thông báo lỗi]. Bẫy 3: bằng nhau/không tiêu chí -> xếp theo mã. Bẫy 4: bỏ qua SP thiếu trường. Không sửa list gốc. Bẫy 5: 2.000 SP, 3 tiêu chí < 4s. |

## 2. Hàm so sánh theo list tiêu chí: giải thuật và lưu đồ

- Giải thuật _is_before(a, b, criteria):

  - B1: Duyệt từng tiêu chí c trong criteria:
    - "giá tăng": khác giá -> a["price"] < b["price"].
    - "giá giảm": khác giá -> a["price"] > b["price"].
    - "đánh giá giảm": khác sao -> a["rating"] > b["rating"].
    - "bán chạy": khác số bán -> a["sold"] > b["sold"].
  - B2: Bằng nhau ở mọi tiêu chí (hoặc rỗng) -> a["code"] < b["code"].
- Lưu đồ:
  Bắt đầu -> Còn tiêu chí c? -> Có: so sánh a, b theo c (khác nhau -> trả True/False, bằng nhau -> lặp tiếp) | Không: trả a["code"] < b["code"] -> Kết thúc.
- Vì sao không xếp lần lượt từng tiêu chí?
  Thuật toán không ổn định (như Selection Sort) làm đảo thứ tự trước đó; còn thuật toán ổn định nếu xếp xuôi sẽ bị tiêu chí sau ghi đè tiêu chí trước. Dùng _is_before gộp chung mọi tiêu chí sẽ luôn đúng.

## 3. Chọn thuật toán và chạy tay

- Chọn: Insertion Sort (dễ cài, ổn định, ít đổi chỗ hơn Bubble Sort, đạt ngưỡng < 4s ở Bẫy 5).
- Chạy tay với ["giá tăng", "đánh giá giảm"] (bỏ qua SP305 thiếu sold):
  - Ban đầu: [SP301, SP302, SP303, SP304, SP306]
  - i=1 (SP302): [SP302, SP301, SP303, SP304, SP306]
  - i=2 (SP303): [SP302, SP303, SP301, SP304, SP306]
  - i=3 (SP304): [SP302, SP304, SP303, SP301, SP306]
  - i=4 (SP306): [SP302, SP304, SP303, SP301, SP306]
  - Kết quả: ['SP302', 'SP304', 'SP303', 'SP301', 'SP306', 'Bỏ qua SP305: thiếu trường sold']

## 4. Bộ dữ liệu thử

| Đầu vào                                  | Kết quả mong đợi                                                                 | Kết quả chạy thật |
| ------------------------------------------- | ------------------------------------------------------------------------------------ | --------------------- |
| ["giá tăng", "đánh giá giảm"]         | ['SP302', 'SP304', 'SP303', 'SP301', 'SP306', 'Bỏ qua SP305: thiếu trường sold'] | Khớp                 |
| ["Bán chạy ", "giá tăng", "bán chạy"] | ['SP304', 'SP301', 'SP306', 'SP302', 'SP303', 'Bỏ qua SP305: thiếu trường sold'] | Khớp                 |
| []                                          | ['SP301', 'SP302', 'SP303', 'SP304', 'SP306', 'Bỏ qua SP305: thiếu trường sold'] | Khớp                 |
| ["giá tăng", "mới nhất"]                | ['Tiêu chí không hợp lệ: mới nhất']                                           | Khớp                 |
| ["giá tăng"] (SP305 thiếu sold)          | Vẫn bỏ qua SP305                                                                   | Khớp                 |
| 2.000 SP, 3 tiêu chí                      | Đúng thứ tự, < 4 giây                                                           | Đạt                 |

## 5. Độ phức tạp

- Với n sản phẩm hợp lệ, c tiêu chí (0 <= c <= 4):
  - Tốt nhất: O(n * c).
  - Xấu nhất: O(n^2 * c).
  - Bộ nhớ phụ: O(n).

## 6. Nghiên cứu mở rộng: sorted với key và reverse

- Tuple key (price, -rating, -sold, code) thay hàm so sánh vì Python so sánh tuple từ trái sang phải.
- Dùng dấu âm (-) cho số giảm dần để không phải bật reverse=True (sẽ đảo ngược cả tiêu chí tăng).
- Không dùng được dấu âm cho kiểu chuỗi (str) -> cần functools.cmp_to_key hoặc xếp nhiều lượt ổn định từ tiêu chí phụ về chính.
- Kết luận: Thực tế nên dùng sorted(key=...) (Timsort O(n log n) bằng C) cho nhanh; chỉ tự viết khi học tập hoặc bị ràng buộc không dùng hàm có sẵn.

Nguồn đã đọc: Python Docs — Sorting HOW TO (https://docs.python.org/3/howto/sorting.html)
