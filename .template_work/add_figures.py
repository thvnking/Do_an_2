import re, shutil
from pathlib import Path
from docx import Document
from docx.text.paragraph import Paragraph
from docx.table import Table
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

DOC=Path('documents/Bao_cao_CineMind_theo_mau_1014863815.docx')
OUT=Path('documents/Bao_cao_CineMind_theo_mau_1014863815_co_hinh.docx')
IMG=Path('documents/Report_Images'); IMG.mkdir(exist_ok=True)
d=Document(DOC)
# Extract frames by their text labels, remove these placeholder tables, and insert code-derived drawings at the same location.
def diagram(kind,title,subtitle,items,file):
 from PIL import Image,ImageDraw,ImageFont
 import math
 W,H=1650,950
 im=Image.new('RGB',(W,H),'white'); dr=ImageDraw.Draw(im)
 try:
  ft=ImageFont.truetype(r'C:\Windows\Fonts\arialbd.ttf',32); fb=ImageFont.truetype(r'C:\Windows\Fonts\arialbd.ttf',25); fn=ImageFont.truetype(r'C:\Windows\Fonts\arial.ttf',21)
 except: ft=fb=fn=ImageFont.load_default()
 dr.text((45,28),title,font=ft,fill='#18394D')
 dr.text((45,78),subtitle,font=fn,fill='#536B78')
 # diagram node placements keyed by compact grids
 if kind=='arch': coords=[(85,260),(455,260),(825,260),(1195,120),(1195,440)]
 elif kind=='auth': coords=[(80,300),(480,300),(880,300),(1280,300)]
 elif kind=='movie': coords=[(80,300),(480,300),(880,300),(1280,300)]
 else: coords=[(70,300),(455,300),(840,160),(1225,450)]
 nodes=[]
 for i,(head,body) in enumerate(items):
  x,y=coords[i]; maxw=300
  # simple wordwrap by fixed visual line length
  words=body.split();lines=[];line=''
  for word in words:
   n=(line+' '+word).strip()
   if len(n)>25 and line:lines.append(line);line=word
   else:line=n
  if line:lines.append(line)
  hh=95+31*len(lines)
  dr.rounded_rectangle((x,y,x+maxw,y+hh),radius=17,fill='#F2F7FA',outline='#3C6A82',width=3)
  dr.text((x+14,y+12),head,font=fb,fill='#18394D')
  yy=y+55
  for ln in lines: dr.text((x+14,yy),ln,font=fn,fill='#293D48');yy+=30
  nodes.append((x,y,x+maxw,y+hh))
 # Connect in documented order, arrows with labels.
 for i in range(len(nodes)-1):
  a,b=nodes[i],nodes[i+1]
  x1,y1=a[2],(a[1]+a[3])//2;x2,y2=b[0],(b[1]+b[3])//2
  if x2<=x1: continue
  dr.line((x1,y1,x2,y2),fill='#47788F',width=4)
  angle=math.atan2(y2-y1,x2-x1); n=16
  dr.polygon([(x2,y2),(x2-n*math.cos(angle-.45),y2-n*math.sin(angle-.45)),(x2-n*math.cos(angle+.45),y2-n*math.sin(angle+.45))],fill='#47788F')
 im.save(IMG/file)

assets={
 'architecture':('arch','Kiến trúc triển khai CineMind','Theo React/Vite, Express, migration PostgreSQL và service tích hợp hiện có.',[
  ('Frontend','React 19 + Vite; trang phim, blog, profile, admin'),('API','Express 5; REST routes; JWT middleware'),('Database','PostgreSQL; 16 bảng từ migration SQL'),('TMDB','Dịch vụ catalog phim'),('Gemini','Chat và gợi ý gọi từ backend')],'Hinh_4_1_kien_truc_code.png'),
 'auth':('auth','Luồng đăng ký và đăng nhập','Tóm tắt xử lý tại auth.routes.js.',[
  ('Người dùng','Nhập thông tin tài khoản'),('Frontend','Gửi POST /register hoặc /login'),('Express API','Validate; bcrypt; truy vấn tham số hóa'),('PostgreSQL/JWT','Lưu tài khoản hoặc trả JWT 7 ngày')],'Hinh_3_1_auth_code.png'),
 'movie':('movie','Luồng tìm kiếm và xem chi tiết phim','Tóm tắt xử lý tại movies.routes.js.',[
  ('Người xem','Từ khóa, năm, thể loại, sort'),('Frontend','GET /api/movies với phân trang'),('PostgreSQL','Lọc movies + genres; adult=false'),('Trang phim','Chi tiết, credits, review summary')],'Hinh_3_2_movies_code.png'),
 'blog':('blog','Luồng đăng bài và kiểm duyệt','Theo blogs.routes.js: tạo bài PENDING, admin duyệt, bài PUBLISHED hiển thị công khai.',[
  ('Thành viên','Gửi tiêu đề và nội dung'),('POST /blogs','JWT; kiểm tra độ dài; tạo PENDING'),('PostgreSQL','Lưu blog_posts và trạng thái'),('Admin queue','Approve/reject; public chỉ đọc PUBLISHED')],'Hinh_3_3_blog_code.png'),
 'ai':('auth','Luồng chat và gợi ý AI','Theo ai.routes.js: truy vấn phim/ngữ cảnh rồi gọi dịch vụ Gemini ở backend.',[
  ('Người dùng','Gửi câu hỏi hoặc yêu cầu gợi ý'),('POST /ai','Validate; tìm phim/context catalog'),('Gemini service','Backend gửi prompt có ngữ cảnh'),('PostgreSQL','Ghi ai_chat_history; trả kết quả')],'Hinh_3_4_ai_code.png'),
 'sitemap':('arch','Sitemap từ App.jsx','Đường dẫn được trích từ React Router hiện hành trong App.jsx.',[
  ('Công khai','/, /movies, /movies/:id, /blogs, /blogs/:id, /ai'),('Tài khoản','/login, /register'),('Thành viên','/profile, /profile/password, /watchlist, /blogs/new'),('Quản trị','/admin, /admin/users, /admin/movies, /admin/tmdb, /admin/blogs, /admin/reviews')],'Hinh_3_5_sitemap_code.png')}
