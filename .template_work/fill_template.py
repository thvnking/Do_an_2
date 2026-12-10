import re, shutil
from pathlib import Path
from hashlib import sha256
from docx import Document
from docx.text.paragraph import Paragraph
from docx.table import Table
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT, WD_ROW_HEIGHT_RULE

ROOT=Path.cwd(); DOCS=ROOT/'documents'; TMP=ROOT/'.template_work'
source=Path(r'C:\Users\slend\Downloads\1014863815-Mẫu-đồ-an-1-2025.docx')
out=DOCS/'Bao_cao_CineMind_theo_mau_1014863815.docx'
orig_hash=sha256(source.read_bytes()).hexdigest()
# Parse the effective schema from ordered SQL migrations.
sql='\n'.join(p.read_text(encoding='utf-8') for p in sorted((ROOT/'web/backend/db/migrations').glob('*.sql')))
tables={}
for m in re.finditer(r'CREATE TABLE\s+(\w+)\s*\((.*?)\);',sql,re.S|re.I):
 name,body=m.group(1),m.group(2); chunks=[]; depth=0; start=0
 for i,ch in enumerate(body):
  if ch=='(':depth+=1
  elif ch==')':depth-=1
  elif ch==',' and depth==0:chunks.append(body[start:i].strip());start=i+1
 chunks.append(body[start:].strip());cols=[]
 for c in chunks:
  if not c or re.match(r'^(CONSTRAINT|PRIMARY|UNIQUE|FOREIGN|CHECK)\b',c,re.I):continue
  cm=re.match(r'"?(\w+)"?\s+(.+)',c,re.S)
  if cm:cols.append([cm.group(1),re.sub(r'\s+',' ',cm.group(2)).strip()])
 tables[name]=cols
for m in re.finditer(r'ALTER TABLE\s+(\w+)\s+ADD COLUMN IF NOT EXISTS\s+(\w+)\s+([^;]+);',sql,re.I):
 name,col,definition=m.groups()
 if name in tables and all(c[0]!=col for c in tables[name]):tables[name].append([col,re.sub(r'\s+',' ',definition).strip()])
assert len(tables)==16, tables.keys()
roles={'users':'Tài khoản, vai trò và hồ sơ','movies':'Catalog phim và thông tin đồng bộ','genres':'Danh mục thể loại','movie_genres':'Liên kết phim với thể loại','user_favorite_genres':'Thể loại yêu thích của thành viên','countries':'Danh mục quốc gia','movie_countries':'Liên kết phim với quốc gia','persons':'Diễn viên/đạo diễn','movie_credits':'Vai trò người tham gia trong phim','blog_posts':'Bài viết, tác giả và kiểm duyệt','blog_comments':'Bình luận và trả lời lồng nhau','blog_likes':'Thành viên thích bài viết','reviews':'Đánh giá và nhận xét phim','watchlists':'Danh sách phim đã lưu','movie_view_history':'Lịch sử xem của thành viên','ai_chat_history':'Câu hỏi và phản hồi AI'}

d=Document(source)
paras=d.paragraphs
# Replace a plain paragraph while retaining first run properties and paragraph style.
def setp(p,text):
 if p.runs:
  p.runs[0].text=text
  for r in p.runs[1:]:r.text=''
 else:p.add_run(text)
def add_paragraph_after(doc,anchor,text,style='Normal',align=None):
 el=OxmlElement('w:p');anchor._p.addnext(el);q=Paragraph(el,anchor._parent)
 try:q.style=doc.styles[style]
 except KeyError:pass
 q.add_run(text)
 if align is not None:q.alignment=align
 return q

# Covers: retain font/alignment and school style; strip example names and old student code.
setp(paras[8],'Xây dựng hệ thống quản lý, đánh giá phim và nền tảng blog điện ảnh tích hợp trí tuệ nhân tạo (CineMind)')
setp(paras[16],'Cần Thơ, tháng 12 năm 2026')
# inner cover split into same five runs to preserve tab stops/alignment.
for r,txt in zip(paras[31].runs,['Giảng viên: ','','\t','\t','Tăng Thiện Thanh - 235985']):r.text=txt
for r in paras[31].runs[5:]:r.text=''
setp(paras[34],'Cần Thơ, tháng 12 năm 2026')
setp(paras[37],'Em xin chân thành cảm ơn Trường Đại học Nam Cần Thơ, Khoa Công nghệ Thông tin và quý thầy cô đã trang bị kiến thức, tạo điều kiện để em thực hiện đồ án.')
setp(paras[38],'Em cảm ơn giảng viên hướng dẫn đã góp ý và định hướng trong quá trình thực hiện. Tên giảng viên được để trống trong bản này để bổ sung theo phân công chính thức.')
setp(paras[39],'Em cũng cảm ơn gia đình và bạn bè đã động viên trong thời gian xây dựng, kiểm tra và hoàn thiện hệ thống CineMind.')
setp(paras[40],'Dù đã cố gắng, báo cáo và sản phẩm có thể còn hạn chế. Em mong nhận được ý kiến góp ý để tiếp tục hoàn thiện đồ án.')
setp(paras[44],'Cần Thơ, tháng 12 năm 2026')
setp(paras[55],'Em xin cam kết nội dung báo cáo phản ánh tài liệu và mã nguồn đồ án CineMind tại thời điểm thực hiện. Các phần mô tả trạng thái triển khai được đối chiếu với repository và nhật ký tiến độ; nội dung trích dẫn được ghi ở tài liệu tham khảo.')
setp(paras[87],'Cần Thơ, ngày …. tháng ….. năm 2026')
# Leave all instructor/reviewer names blank.
for r in paras[92].runs:r.text=''
setp(paras[113],'Cần Thơ, ngày …. tháng ….. năm 2026')
# Remove sample teacher ID from any remaining document-level text.
for p in d.paragraphs:
 if '261205' in p.text:setp(p,p.text.replace('261205','235985'))
 if 'Bùi Thị Diễm Trinh' in p.text or 'Đoàn Hòa Minh' in p.text:
  setp(p,p.text.replace('Bùi Thị Diễm Trinh','').replace('Đoàn Hòa Minh','giảng viên hướng dẫn'))

