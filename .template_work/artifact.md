# Template execution contract

## Reference integrity
- Reference: `C:\Users\slend\Downloads\1014863815-Mẫu-đồ-an-1-2025.docx`
- SHA-256: `709707dc98ae85601dbf442db63d359b6baee914cc23348fc3ed847cb70453a0`; 79,086 bytes.
- It remains read-only. Output will be a new DOCX under the project workspace.
- Render attempt failed: the current bundled document renderer could not find `soffice.exe`; no page count or visual comparison can be established.

## Page and section system
- Five section definitions, all Letter portrait 8.5 x 11 in, 1 in margins, 0.5 in header/footer distances, all NEW_PAGE section starts.
- Section breaks occur around cover, preliminaries/reviewer pages, and front matter. Keep source section boundaries and linked headers/footers.
- Preserve first cover / inner cover, acknowledgments, student pledge, reviewer/comment pages, table of contents, table/figure lists, abbreviations, and reference ordering.
- Existing cover project title and front-cover student name/ID already match. Inner cover has a conflicting ID (261205); replace with 235985. Remove professor names and dates from example content. Leave instructor/reviewer name slots blank.

## Typography and recurring elements
- Normal: Times New Roman 13 pt, ~1.08 line spacing, 8 pt after.
- Heading 1: 16 pt bold, 24 pt before; Heading 2: 14 pt bold, 10 pt before; Caption: 9 pt bold.
- Preserve these styles, run properties, title alignment, decorative spacing, logo/media and template footer/header parts.
- Existing abbreviation table has a header and 4 data rows; reuse and extend with current project abbreviations.

## Content slots and interpretation
- Text inside the supplied sample is example material, not instructions for report content: replace sample acknowledgments, sample teacher names, old date, wrong student ID, placeholder contents, stale table/figure names and unrelated reference items.
- Add report chapters derived from current source code. Migrations 001–004 are the schema source of truth; current project has 16 PostgreSQL tables. Routes/services/components and PROGRESS.md supply function/implementation evidence.
- Teacher names remain blank as requested earlier.
- For every diagram/screenshot location, insert an outlined blank image frame with a descriptive instruction; do not embed old phase diagrams or fabricated product screenshots.
- Add data dictionary tables for all 16 current SQL tables, with fields/types/constraints parsed from migrations.
- Use dynamic Word TOC field, enable updateFields, and refresh table/figure lists without invented page numbers.

## Preservation and fidelity gate
- Keep template original unchanged; deliver a derivative file.
- Preserve 5 section definitions, logo/media, styles, numbering/theme, and body-frontmatter formatting where practical.
- Check saved DOCX package integrity, names/ID/blank instructors, actual database table names, and placeholder count.
- Visual inspection is required but blocked on this host because the bundled LibreOffice renderer is unavailable; disclose this limitation.
