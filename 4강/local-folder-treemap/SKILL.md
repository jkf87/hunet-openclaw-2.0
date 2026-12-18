---
name: local-folder-treemap
description: Folder-to-treemap HTML (트리맵): scan a local folder, embed data in one offline file, verify it; optionally organize the folder (classify by type, send exact duplicates to the recycle bin, usage-based 01-99 numbering) and schedule it daily.
---

# Local folder treemap HTML + organizer

Produce one self-contained HTML file: a canvas squarified treemap where area = file size, color = category, folders zoom on click, with breadcrumb, search, a min-size filter, and a cleanup mode. It must open offline (file://) in Chrome/Edge with Korean names and paths intact.

## Scan
- One PowerShell pass: `Get-ChildItem -LiteralPath $root -Recurse -Force -File` → items `@{p=<relative path with / separators>; s=<bytes>}`; serialize with `ConvertTo-Json -InputObject $items -Compress` and write UTF-8 without BOM to %TEMP%. Exclude the output HTML itself from the scan.

## Embed
- Keep placeholders in the template (`__TREEMAP_DATA__`, `__ROOT_NAME__`, `__ROOT_PATH__`, `__SCAN_TIME__`) and replace them in PowerShell.
- Before injecting the JSON into the inline `<script>`, replace every `</` with `<\/` in the JSON text; otherwise a name containing `</script>`-like text terminates the script block.
- Quote scalar placeholders with `ConvertTo-Json -InputObject <string> -Compress`; write the final HTML as UTF-8 without BOM (Korean-safe).
- Korean .ps1 files must be saved as UTF-8 **with BOM**, or Windows PowerShell 5.1 misreads them and folder names corrupt.

## Verify
- Read the head of the final file: success = starts with `<!DOCTYPE html>` and no placeholder remains. A limited file read may report the result as truncated while still returning the real content — judge on content, not the wrapper.
- Cross-check the HTML stats line against the scan's file count and total bytes.

## Duplicates (only when the user asks)
- Consider only plausible files: size ≥ 1 MB, group by exact size first, then MD5 (`Get-FileHash`) within same-size groups; equal hash = exact copy.
- Keep the original-named file (no `(n)` copy suffix, shortest path); move the rest with `[Microsoft.VisualBasic.FileIO.FileSystem]::DeleteFile($path,'OnlyErrorDialogs','SendToRecycleBin')` — never permanent-delete user files.
- Exclude `.git/`, `node_modules/`, and agent-state dirs (e.g. `.openclaw/`) from dedup.
- Never auto-delete same-size-but-different-hash or different-version files; list them for the user to decide.
- After deleting, re-scan and re-inject so the HTML reflects the cleaned state; report bytes freed and that deletions are recoverable from the recycle bin.

## Organizer (tools/organize_downloads.ps1)
- Classify top-level items into numbered category folders `NN_카테고리` by extension (설치·실행 / 문서 / 이미지 / 동영상 / 오디오 / 압축 / 코드·개발 / 기타). Existing project folders move whole, inner structure preserved; depth stays ≤ 3 (`분류/폴더/파일`).
- Numbering = usage-frequency rank: per-category sum of `120/(120+days since last use)` over file timestamps; renumber existing folders swap-safely (rename to temp names first).
- Idempotent: safe to run repeatedly; it also rewrites the scan JSON so the injector can refresh the HTML.

## Daily automation
- Register a cron job (e.g. 09:00 Asia/Seoul) whose payload is a plain script that runs the organizer then the injector — no model turn needed; it reports moves/dups/treemap bytes to the chat.

## Success
- The HTML opens directly from disk; stats match the scan; no placeholders remain; deletions sit in the recycle bin and are reported.
