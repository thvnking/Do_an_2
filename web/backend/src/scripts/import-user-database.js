import 'dotenv/config';
import { access, readFile } from 'node:fs/promises';
import { resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import bcrypt from 'bcryptjs';
import { pool } from '../db/pool.js';

const backendRoot = resolve(fileURLToPath(new URL('../..', import.meta.url)));
const workspaceRoot = resolve(backendRoot, '../..');
const positionalArgs = process.argv.slice(2).filter((argument) => !argument.startsWith('--'));
const accountsPath = resolve(positionalArgs[0] || `${backendRoot}/data/Account.csv`);
const blogsPath = resolve(positionalArgs[1] || `${backendRoot}/data/Blog.csv`);
const applyChanges = process.argv.includes('--apply');

function parseCsv(text, filePath) {
  const rows = [];
  let row = [];
  let field = '';
  let quoted = false;
  const input = text.replace(/^\uFEFF/, '');
  for (let i = 0; i < input.length; i += 1) {
    const char = input[i];
    if (quoted) {
      if (char === '"' && input[i + 1] === '"') { field += '"'; i += 1; }
      else if (char === '"') quoted = false;
      else field += char;
    } else if (char === '"') quoted = true;
    else if (char === ',') { row.push(field); field = ''; }
    else if (char === '\n') { row.push(field.replace(/\r$/, '')); rows.push(row); row = []; field = ''; }
    else field += char;
  }
  if (quoted) throw new Error(`${filePath}: CSV có dấu ngoặc kép chưa đóng`);
  if (field.length || row.length) { row.push(field.replace(/\r$/, '')); rows.push(row); }
  while (rows.length && rows.at(-1).every((cell) => !cell.trim())) rows.pop();
  if (!rows.length) throw new Error(`${filePath}: file CSV rỗng`);
  const headers = rows.shift().map((header) => header.trim());
  if (new Set(headers).size !== headers.length) throw new Error(`${filePath}: có tên cột bị lặp`);
  return rows.map((cells, index) => {
    if (cells.length !== headers.length) throw new Error(`${filePath}: dòng ${index + 2} có ${cells.length} trường, cần ${headers.length}`);
    return Object.fromEntries(headers.map((header, column) => [header, cells[column]]));
  });
}

function assertColumns(rows, required, filePath) {
  if (!rows.length) throw new Error(`${filePath}: không có dòng dữ liệu`);
  const actual = Object.keys(rows[0]);
  const missing = required.filter((column) => !actual.includes(column));
  if (missing.length) throw new Error(`${filePath}: thiếu cột ${missing.join(', ')}`);
}

function assertUnique(values, label) {
  const normalized = values.map((value) => value.trim().toLowerCase());
  if (normalized.some((value) => !value) || new Set(normalized).size !== normalized.length) {
    throw new Error(`${label} đang trống hoặc bị trùng`);
  }
}

async function main() {
  if (!positionalArgs[0] && !positionalArgs[1]) {
    try {
      await access(accountsPath);
      await access(blogsPath);
    } catch {
      const workspaceAccounts = resolve(workspaceRoot, 'documents/UserDatabase/Account.csv');
      const workspaceBlogs = resolve(workspaceRoot, 'documents/UserDatabase/Blog.csv');
      try {
        await access(workspaceAccounts);
        await access(workspaceBlogs);
        positionalArgs[0] = workspaceAccounts;
        positionalArgs[1] = workspaceBlogs;
      } catch {
        throw new Error(`Không tìm thấy CSV. Đặt Account.csv và Blog.csv trong ${backendRoot}/data hoặc truyền hai đường dẫn làm tham số.`);
      }
    }
  }
  const resolvedAccountsPath = resolve(positionalArgs[0] || accountsPath);
  const resolvedBlogsPath = resolve(positionalArgs[1] || blogsPath);
  const [accountText, blogText] = await Promise.all([readFile(resolvedAccountsPath, 'utf8'), readFile(resolvedBlogsPath, 'utf8')]);
  const accounts = parseCsv(accountText, resolvedAccountsPath);
  const blogs = parseCsv(blogText, resolvedBlogsPath);
  assertColumns(accounts, ['username', 'email', 'password', 'display_name', 'bio', 'avatar_url', 'location', 'favorite_genres', 'role'], resolvedAccountsPath);
  assertColumns(blogs, ['author_username', 'title', 'content', 'status'], resolvedBlogsPath);
  assertUnique(accounts.map((user) => user.username), 'Username');
  assertUnique(accounts.map((user) => user.email), 'Email');
  assertUnique(blogs.map((blog) => blog.author_username), 'Blog author');

  const byUsername = new Map(accounts.map((user) => [user.username.trim().toLowerCase(), user]));
  for (const [index, user] of accounts.entries()) {
    if (!/^[\p{L}\p{N}_.-]{3,50}$/u.test(user.username.trim())) throw new Error(`Tài khoản dòng ${index + 2}: username không hợp lệ`);
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(user.email.trim())) throw new Error(`Tài khoản dòng ${index + 2}: email không hợp lệ`);
    if (user.password.length < 8 || user.password.length > 100) throw new Error(`Tài khoản dòng ${index + 2}: mật khẩu cần dài 8–100 ký tự`);
    if (user.role.trim().toUpperCase() !== 'USER') throw new Error(`Tài khoản ${user.username}: chỉ cho phép role USER`);
  }
  for (const [index, blog] of blogs.entries()) {
    if (!byUsername.has(blog.author_username.trim().toLowerCase())) throw new Error(`Bài blog dòng ${index + 2}: không tìm thấy author_username ${blog.author_username}`);
    if (blog.title.trim().length < 5 || blog.title.length > 240) throw new Error(`Bài blog dòng ${index + 2}: tiêu đề cần dài 5–240 ký tự`);
    if (blog.content.trim().length < 30 || blog.content.length > 50000) throw new Error(`Bài blog dòng ${index + 2}: nội dung cần dài 30–50000 ký tự`);
  }

  console.log(`CSV hợp lệ: ${accounts.length} tài khoản, ${blogs.length} bài blog.`);
  console.log('Blog sẽ được tạo ở trạng thái PENDING để admin duyệt. Tài khoản đã tồn tại sẽ được bỏ qua.');
  console.log('Bio/location được lưu trong users.bio và users.location; API hồ sơ trả hai trường này, nhưng website chưa có giao diện hiển thị/chỉnh sửa.');
  if (!applyChanges) {
    console.log('Chế độ xem trước: chưa ghi dữ liệu. Chạy lại với --apply để import.');
    return;
  }
  if (process.env.CONFIRM_USER_DATABASE_IMPORT !== 'YES') throw new Error('Để xác nhận import, đặt CONFIRM_USER_DATABASE_IMPORT=YES trong lệnh chạy cùng --apply.');
  if (!process.env.DATABASE_URL) throw new Error('Thiếu DATABASE_URL.');

  const client = await pool.connect();
  let insertedUsers = 0;
  let skippedUsers = 0;
  let insertedBlogs = 0;
  try {
    await client.query('BEGIN');
    const userIds = new Map();

    for (const user of accounts) {
      const existing = await client.query('SELECT user_id FROM users WHERE lower(username)=lower($1) OR lower(email)=lower($2) FOR UPDATE', [user.username.trim(), user.email.trim()]);
      if (existing.rowCount) {
        const exactMatch = await client.query('SELECT user_id FROM users WHERE lower(username)=lower($1) AND lower(email)=lower($2)', [user.username.trim(), user.email.trim()]);
        if (exactMatch.rowCount) {
          userIds.set(user.username.trim().toLowerCase(), exactMatch.rows[0].user_id);
          skippedUsers += 1;
          continue;
        }
        throw new Error(`Tài khoản ${user.username}: username hoặc email đã được dùng bởi tài khoản khác`);
      }

      const hash = await bcrypt.hash(user.password, 12);
      const result = await client.query(
        `INSERT INTO users(username,email,password_hash,full_name,avatar_url,bio,location,role)
         VALUES($1,$2,$3,$4,$5,$6,$7,'USER') RETURNING user_id`,
        [user.username.trim(), user.email.trim().toLowerCase(), hash, user.display_name.trim() || null, user.avatar_url.trim() || null, user.bio.trim() || null, user.location.trim() || null]
      );
      userIds.set(user.username.trim().toLowerCase(), result.rows[0].user_id);
      insertedUsers += 1;
    }

    const allGenreNames = [...new Set(accounts.flatMap((user) => user.favorite_genres.split('|').map((genre) => genre.trim()).filter(Boolean)))];
    for (const name of allGenreNames) await client.query('INSERT INTO genres(name) VALUES($1) ON CONFLICT(name) DO NOTHING', [name]);
    for (const user of accounts) {
      const userId = userIds.get(user.username.trim().toLowerCase());
      const names = [...new Set(user.favorite_genres.split('|').map((genre) => genre.trim()).filter(Boolean))];
      if (!userId || !names.length) continue;
      await client.query(
        `INSERT INTO user_favorite_genres(user_id,genre_id)
         SELECT $1,genre_id FROM genres WHERE name=ANY($2::text[])
         ON CONFLICT DO NOTHING`, [userId, names]
      );
    }

    for (const blog of blogs) {
      const authorId = userIds.get(blog.author_username.trim().toLowerCase());
      const existing = await client.query('SELECT 1 FROM blog_posts WHERE author_id=$1 AND title=$2', [authorId, blog.title.trim()]);
      if (existing.rowCount) continue;
      const slugBase = blog.title.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '').slice(0, 220) || 'bai-viet';
      const slug = `${slugBase}-${Date.now().toString(36)}-${insertedBlogs}`;
      await client.query(
        `INSERT INTO blog_posts(author_id,title,slug,content,status)
         VALUES($1,$2,$3,$4,'PENDING')`,
        [authorId, blog.title.trim(), slug, blog.content.trim()]
      );
      insertedBlogs += 1;
    }
    await client.query('COMMIT');
    console.log(`Import hoàn tất: tạo ${insertedUsers} tài khoản; bỏ qua ${skippedUsers} tài khoản khớp chính xác đã có; tạo ${insertedBlogs} bài blog ở trạng thái PENDING.`);
  } catch (error) {
    await client.query('ROLLBACK');
    throw error;
  } finally {
    client.release();
  }
}

try {
  await main();
} catch (error) {
  console.error(`Import thất bại: ${error.message}`);
  process.exitCode = 1;
} finally {
  await pool.end();
}
