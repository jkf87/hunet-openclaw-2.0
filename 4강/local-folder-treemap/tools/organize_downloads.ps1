param()
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName Microsoft.VisualBasic
$root = Join-Path $env:USERPROFILE 'Downloads'
$reportPath = Join-Path $env:TEMP 'oc_organize_report.json'
$scanPath = Join-Path $env:TEMP 'oc_treemap_scan.json'
$skipFiles = @('폴더트리맵.html','desktop.ini')
$skipDirs = @('.openclaw','.git','node_modules','__pycache__','.vscode','.idea','venv','.venv','__MACOSX')

function Test-SkipRel([string]$rel) {
  $parts = $rel.Split([char]92)
  for ($i = 0; $i -lt $parts.Length - 1; $i++) { if ($skipDirs -contains $parts[$i]) { return $true } }
  return $false
}

$catMap = @{
  '설치·실행'  = @('exe','msi','msix','appx','dmg','apk','pkg','deb','rpm','scr')
  '문서'      = @('hwp','hwpx','pdf','doc','docx','xls','xlsx','ppt','pptx','txt','md','csv','rtf','epub')
  '이미지'    = @('jpg','jpeg','png','gif','webp','bmp','svg','heic','heif','tif','tiff','ico','psd')
  '동영상'    = @('mp4','mkv','avi','mov','wmv','flv','webm','m4v','mpg','mpeg','ts')
  '오디오'    = @('mp3','wav','flac','m4a','ogg','wma','aac','mid')
  '압축'      = @('zip','rar','7z','tar','gz','bz2','xz','zst','iso','cab')
  '코드·개발' = @('js','ts','html','htm','css','py','java','c','cpp','cs','go','rs','rb','php','sh','ps1','bat','cmd','json','xml','yml','yaml','toml','ini','conf','log','sql','ipynb')
}
$catOf = @{}
foreach ($kv in $catMap.GetEnumerator()) { foreach ($e in $kv.Value) { $catOf[$e] = $kv.Key } }
function Get-Cat([string]$name) {
  $i = $name.LastIndexOf('.')
  if ($i -le 0 -or $i -eq $name.Length - 1) { return '기타' }
  $e = $name.Substring($i + 1).ToLower()
  if ($catOf.ContainsKey($e)) { return $catOf[$e] }
  return '기타'
}

function Get-Items() {
  @(Get-ChildItem -LiteralPath $root -Recurse -Force -File -ErrorAction SilentlyContinue | Where-Object { $skipFiles -notcontains $_.Name } | ForEach-Object {
    $rel = $_.FullName.Substring($root.Length + 1)
    [PSCustomObject]@{ rel = $rel; full = $_.FullName; name = $_.Name; size = $_.Length; fi = $_ }
  })
}

$items = Get-Items

# ---- 1) exact duplicates (>= 1MB) -> Recycle Bin
$cand = @($items | Where-Object { $_.size -ge 1048576 -and -not (Test-SkipRel $_.rel) })
$dupRemoved = @()
$sizeGroups = @($cand | Group-Object -Property size | Where-Object { $_.Count -gt 1 })
foreach ($g in $sizeGroups) {
  $hashed = @()
  foreach ($m in @($g.Group)) {
    try { $h = (Get-FileHash -LiteralPath $m.full -Algorithm MD5).Hash } catch { $h = $null }
    if ($h) { $hashed += [PSCustomObject]@{ name = $m.name; rel = $m.rel; full = $m.full; size = $m.size; h = $h } }
  }
  $hashGroups = @($hashed | Group-Object -Property h | Where-Object { $_.Count -gt 1 })
  foreach ($x in $hashGroups) {
    $sorted = @($x.Group | Sort-Object -Property @{Expression = { if ($_.name -like '* ([0-9])*') { 1 } else { 0 } }}, @{Expression = { $_.rel.Split([char]92).Count }}, @{Expression = { $_.rel.Length }})
    $keep = $sorted[0]
    foreach ($dup in @($sorted | Select-Object -Skip 1)) {
      try {
        [Microsoft.VisualBasic.FileIO.FileSystem]::DeleteFile($dup.full, 'OnlyErrorDialogs', 'SendToRecycleBin')
        $dupRemoved += [PSCustomObject]@{ path = $dup.rel.Replace([char]92, [char]47); size = $dup.size; kept = $keep.rel.Replace([char]92, [char]47) }
      } catch {}
    }
  }
}

$items = Get-Items

# ---- 2) usage-frequency score per category (recency-weighted)
$now = Get-Date
$catScore = @{}
foreach ($it in $items) {
  $last = $it.fi.LastWriteTime
  if ($it.fi.LastAccessTime -gt $last) { $last = $it.fi.LastAccessTime }
  if ($it.fi.CreationTime -gt $last) { $last = $it.fi.CreationTime }
  $days = ($now - $last).TotalDays
  if ($days -lt 0) { $days = 0 }
  $c = Get-Cat $it.name
  if (-not $catScore.ContainsKey($c)) { $catScore[$c] = 0.0 }
  $catScore[$c] = $catScore[$c] + (120 / (120 + $days))
}
$rank = @($catScore.GetEnumerator() | Sort-Object -Property Value -Descending)
$numbering = @{}
$i = 1
foreach ($r in $rank) { $numbering[$r.Key] = ('{0:D2}' -f $i); $i = $i + 1 }

