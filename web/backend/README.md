# CineMind API

## Thiết lập local

Trong `web/backend/`, sao chép `.env.example` thành `.env`, điền `JWT_SECRET`, `GEMINI_API_KEY`, `TMDB_READ_ACCESS_TOKEN` và `TMDB_SYNC_SECRET`; sau đó chạy `docker compose up --build` từ thư mục `web/`. Compose nạp khóa từ `backend/.env`. PostgreSQL được tạo và nâng cấp schema tự động khi API khởi động. Không đưa `.env` hoặc khóa API lên Git.

## API

- `POST /api/auth/register` — tạo User; mật khẩu được băm BCrypt.
- `POST /api/auth/login`, `GET /api/auth/me` — xác thực bằng Bearer JWT.
- `GET/PATCH /api/users/me`, `PATCH /api/users/me/password`, `PUT /api/users/me/favorite-genres` — hồ sơ, mật khẩu và sở thích.
- `GET /api/movies?q=&genre=&year=&sort=&page=&limit=` — tìm và phân trang danh mục phim.
- `GET /api/movies/:id` — chi tiết, thể loại, quốc gia, credit và rating cộng đồng.
- `GET /api/tmdb/search?query=` — tìm phim trên TMDB.
- `POST /api/tmdb/import/:tmdbId` — nhập/cập nhật một phim, gửi header `x-sync-secret`.
- `POST /api/tmdb/sync/popular` — nhập 1–5 trang phim phổ biến, gửi JSON `{ "pages": 1 }` và `x-sync-secret`.
- `POST /api/ai/chat` — chatbot tổng quát; thêm `movieId` trong JSON để hỏi đáp theo dữ liệu một phim.
- `POST /api/ai/recommendations` — gợi ý cá nhân hóa theo thể loại yêu thích và phim được đánh giá cao; cần Bearer JWT. Có thể gửi `{ "mood": "..." }`.
- `GET /healthz`, `GET /api/health` — kiểm tra API/database.

Sau khi đăng ký tài khoản đầu tiên, có thể cấp role Admin qua terminal tại `web/`: `docker compose exec api node src/scripts/promote-admin.js email-cua-ban`. Chỉ người đã có quyền shell máy chủ mới nên chạy lệnh này.

Migration SQL đặt ở `db/migrations/`; không xóa volume để cập nhật database. Recommendation dựa trên profile/review đăng nhập; dữ liệu AI được lưu lịch sử để truy vết.

## Nhập tài khoản mẫu và bài blog từ CSV

Đặt `Account.csv` và `Blog.csv` trong `web/backend/data/`. Có thể chạy trước chế độ xem trước từ thư mục `web/backend/`:

```bash
node src/scripts/import-user-database.js
```

Script kiểm tra CSV nhưng không ghi dữ liệu. Để import, cần đặt `CONFIRM_USER_DATABASE_IMPORT=YES` và thêm `--apply`. Script băm mật khẩu BCrypt, chỉ cấp role `USER`, tạo genre còn thiếu, thêm sở thích, bỏ qua tài khoản trùng khớp chính xác và tạo bài blog ở trạng thái `PENDING` để admin duyệt. Migration `004_user_profile_details.sql` thêm cột `bio`/`location`; API hồ sơ trả các giá trị này. Import được bao trong một transaction; lỗi sẽ rollback toàn bộ thay đổi.

Với database production, deploy backend trước để chạy migration và đưa CSV trong `data/` vào image. Sau đó mở Render Shell của service `cinemind-api`, chạy xem trước:

```bash
node src/scripts/import-user-database.js
```

Nếu báo 20 tài khoản và 5 blog hợp lệ, chạy lệnh ghi dữ liệu:

```bash
CONFIRM_USER_DATABASE_IMPORT=YES node src/scripts/import-user-database.js --apply
```

Render cung cấp `DATABASE_URL` cho service; không cần dán connection string vào lệnh. Nên sao lưu database trước khi import. Mặc định script tìm CSV ở `data/`; trong checkout workspace nó cũng tìm `documents/UserDatabase/`. Có thể truyền hai đường dẫn CSV làm đối số để chọn file khác. Tài khoản có username/email trùng chính xác sẽ được bỏ qua; blog trùng tác giả và tiêu đề cũng được bỏ qua để tránh tạo trùng khi chạy lại.