# Dynamic TOC field inside the existing content control (sample TOC entries are examples, not instructions).
sdts=d._element.body.xpath('.//w:sdt')
if sdts:
 content=sdts[0].find(qn('w:sdtContent'))
 if content is not None:
  for child in list(content):content.remove(child)
  pp=OxmlElement('w:p');rr=OxmlElement('w:r');begin=OxmlElement('w:fldChar');begin.set(qn('w:fldCharType'),'begin');rr.append(begin);pp.append(rr)
  rr=OxmlElement('w:r');ins=OxmlElement('w:instrText');ins.set(qn('xml:space'),'preserve');ins.text=' TOC \\o "1-3" \\h \\z \\u ';rr.append(ins);pp.append(rr)
  rr=OxmlElement('w:r');sep=OxmlElement('w:fldChar');sep.set(qn('w:fldCharType'),'separate');rr.append(sep);pp.append(rr)
  rr=OxmlElement('w:r');tx=OxmlElement('w:t');tx.text='Nếu mục lục chưa hiện, mở bằng Word và chọn Update Table.';rr.append(tx);pp.append(rr)
  rr=OxmlElement('w:r');end=OxmlElement('w:fldChar');end.set(qn('w:fldCharType'),'end');rr.append(end);pp.append(rr);content.append(pp)
  settings=d.settings.element; upd=settings.find(qn('w:updateFields'))
  if upd is None:upd=OxmlElement('w:updateFields');settings.append(upd)
  upd.set(qn('w:val'),'true')

# Refresh list of tables and figures with titles but no guessed page numbers.
list_table_titles=[
 'Bảng 1.1. Nhóm tác nhân và quyền sử dụng','Bảng 1.2. Yêu cầu chức năng','Bảng 1.3. Yêu cầu phi chức năng',
 'Bảng 2.1. Bảng PostgreSQL hiện có','Bảng 2.2. Khóa ghép và ràng buộc tổng hợp','Bảng 2.3. Quan hệ khóa ngoại','Bảng 3.1. Danh mục API theo router','Bảng 4.1. Công nghệ và thành phần hệ thống','Bảng 4.2. Trang giao diện theo mã nguồn','Bảng 5.1. Kết quả kiểm tra theo nhật ký','Bảng 5.2. Các công việc còn mở']+[f'Bảng 2.{i+3}. Từ điển dữ liệu {name}' for i,name in enumerate(tables)]
for i,title in enumerate(list_table_titles):
 if 125+i < 128:setp(paras[125+i],title)
 else:
  anchor=paras[127]; np=add_paragraph_after(d,anchor,title,'Normal');anchor=np


fig_titles=[
 'Hình 2.1. ERD cơ sở dữ liệu trích từ migration PostgreSQL','Hình 2.2. Kiến trúc React, Express, PostgreSQL, TMDB và Gemini',
 'Hình 3.1. Sơ đồ chức năng theo route hiện có','Hình 3.2. Luồng đăng ký và đăng nhập','Hình 3.3. Luồng tìm kiếm và xem chi tiết phim',
 'Hình 3.4. Luồng tạo bài và kiểm duyệt blog','Hình 3.5. Luồng chatbot và gợi ý phim','Hình 4.1. Trang chủ CineMind',
 'Hình 4.2. Trang khám phá và lọc phim','Hình 4.3. Trang chi tiết phim và đánh giá','Hình 4.4. Blog và bình luận',
 'Hình 4.5. Hồ sơ và Watchlist','Hình 4.6. Trang quản trị','Hình 4.7. Chat AI','Hình 4.8. Giao diện điện thoại']
for i,title in enumerate(fig_titles):
 if 131+i < 137:setp(paras[131+i],title)
 else:
  anchor=paras[136];np=add_paragraph_after(d,anchor,title,'Normal');anchor=np