# ---- 3) renumber existing category folders to match current ranking (swap-safe)
$tmpRenames = @()
foreach ($d in @(Get-ChildItem -LiteralPath $root -Force -Directory)) {
  if ($d.Name -like '[0-9][0-9]_*') {
    $cat = $d.Name.Substring(3)
    $desired = $numbering[$cat]
    if ($desired -and (($desired + '_' + $cat) -ne $d.Name)) {
      Rename-Item -LiteralPath $d.FullName -NewName ('__tmp_' + $cat)
      $tmpRenames += [PSCustomObject]@{ cat = $cat }
    }
  }
}
foreach ($tr in $tmpRenames) {
  $desired = $numbering[$tr.cat]
  if ($desired) { Rename-Item -LiteralPath (Join-Path $root ('__tmp_' + $tr.cat)) -NewName ($desired + '_' + $tr.cat) }
}

# ---- 4) move top-level items into numbered category folders
$catDirs = @{}
function Ensure-CatDir([string]$cat) {
  if ($catDirs.ContainsKey($cat)) { return $catDirs[$cat] }
  $num = $numbering[$cat]
  if (-not $num) { $num = '99' }
  $dirName = $num + '_' + $cat
  $dirPath = Join-Path $root $dirName
  if (-not (Test-Path -LiteralPath $dirPath)) {
    $found = Get-ChildItem -LiteralPath $root -Force -Directory | Where-Object { $_.Name -like ('[0-9][0-9]_' + $cat) } | Select-Object -First 1
    if ($found) { $dirPath = $found.FullName }
    else { New-Item -ItemType Directory -Path $dirPath | Out-Null }
  }
  $catDirs[$cat] = $dirPath
  return $dirPath
}
function Get-FreeDest([string]$destDir, [string]$name) {
  $dest = Join-Path $destDir $name
  if (-not (Test-Path -LiteralPath $dest)) { return $dest }
  $b = [IO.Path]::GetFileNameWithoutExtension($name)
  $e = [IO.Path]::GetExtension($name)
  $k = 1
  while ($true) {
    $dest = Join-Path $destDir ($b + ' (' + $k + ')' + $e)
    if (-not (Test-Path -LiteralPath $dest)) { return $dest }
    $k = $k + 1
  }
}
$moves = @()
$moveFails = @()
$top = @(Get-ChildItem -LiteralPath $root -Force | Where-Object { $_.Name -ne '.openclaw' })
foreach ($t in $top) {
  if ($t.PSIsContainer) {
    if ($t.Name -like '[0-9][0-9]_*') { continue }
    if ($catMap.ContainsKey($t.Name) -or $t.Name -eq '기타' -or $t.Name.StartsWith('__tmp_')) { continue }
    $catBytes = @{}
    $subFiles = @(Get-ChildItem -LiteralPath $t.FullName -Recurse -Force -File -ErrorAction SilentlyContinue | Where-Object { $skipFiles -notcontains $_.Name })
    foreach ($sf in $subFiles) {
      $srel = $sf.FullName.Substring($root.Length + 1)
      if (Test-SkipRel $srel) { continue }
      $c = Get-Cat $sf.Name
      if (-not $catBytes.ContainsKey($c)) { $catBytes[$c] = [long]0 }
      $catBytes[$c] = $catBytes[$c] + $sf.Length
    }
    $cat = '기타'
    if ($catBytes.Count -gt 0) {
      $best = @($catBytes.GetEnumerator() | Sort-Object -Property Value -Descending)[0]
      $cat = $best.Key
    }
    $dest = Get-FreeDest (Ensure-CatDir $cat) $t.Name
    try {
      Move-Item -LiteralPath $t.FullName -Destination $dest
      $moves += [PSCustomObject]@{ from = $t.Name; to = $dest.Substring($root.Length + 1).Replace([char]92, [char]47); kind = 'folder'; cat = $cat }
    } catch { $moveFails += $t.Name }
  } else {
    if ($skipFiles -contains $t.Name) { continue }
    $cat = Get-Cat $t.Name
    $dest = Get-FreeDest (Ensure-CatDir $cat) $t.Name
    try {
      Move-Item -LiteralPath $t.FullName -Destination $dest
      $moves += [PSCustomObject]@{ from = $t.Name; to = $dest.Substring($root.Length + 1).Replace([char]92, [char]47); kind = 'file'; cat = $cat }
    } catch { $moveFails += $t.Name }
  }
}

# ---- 5) final scan + report
$finalScan = @(Get-ChildItem -LiteralPath $root -Recurse -Force -File -ErrorAction SilentlyContinue | Where-Object { $skipFiles -notcontains $_.Name } | ForEach-Object { [PSCustomObject]@{ p = $_.FullName.Substring($root.Length + 1).Replace([char]92, [char]47); s = $_.Length } })
[IO.File]::WriteAllText($scanPath, (ConvertTo-Json -InputObject $finalScan -Compress), (New-Object System.Text.UTF8Encoding($false)))
$report = [PSCustomObject]@{
  files = @($finalScan).Count
  totalBytes = [long](@($finalScan) | Measure-Object -Property s -Sum).Sum
  dupCount = @($dupRemoved).Count
  dupBytes = [long](@($dupRemoved) | Measure-Object -Property size -Sum).Sum
  moveCount = @($moves).Count
  moveFails = $moveFails
  numbering = $numbering
  dupRemoved = $dupRemoved
  moves = $moves
}
[IO.File]::WriteAllText($reportPath, (ConvertTo-Json -InputObject $report -Depth 6 -Compress), (New-Object System.Text.UTF8Encoding($false)))
'ORGANIZE_OK files=' + @($finalScan).Count + ' moves=' + @($moves).Count + ' fails=' + @($moveFails).Count + ' dup=' + @($dupRemoved).Count + ' dupBytes=' + $report.dupBytes
