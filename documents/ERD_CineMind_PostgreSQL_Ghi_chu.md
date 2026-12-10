# ERD CineMind từ PostgreSQL migrations

File `ERD_CineMind_PostgreSQL.mmd` chứa Mermaid ER Diagram dựng theo schema tích lũy từ migrations `001` đến `004`.

## Mở trong draw.io / diagrams.net

1. Mở diagrams.net.
2. Chọn **Arrange → Insert → Mermaid** (một số phiên bản: **Insert → Advanced → Mermaid**).
3. Dán nội dung file `.mmd` rồi chọn **Insert**.
4. Chọn bố cục và chỉnh kích thước/nhãn nếu cần trước khi xuất PNG/SVG.

ERD thể hiện đủ 16 bảng và các quan hệ khóa ngoại. Khóa ghép được đánh dấu `PK, FK`. Các ràng buộc cấp bảng không thể biểu diễn trực tiếp bằng ký hiệu cột của Mermaid được ghi ở đây:

- `reviews`: `UNIQUE (movie_id, user_id)`, `CHECK (rating BETWEEN 1 AND 5)`.
- `watchlists`: `UNIQUE (user_id, movie_id)`, CHECK status là `WANT_TO_WATCH` hoặc `WATCHED`.
- `movie_credits`: khóa chính ghép `(movie_id, person_id, credit_role)`; role là `DIRECTOR` hoặc `ACTOR`.
- `users`: unique index không phân biệt hoa thường trên `lower(username)` và `lower(email)`.
- `movies`: CHECK năm phát hành `1888–2200`, runtime dương, vote average `0–10`, vote count không âm.
- `blog_posts.view_count` không âm; `genres.tmdb_id`, `countries.iso_code`, `persons.tmdb_id` là UNIQUE.

Kiểu ENUM dùng trong diagram: `user_role` = `ADMIN | USER`; `post_status` = `PENDING | PUBLISHED | REJECTED`; `chat_type` = `GENERAL_SEARCH | MOVIE_PAGE_QA`.