# Refresh abbreviation table, retain the template's original table and cell layout.
abbr=d.tables[0]
entries=[('AI','Trí tuệ nhân tạo'),('API','Giao diện lập trình ứng dụng'),('CSDL','Cơ sở dữ liệu'),('FK','Khóa ngoại'),('JWT','JSON Web Token'),('PK','Khóa chính'),('REST','Kiểu kiến trúc API'),('TMDB','The Movie Database'),('UI','Giao diện người dùng'),('UQ','Ràng buộc duy nhất'),('UML','Ngôn ngữ mô hình hóa thống nhất'),('3NF','Dạng chuẩn thứ ba')]
for row in list(abbr.rows)[1:]:
 for c in row.cells:
  for p in c.paragraphs:
   for r in p.runs:r.text=''
for i,(a,b) in enumerate(entries):
 if i+1>=len(abbr.rows):abbr.add_row()
 row=abbr.rows[i+1]
 for cell,text in zip(row.cells,(a,b)):
  if cell.paragraphs and cell.paragraphs[0].runs:
   cell.paragraphs[0].runs[0].text=text
   for r in cell.paragraphs[0].runs[1:]:r.text=''
  else:cell.text=text

# Keep reviewer/signature pages, then begin report content in the existing final section.
# Blank the old references title and remove example bibliography paragraphs; reuse the page-break paragraph as first chapter heading.
setp(paras[142],'')
for old_p in list(d.paragraphs):
 if old_p.text.startswith(('Phan Thị Xuân Trang','Phan Hồ Duy Phương','Thế Đan (2022)')):
  el=old_p._p;el.getparent().remove(el)
main_anchor=paras[143]
# Remove any hard break in that anchor; section break already supplies new page.
for br in list(main_anchor._p.iter(qn('w:br'))):br.getparent().remove(br)
for r in main_anchor.runs:r.text=''
main_anchor.style=d.styles['Heading 1'];main_anchor.alignment=WD_ALIGN_PARAGRAPH.CENTER
main_anchor.add_run('CHƯƠNG 1. TỔNG QUAN ĐỀ TÀI')

# Insert helpers after a block. Content remains inside the original last section.
def add_paragraph_after(doc,anchor,text,style='Normal',align=None):
 el=OxmlElement('w:p');anchor._p.addnext(el);q=Paragraph(el,anchor._parent)
 try:q.style=doc.styles[style]
 except KeyError:pass
 r=q.add_run(text)
 if align is not None:q.alignment=align
 return q
def add_heading(text,level=2):
 global main_anchor
 main_anchor=add_paragraph_after(d,main_anchor,text,f'Heading {level}')
 return main_anchor
def add_text(text,style='Normal',align=None):
 global main_anchor
 main_anchor=add_paragraph_after(d,main_anchor,text,style,align)
 return main_anchor
def add_table(headers,rows):
 global main_anchor
 t=d.add_table(rows=1,cols=len(headers));t.alignment=WD_TABLE_ALIGNMENT.CENTER; t.autofit=True
 # move from document end to requested insertion location
 t._tbl.getparent().remove(t._tbl);main_anchor._p.addnext(t._tbl);t=Table(t._tbl,main_anchor._parent)
 pr=t._tbl.tblPr; borders=OxmlElement('w:tblBorders')
 for side in ('top','left','bottom','right','insideH','insideV'):
  edge=OxmlElement('w:'+side);edge.set(qn('w:val'),'single');edge.set(qn('w:sz'),'5');edge.set(qn('w:color'),'A6A6A6');borders.append(edge)
 pr.append(borders)
 for i,val in enumerate(headers):
  c=t.rows[0].cells[i];c.text=str(val);c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
  sh=OxmlElement('w:shd');sh.set(qn('w:fill'),'D9EAF7');c._tc.get_or_add_tcPr().append(sh)
  for p in c.paragraphs:
   for r in p.runs:r.bold=True;r.font.name='Times New Roman';r.font.size=Pt(10)
 tr=t.rows[0]._tr.get_or_add_trPr();rep=OxmlElement('w:tblHeader');rep.set(qn('w:val'),'true');tr.append(rep)
 for row in rows:
  cells=t.add_row().cells
  for i,val in enumerate(row):
   cells[i].text=str(val);cells[i].vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.TOP
   for p in cells[i].paragraphs:
    p.paragraph_format.space_after=Pt(2)
    for r in p.runs:r.font.name='Times New Roman';r.font.size=Pt(9.5)
 # anchor becomes a paragraph after this table for further insertions
 np=OxmlElement('w:p');t._tbl.addnext(np);main_anchor=Paragraph(np,t._parent)
 return t
