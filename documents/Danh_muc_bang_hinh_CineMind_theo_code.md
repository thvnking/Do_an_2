# Danh mục bảng và hình cần có trong báo cáo CineMind

Nguồn schema/API: code hiện hành và migration SQL. Không dùng sơ đồ/bảng phase cũ làm kết quả cuối.

## 16 bảng PostgreSQL

1. `users` — Tài khoản và hồ sơ
2. `movies` — Catalog phim và metadata TMDB
3. `genres` — Danh mục thể loại
4. `movie_genres` — Nối phim–thể loại
5. `user_favorite_genres` — Sở thích thể loại người dùng
6. `countries` — Danh mục quốc gia
7. `movie_countries` — Nối phim–quốc gia
8. `persons` — Diễn viên/đạo diễn
9. `movie_credits` — Vai trò người trong phim
10. `blog_posts` — Bài viết và trạng thái duyệt
11. `blog_comments` — Bình luận đa cấp
12. `blog_likes` — Lượt thích blog
13. `reviews` — Đánh giá phim
14. `watchlists` — Phim đã lưu
15. `movie_view_history` — Lịch sử xem
16. `ai_chat_history` — Câu hỏi/phản hồi AI

## Từ điển dữ liệu cần trình bày

- `users`: user_id, username, email, password_hash, full_name, avatar_url, role, created_at, bio, location
- `movies`: movie_id, tmdb_id, title, vietnamese_title, synopsis, release_year, runtime_minutes, poster_url, banner_url, trailer_url, created_at, original_title, original_language, tagline, tmdb_vote_average, tmdb_vote_count, popularity, adult, updated_at
- `genres`: genre_id, name, tmdb_id
- `movie_genres`: movie_id, genre_id
- `user_favorite_genres`: user_id, genre_id
- `countries`: country_id, name, iso_code
- `movie_countries`: movie_id, country_id
- `persons`: person_id, name, tmdb_id, profile_url
- `movie_credits`: movie_id, person_id, credit_role, character_name, credit_order
- `blog_posts`: post_id, author_id, movie_id, title, slug, content, status, created_at, updated_at, view_count, moderated_at, moderated_by
- `blog_comments`: comment_id, post_id, user_id, parent_comment_id, content, created_at
- `blog_likes`: post_id, user_id, created_at
- `reviews`: review_id, movie_id, user_id, rating, comment_text, created_at
- `watchlists`: watchlist_id, user_id, movie_id, status, added_at
- `movie_view_history`: view_id, user_id, movie_id, viewed_at
- `ai_chat_history`: chat_id, user_id, chat_type, user_query, ai_response, created_at

## Hình được dựng theo code

1. ERD rút gọn từ FK migration.
2. Kiến trúc React–Express–PostgreSQL, TMDB, Gemini.
3. Luồng đăng ký/đăng nhập theo auth.routes.js.
4. Luồng danh sách/chi tiết phim theo movies.routes.js.
5. Luồng blog/AI theo blogs.routes.js và ai.routes.js.

## Ảnh nghiệm thu giao diện còn phải chụp

1. Trang chủ
2. Tìm kiếm/lọc phim
3. Chi tiết phim và đánh giá
4. Đăng ký/đăng nhập
5. Hồ sơ và thể loại yêu thích
6. Watchlist/lịch sử xem
7. Danh sách và chi tiết blog
8. Tạo bài và trạng thái chờ duyệt
9. Chat AI tổng quát
10. Gợi ý cá nhân hóa sau đăng nhập
11. Quản trị phim/TMDB
12. Quản trị người dùng và duyệt blog
13. Giao diện điện thoại
14. Docker/health check hoặc demo triển khai