for spec in assets.values():diagram(*spec)
# Insert figures at exact location of placeholder table; omit user-interface screenshot placeholders.
inserted=[]; removed=[]
for t in list(d.tables):
 tx=' '.join(c.text for row in t.rows for c in row.cells)
 if 'CHỪA CHỖ CHÈN ẢNH' not in tx:continue
 cap=None; cap_paragraph=None; detail=''
 # Caption immediately preceding placeholder table.
 prev=t._tbl.getprevious()
 if prev is not None and prev.tag==qn('w:p'):
  pp=Paragraph(prev,t._parent);cap=pp.text;cap_paragraph=pp
 detail=tx.replace('CHỪA CHỖ CHÈN ẢNH','').strip()
 key=None
 if not (cap or '').startswith(('Hình 2.','Hình 3.')): continue
 if 'ERD' in (cap or ''): key='erd'
 elif 'kiến trúc' in (cap or '').lower():key='architecture'
 elif 'đăng ký' in (cap or '').lower() or 'đăng nhập' in (cap or '').lower():key='auth'
 elif 'tìm kiếm' in (cap or '').lower() or 'phim' in (cap or '').lower() and 'Hình 3.2' in (cap or ''):key='movie'
 elif 'chat' in (cap or '').lower() or 'gợi ý AI' in (cap or '').lower():key='ai'
 elif 'blog' in (cap or '').lower() or 'kiểm duyệt' in (cap or '').lower():key='blog'
 elif 'sitemap' in (cap or '').lower() or 'điều hướng' in (cap or '').lower():key='sitemap'
 if key in assets:
  # Replace placeholder caption text with an explicit code-derived figure title.
  fromdoc=d.tables
  captions={
   'erd':'Hình 2.1. ERD rút gọn theo các khóa ngoại trong migration PostgreSQL',
   'architecture':'Hình 2.2. Kiến trúc hệ thống suy ra từ code hiện tại',
   'auth':'Hình 3.1. Luồng xác thực theo auth.routes.js',
   'movie':'Hình 3.2. Luồng tra cứu và chi tiết phim theo movies.routes.js',
   'blog':'Hình 3.3. Luồng đăng bài và kiểm duyệt theo blogs.routes.js',
   'ai':'Hình 3.4. Luồng chat/gợi ý AI theo ai.routes.js',
   'sitemap':'Hình 3.5. Sitemap dựng từ React Router trong App.jsx'}
  if cap_paragraph is not None:
   for r in cap_paragraph.runs:r.text=''
   cap_paragraph.add_run(captions[key])
  p=OxmlElement('w:p');t._tbl.addprevious(p);newp=Paragraph(p,t._parent);newp.alignment=WD_ALIGN_PARAGRAPH.CENTER
  newp.paragraph_format.keep_with_next=True
  pic=newp.add_run().add_picture(str(IMG/assets[key][4]),width=Pt(430))
  # Remove the old blank placeholder table.
  t._tbl.getparent().remove(t._tbl)
  inserted.append((captions[key],assets[key][4]))
 else:
  # Keep the explanatory placeholder; user asked to leave space where UI screenshots are needed.
  removed.append((cap,detail))

# Generate code-derived route/module map in an existing chapter after the React component inventory table.
# The existing text already describes API routes and current frontend modules.
# Keep 10 real screenshots as blanks. Remove any diagram placeholder wording if associated figures were inserted.
# Update figures list in the front matter to only the figures now inserted plus actual screenshot gaps.
for p in d.paragraphs:
 if p.text.startswith('Hình 2.1. ERD'):p.text='Hình 2.1. ERD rút gọn theo khóa ngoại migration'
 if p.text.startswith('Hình 2.2. Lược đồ kiến trúc'):p.text='Hình 2.2. Kiến trúc hệ thống từ code hiện hành'
 if p.text.startswith('Hình 3.1. Luồng đăng ký'):p.text='Hình 3.1. Luồng xác thực theo auth.routes.js'
 if p.text.startswith('Hình 3.2. Luồng tìm kiếm'):p.text='Hình 3.2. Luồng tra cứu phim theo movies.routes.js'
 if p.text.startswith('Hình 3.3. Luồng đăng bài'):p.text='Hình 3.3. Luồng đăng bài và kiểm duyệt theo blogs.routes.js'
 if p.text.startswith('Hình 3.4. Luồng chat'):p.text='Hình 3.4. Luồng chat/gợi ý AI theo ai.routes.js'
 if p.text.startswith('Hình 3.5. Sitemap'):p.text='Hình 3.5. Sitemap dựng từ App.jsx' 
# Save same derivative file; the user-provided template and prior report remain untouched.
d.save(OUT)
print('UPDATED',OUT.resolve(),'embedded figures',len(d.inline_shapes),'inserted',inserted,'still blank',len(removed))
for c,detail in removed:print('MISSING',c,detail)