def placeholder(caption_text,detail,height_cm=6):
 global main_anchor
 # Caption, followed by a bordered blank box, with no inserted/fabricated image.
 add_text(caption_text,'Caption',WD_ALIGN_PARAGRAPH.CENTER)
 t=d.add_table(rows=1,cols=1);t.alignment=WD_TABLE_ALIGNMENT.CENTER;t.autofit=False
 t._tbl.getparent().remove(t._tbl);main_anchor._p.addnext(t._tbl);t=Table(t._tbl,main_anchor._parent)
 c=t.cell(0,0);c.text=''
 row=t.rows[0];row.height=Cm(height_cm);row.height_rule=WD_ROW_HEIGHT_RULE.AT_LEAST
 tcpr=c._tc.get_or_add_tcPr();b=OxmlElement('w:tcBorders')
 for side in ('top','left','bottom','right'):
  e=OxmlElement('w:'+side);e.set(qn('w:val'),'single');e.set(qn('w:sz'),'10');e.set(qn('w:color'),'A6A6A6');b.append(e)
 tcpr.append(b);c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
 p0=c.paragraphs[0];p0.alignment=WD_ALIGN_PARAGRAPH.CENTER
 r=p0.add_run('CHỪA CHỖ CHÈN ẢNH\n'+detail);r.italic=True;r.font.name='Times New Roman';r.font.size=Pt(12);r.font.color.rgb=RGBColor(100,100,100)
 np=OxmlElement('w:p');t._tbl.addnext(np);main_anchor=Paragraph(np,t._parent)
 return t

def chapter(text):
 global main_anchor
 q=add_heading(text,1);q.paragraph_format.page_break_before=True; q.alignment=WD_ALIGN_PARAGRAPH.CENTER

def bullet(text):return add_text(text,'List Paragraph')

# Begin report body after current frontmatter, with complete content drawn from repository code.
add_text('Đồ án xây dựng CineMind, một ứng dụng web kết hợp tra cứu phim, đánh giá, blog điện ảnh và hỗ trợ AI. Báo cáo này được cập nhật theo phiên bản code hiện có: schema lấy từ các migration PostgreSQL; nghiệp vụ và API lấy từ Express routes/services; giao diện lấy từ các trang React. Các tên giáo viên được để trống theo yêu cầu.')
add_heading('1.1. Bối cảnh',2)
add_text('Thông tin phim, đánh giá cộng đồng và bài phân tích thường được tra cứu ở nhiều nơi. CineMind tập hợp các thao tác chính trong một ứng dụng: khám phá phim, lưu danh sách cá nhân, chia sẻ nội dung điện ảnh và hỏi đáp bằng AI. Dữ liệu catalog có thể được nhập/đồng bộ từ TMDB; Gemini được gọi ở phía backend.')
add_heading('1.2. Mục tiêu',2)
for text in ['Xây dựng giao diện tra cứu danh mục phim, xem trang chi tiết và lọc theo từ khóa, năm phát hành, thể loại hoặc thứ tự.','Cho phép thành viên đánh giá phim, quản lý Watchlist, hồ sơ và lịch sử xem.','Hỗ trợ blog điện ảnh với bình luận, lượt thích và quy trình kiểm duyệt bài.','Tích hợp chat tổng quát, hỏi đáp theo phim và gợi ý phim dựa trên sở thích/đánh giá.','Cung cấp công cụ quản trị phim, người dùng và hàng đợi kiểm duyệt.']:bullet(text)
add_heading('1.3. Đối tượng sử dụng',2)
add_table(['Tác nhân','Chức năng theo code hiện tại'],[
 ('Guest','Duyệt phim/bài công khai, đăng ký/đăng nhập và gọi chatbot tổng quát.'),('User','Quản lý hồ sơ và thể loại yêu thích; review, Watchlist, lịch sử, blog, comment, like, chat và recommendation.'),('Admin','Quản lý catalog phim/tài khoản, đồng bộ TMDB, kiểm duyệt blog và xem thống kê theo các route admin.'),('Dịch vụ ngoài','TMDB cung cấp dữ liệu catalog; Gemini xử lý câu hỏi và gợi ý từ backend.')])
add_heading('1.4. Yêu cầu chức năng',2)
add_table(['Mã','Yêu cầu','Tác nhân','Đầu mối code'],[
 ('FR01','Đăng ký/đăng nhập và cấp phiên JWT','Guest/User','auth.routes.js'),('FR02','Xem và cập nhật hồ sơ/sở thích','User','users.routes.js'),('FR03','Tìm kiếm/lọc và xem chi tiết phim','Guest/User','movies.routes.js'),('FR04','Tạo và quản lý review','User','reviews.routes.js'),('FR05','Watchlist và lịch sử xem','User','watchlist.routes.js, movies.routes.js'),('FR06','Đọc/viết blog, bình luận, thích bài','Guest/User','blogs.routes.js'),('FR07','Duyệt/từ chối bài blog','Admin','blogs.routes.js'),('FR08','Chat tổng quát/hỏi đáp theo phim','Guest/User','ai.routes.js, ai.service.js'),('FR09','Gợi ý phim cho tài khoản','User','ai.routes.js'),('FR10','Quản trị phim/user và đồng bộ','Admin','admin.routes.js, tmdb.routes.js')])
add_heading('1.5. Yêu cầu phi chức năng',2)
for text in ['Bảo vệ endpoint cá nhân bằng JWT và kiểm tra quyền Admin/ownership tại backend.','Lưu mật khẩu dạng băm; không đưa API key của TMDB/Gemini vào frontend.','Dùng khóa ngoại, UNIQUE, CHECK và index trong PostgreSQL để duy trì toàn vẹn dữ liệu và hỗ trợ truy vấn thường dùng.','Kiểm tra kích thước dữ liệu ở endpoint; xử lý lỗi dịch vụ ngoài và thời gian chờ.','Giao diện cần phản hồi ở trạng thái đang tải, rỗng và lỗi; hoàn tất kiểm tra responsive trước khi nghiệm thu.']:bullet(text)
add_heading('1.6. Phạm vi và giới hạn',2)
add_text('Báo cáo phản ánh code và nhật ký hiện có, không khẳng định tất cả chức năng đã nghiệm thu trên production. Nhật ký PROGRESS.md ngày 22/11/2026 ghi nhận một số kiểm tra API/cục bộ đã thực hiện; kiểm tra responsive, E2E, gợi ý cá nhân hóa và triển khai production còn được đánh dấu cần làm.')

chapter('CHƯƠNG 2. PHÂN TÍCH VÀ THIẾT KẾ CƠ SỞ DỮ LIỆU')
add_heading('2.1. Nguồn dữ liệu và quy ước',2)
add_text('Cơ sở dữ liệu hiện thực là PostgreSQL. Danh sách dưới đây được trích từ web/backend/db/migrations/001_initial_schema.sql đến 004_user_profile_details.sql. Các thay đổi ALTER TABLE được cộng dồn theo thứ tự migration. Vì vậy, đây là schema trong code; những bảng trong tài liệu cũ không có migration tương ứng không được xem là bảng CSDL hiện tại.')
add_table(['Migration','Nội dung'],[
 ('001_initial_schema.sql','Tạo 16 bảng chính, ENUM, ràng buộc khóa và index.'),('002_movie_catalog.sql','Bổ sung dữ liệu mở rộng TMDB và index cho catalog.'),('003_core_workflows.sql','Bổ sung duyệt blog, quốc gia ISO, thông tin credit và index.'),('004_user_profile_details.sql','Bổ sung bio và location cho người dùng.')])
add_heading('2.2. Danh sách bảng CSDL',2)
add_table(['STT','Tên bảng','Mục đích'],[(i+1,n,roles[n]) for i,n in enumerate(tables)])
add_heading('2.3. Từ điển dữ liệu',2)
add_text('Các kiểu dưới đây giữ nguyên theo DDL PostgreSQL. Ràng buộc khóa ghép/khóa ngoại được ghi ở cột ràng buộc; mỗi bảng dưới đây là bảng nghiệp vụ CSDL, khác với các bảng trình bày trong báo cáo.')
for ti,(name,cols) in enumerate(tables.items()):
 add_heading(f'2.3.{ti+1}. Bảng {name}',3)
 rows=[]
 for col,definition in cols:
  tags=[]
  if re.search(r'PRIMARY KEY',definition,re.I):tags.append('PK')
  if re.search(r'REFERENCES',definition,re.I):
   fm=re.search(r'REFERENCES\s+(\w+)',definition,re.I);tags.append('FK → '+(fm.group(1) if fm else '?'))
  if re.search(r'NOT NULL',definition,re.I):tags.append('NOT NULL')
  if re.search(r'UNIQUE',definition,re.I):tags.append('UNIQUE')
  if re.search(r'CHECK',definition,re.I):tags.append('CHECK')
  if 'DEFAULT' in definition:tags.append('DEFAULT')
  dtype=re.split(r'\s+(?:DEFAULT|NOT NULL|UNIQUE|CHECK|REFERENCES)\b',definition,flags=re.I)[0]
  rows.append((col,dtype,'; '.join(tags) if tags else 'Cho phép NULL',roles[name]))
 add_table(['Cột','Kiểu dữ liệu','Ràng buộc','Ý nghĩa'],rows)
add_heading('2.4. Khóa ghép và ràng buộc tổng hợp',2)
add_text('Một số khóa và quy tắc được khai báo ở cấp bảng hoặc bằng index. Vì vậy chúng không hiện như thuộc tính riêng trong từ điển cột phía trên.')
add_table(['Bảng','Ràng buộc cấp bảng/index'],[
 ('movie_genres','PRIMARY KEY (movie_id, genre_id)'),
 ('user_favorite_genres','PRIMARY KEY (user_id, genre_id)'),
 ('movie_countries','PRIMARY KEY (movie_id, country_id)'),
 ('movie_credits','PRIMARY KEY (movie_id, person_id, credit_role)'),
 ('blog_likes','PRIMARY KEY (post_id, user_id)'),
 ('reviews','UNIQUE (movie_id, user_id); CHECK rating BETWEEN 1 AND 5'),
 ('watchlists','UNIQUE (user_id, movie_id); CHECK status IN (WANT_TO_WATCH, WATCHED)'),
 ('users','UNIQUE username/email; unique index trên lower(username), lower(email)'),
 ('movies, genres, countries, persons, blog_posts','UNIQUE tmdb_id/slug/name/iso_code theo từng cột khai báo trong migration.')])
add_heading('2.5. Quan hệ và toàn vẹn dữ liệu',2)
rels=[]
for child,cols in tables.items():
 for col,definition in cols:
  fm=re.search(r'REFERENCES\s+(\w+)',definition,re.I)
  if fm:rels.append((fm.group(1),child,col))
add_text('Migration hiện định nghĩa các quan hệ FK dưới đây. Những bảng nối biểu diễn quan hệ nhiều-nhiều; blog_comments có quan hệ tự tham chiếu để biểu diễn trả lời. Chính sách ON DELETE CASCADE/SET NULL theo từng cột được ghi trong DDL.')
add_table(['Bảng cha','Bảng con','Cột FK'],rels)
add_text('Các ràng buộc quan trọng gồm: username/email duy nhất không phân biệt hoa thường; mã TMDB duy nhất; điểm review trong 1–5; một review cho một cặp movie/user; một Watchlist item cho một cặp user/movie; blog slug duy nhất; trạng thái bài blog dùng ENUM; status Watchlist bị giới hạn theo CHECK. Các index hỗ trợ tra cứu phim, bài chờ duyệt, review, lịch sử và AI chat.')
placeholder('Hình 2.1. ERD cơ sở dữ liệu CineMind theo migration','Vẽ 16 bảng hiện có, nối đúng các khóa ngoại; không sử dụng ERD từ tài liệu giai đoạn trước.',8)
placeholder('Hình 2.2. Lược đồ kiến trúc triển khai','Sơ đồ code: React/Vite → Express API → PostgreSQL; backend kết nối TMDB và Gemini.',6)

chapter('CHƯƠNG 3. CHỨC NĂNG VÀ LUỒNG API')
add_heading('3.1. Công nghệ thực tế trong repository',2)
add_table(['Thành phần','Công nghệ/đường dẫn','Vai trò'],[
 ('Frontend','React 19, Vite, React Router, CSS','Trang giao diện, điều hướng và gọi API.'),('Backend','Node.js, Express 5','REST API và xử lý nghiệp vụ.'),('Xác thực','bcryptjs, jsonwebtoken','Hash mật khẩu, phát hành và xác thực JWT.'),('Database','PostgreSQL, package pg','Lưu trữ dữ liệu quan hệ; áp dụng migration.'),('Nguồn phim','TMDB service/routes','Tra cứu hoặc đồng bộ metadata phim.'),('AI','Gemini qua ai.service.js','Chat và tạo gợi ý từ danh sách phim có thật.'),('Triển khai','Docker Compose, cấu hình Render','Đóng gói dịch vụ và khai báo triển khai.')])
add_heading('3.2. Danh mục router và API',2)
add_table(['Router','Nghiệp vụ/endpoint tiêu biểu'],[
 ('auth','POST /register, POST /login, GET /me.'),('users','Hồ sơ và sở thích tài khoản.'),('movies','GET danh sách có lọc/phân trang, GET chi tiết, POST ghi lượt xem.'),('genres','Danh mục thể loại.'),('reviews','Thêm/sửa/xóa review phim.'),('watchlist','Danh sách xem cá nhân.'),('blogs','Bài công khai, bài của tôi, tạo/sửa/xóa, comment/like.'),('blogs/admin','Queue và approve/reject blog.'),('ai','POST /chat, POST /recommendations.'),('tmdb','Tìm kiếm/đồng bộ phim.'),('admin','Quản lý phim/user/thống kê.'),('health','Liveness và kết nối DB.')])
add_heading('3.3. Luồng xác thực',2)
for txt in ['Người dùng gửi tên tài khoản/email và mật khẩu đến API.','Backend kiểm tra đầu vào, tra tài khoản bằng truy vấn tham số hóa và so sánh mật khẩu với bcrypt.','Khi đăng nhập thành công, backend ký JWT có thời hạn 7 ngày; middleware dùng token để bảo vệ route.','Đăng ký kiểm tra quy tắc tên đăng nhập/email/mật khẩu, băm mật khẩu cost 12 và ghi users.']:add_text(txt,'List Number')
placeholder('Hình 3.1. Luồng đăng ký/đăng nhập theo auth.routes.js','Có thể chèn sơ đồ sequence hoặc activity do sinh viên vẽ từ luồng mô tả ở mục 3.3.',6)
add_heading('3.4. Luồng tra cứu phim và trang chi tiết',2)
add_text('GET /api/movies hỗ trợ limit/page, từ khóa q, year, genre và sort. Câu truy vấn lọc phim adult=false, kết hợp movies, movie_genres và genres. GET /api/movies/:id trả thông tin phim, thể loại, quốc gia, credits, điểm trung bình cộng đồng và số review. Người dùng đã đăng nhập có thể ghi lịch sử qua POST /:id/views.')
placeholder('Hình 3.2. Luồng tìm kiếm và mở chi tiết phim','Sơ đồ sequence UI → movies.routes.js → PostgreSQL → JSON response.',6)
add_heading('3.5. Luồng đánh giá, Watchlist và blog',2)
add_text('Review được liên kết với movie và user, điểm bị giới hạn 1–5. Watchlist không cho lưu trùng cặp user/movie. Danh sách blog công khai chỉ lấy PUBLISHED. Bài mới yêu cầu tiêu đề tối thiểu 5 ký tự, nội dung 30–50.000 ký tự và mặc định PENDING. Admin duyệt hoặc từ chối; khi User sửa bài đã xuất bản, backend chuyển trạng thái về PENDING. Comment tối đa 3.000 ký tự, comment cha phải thuộc cùng bài. Like sử dụng khóa chính ghép nên một thành viên không thể nhân bản lượt thích.')
placeholder('Hình 3.3. Luồng đăng bài và kiểm duyệt blog','Sơ đồ hoạt động từ tạo bài PENDING đến Admin approve/reject và hiển thị công khai.',7)
add_heading('3.6. Luồng AI và tích hợp ngoài',2)
add_text('Chat tổng quát nhận message tối đa 2.000 ký tự. Nếu request có movieId, backend lấy ngữ cảnh phim và đặt chatType MOVIE_PAGE_QA; nếu không, backend tìm title/person phù hợp từ catalog để gửi context. Recommendations yêu cầu đăng nhập, xếp hạng ứng viên theo thể loại yêu thích và review từ 4 sao, loại phim đã có trong Watchlist rồi gửi danh sách hợp lệ cho Gemini. Nội dung trao đổi được ghi trong ai_chat_history. API key phải giữ ở cấu hình server.')
placeholder('Hình 3.4. Sequence chat/gợi ý AI','Sơ đồ Frontend → ai.routes.js → catalog PostgreSQL → Gemini service → ai_chat_history.',7)
add_heading('3.7. Sitemap theo frontend hiện hành',2)
add_text('Các trang chính trong frontend gồm HomePage, ExplorePage, MovieDetailPage, BlogPages, ProfilePages và AdminPages. Đường dẫn cụ thể cần đối chiếu App.jsx và router hiện hành trước khi chốt sơ đồ sitemap cuối.')
placeholder('Hình 3.5. Sitemap và điều hướng frontend','Vẽ theo App.jsx/React Router thực tế; đánh dấu route công khai, route thành viên, route Admin.',7)

chapter('CHƯƠNG 4. HIỆN THỰC GIAO DIỆN')
add_heading('4.1. Tổ chức frontend',2)
add_text('Frontend được đặt trong web/frontend/src. Các trang chính tách theo nghiệp vụ; components dùng lại các khối phim, review, feedback và cộng đồng; AuthContext duy trì trạng thái xác thực; styles chứa token, typography, layout và CSS trang. API client đặt tại src/api.js.')
add_table(['Mã nguồn','Nội dung'],[
 ('pages/HomePage.jsx','Trang chủ.'),('pages/ExplorePage.jsx','Khám phá và tìm phim.'),('pages/MovieDetailPage.jsx','Thông tin phim và tương tác.'),('pages/BlogPages.jsx','Danh sách, bài chi tiết, tạo/quản lý blog.'),('pages/ProfilePages.jsx','Hồ sơ thành viên.'),('pages/AdminPages.jsx','Giao diện quản trị.'),('contexts/AuthContext.jsx','Trạng thái đăng nhập.'),('api.js, components/','Gọi API và các component dùng lại.')])
for title,detail in [
 ('Hình 4.1. Trang chủ','Chụp trang chủ bản chạy cuối, gồm vùng hero và các danh sách phim.'),('Hình 4.2. Khám phá phim','Chụp bộ lọc/tìm kiếm và kết quả danh sách.'),('Hình 4.3. Chi tiết phim','Chụp poster, thông tin, đánh giá và thao tác Watchlist.'),('Hình 4.4. Blog','Chụp danh sách/chi tiết bài, bình luận và trạng thái duyệt.'),('Hình 4.5. Hồ sơ/Watchlist','Chụp hồ sơ và danh sách cá nhân bằng tài khoản demo.'),('Hình 4.6. Quản trị','Chụp trang quản trị phim, người dùng hoặc queue kiểm duyệt.'),('Hình 4.7. AI','Chụp câu hỏi và trả lời AI đã xác minh.'),('Hình 4.8. Điện thoại','Chụp một luồng chính ở chiều rộng di động.')]:placeholder(title,detail,6)

chapter('CHƯƠNG 5. KẾT QUẢ, KIỂM TRA VÀ ĐÁNH GIÁ')
add_heading('5.1. Kết quả được ghi nhận',2)
add_text('Các trạng thái dưới đây dựa trên PROGRESS.md cập nhật 22/11/2026, không phải kết quả kiểm thử mới trong phiên soạn báo cáo.')
add_table(['Hạng mục','Ghi nhận','Trạng thái'],[
 ('Build frontend','Vite build thành công.','Đã ghi nhận'),('Docker/PostgreSQL','Compose chạy; DB khỏe; API báo database connected.','Đã ghi nhận'),('Giao diện/API local','Trang cục bộ HTTP 200; frontend proxy nhận dữ liệu phim.','Đã ghi nhận'),('Auth/profile','API đăng ký/JWT, hồ sơ, sở thích, đổi mật khẩu được kiểm tra.','Đã ghi nhận'),('Nghiệp vụ phim','Watchlist, review, lịch sử được kiểm tra qua API.','Đã ghi nhận'),('Blog','Bài viết, bình luận, like, kiểm duyệt cơ bản được kiểm tra qua API.','Đã ghi nhận'),('Chat AI','HTTP 200 và câu trả lời tiếng Việt; luồng catalog context được rà.','Đã ghi nhận'),('Gợi ý cá nhân hóa','Còn cần kiểm tra sau đăng nhập.','Còn mở'),('Responsive/E2E','Rà soát giao diện và E2E còn đang làm.','Còn mở'),('Production','Neon/Render và hậu kiểm production chưa hoàn tất theo nhật ký.','Còn mở')])
add_heading('5.2. Các điểm cần hoàn thiện',2)
for txt in ['Hoàn tất kiểm tra từ đầu đến cuối trên giao diện và kích thước điện thoại.','Xác minh recommendation với tài khoản có sở thích, review và catalog đủ dữ liệu.','Cấu hình database production, triển khai frontend/backend và kiểm tra migrations, CORS, secrets, quyền truy cập.','Chụp ảnh giao diện và ghi lại dữ liệu thử, bước thực hiện, kết quả thực tế cho từng luồng.','Đối chiếu sitemap, ERD và các sơ đồ luồng với phiên bản code sẽ bàn giao.']:bullet(txt)
add_heading('5.3. Nhận xét',2)
add_text('Codebase đã có các thành phần để chạy ứng dụng web cục bộ và các route nghiệp vụ chính. Migration là căn cứ xác định 16 bảng CSDL; tài liệu thiết kế trước đây có thể khác với schema cuối và không nên dùng làm sơ đồ kết quả. Báo cáo cần cập nhật ảnh chụp sau khi hoàn tất kiểm tra giao diện và triển khai.')

chapter('KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN')
add_text('CineMind kết hợp quản lý catalog phim, đánh giá, Watchlist, blog và hỗ trợ AI trong kiến trúc React, Express và PostgreSQL. Báo cáo đã mô tả schema theo các migration hiện có, gồm 16 bảng cùng các quan hệ khóa ngoại, và tổng hợp chức năng theo router/frontend. Nhật ký dự án ghi nhận hệ thống cục bộ và một số API đã được kiểm tra; responsive, E2E, recommendation và production còn cần hoàn tất.')
add_text('Hướng tiếp theo là hoàn tất kiểm thử trên UI, triển khai môi trường production an toàn, xác minh mọi luồng theo tài khoản Guest/User/Admin, sau đó chụp ảnh và cập nhật sơ đồ cuối đúng phiên bản code bàn giao.')
chapter('TÀI LIỆU THAM KHẢO')
for ref in [
 '[1] Trường Đại học Nam Cần Thơ, Kế hoạch Đồ án 2 CNTT, học kỳ 1 năm học 2026–2027.',
 '[2] Repository CineMind, web/backend/db/migrations/001_initial_schema.sql–004_user_profile_details.sql.',
 '[3] Repository CineMind, web/backend/src/routes, services, middleware và server.js.',
 '[4] Repository CineMind, web/frontend/src/pages, components, contexts và App.jsx.',
 '[5] Repository CineMind, README.md, web/backend/README.md, PROGRESS.md (cập nhật 22/11/2026).',
 '[6] Repository CineMind, documents/CineMind_AI_Build_Spec.md và documents/cinemind_project_context.md.'
]:add_text(ref,'List Paragraph')

# Replace bibliography refs in the original final section above are removed; populate table/figure lists without page numbers.
# Ensure abbreviations header spelling matches the template request, and update core properties.
if abbr.rows[0].cells[1].text.lower().startswith('giái'):abbr.rows[0].cells[1].text='Giải thích'
d.core_properties.title='Báo cáo Đồ án 2 CineMind'
d.core_properties.author='Tăng Thiện Thanh'
d.core_properties.subject='Báo cáo phân tích, thiết kế và hiện thực theo code hiện hành'
d.core_properties.comments='Tạo theo mẫu Đồ án 1 do người dùng cung cấp; các tên giảng viên để trống.'
d.save(out)
# Validate source file was not changed.
assert sha256(source.read_bytes()).hexdigest()==orig_hash
print('OUTPUT',out,'SIZE',out.stat().st_size,'sections',len(d.sections),'tables',len(d.tables),'figures',len(d.inline_shapes),'db_tables',len(tables),'placeholders',len(d._element.body.xpath('.//w:tc[.//w:t[contains(.,"CHỪA CHỖ CHÈN ẢNH")]]')))
