param(
  [string]$RootPath = '',
  [string]$ScanPath = ''
)
$ErrorActionPreference = 'Stop'
# 폴더 트리맵 주입기: 스캔 JSON을 템플릿에 넣어 단일 HTML 생성
# 사용: .\inject_treemap.ps1 [-RootPath "D:\자료"] [-ScanPath "...\oc_treemap_scan.json"]
if (-not $RootPath) { $RootPath = Join-Path $env:USERPROFILE 'Downloads' }
if (-not $ScanPath) { $ScanPath = Join-Path $env:TEMP 'oc_treemap_scan.json' }
$tpl = Join-Path $PSScriptRoot 'treemap_template.html'
$final = Join-Path $RootPath '폴더트리맵.html'
if (-not (Test-Path -LiteralPath $ScanPath)) { throw 'SCAN_JSON_MISSING - organize_downloads.ps1 를 먼저 실행하세요' }
if (-not (Test-Path -LiteralPath $tpl)) { throw 'TEMPLATE_MISSING - treemap_template.html 이 스크립트와 같은 폴더에 있어야 합니다' }
$data = [IO.File]::ReadAllText($ScanPath).TrimStart([char]0xFEFF)
# 임베드 함정: JSON 안의 닫는 태그 문자열은 역슬래시 이스케이프해야 인라인 script 가 살아남는다
$bs = [string][char]92
$data = $data.Replace('</', ('<' + $bs + '/'))
$tplText = [IO.File]::ReadAllText($tpl)
if (-not $tplText.Contains('__TREEMAP_DATA__')) { throw 'TEMPLATE_PLACEHOLDER_MISSING' }
$nameJ = ConvertTo-Json -InputObject (Split-Path $RootPath -Leaf) -Compress
$pathJ = ConvertTo-Json -InputObject $RootPath -Compress
$timeJ = ConvertTo-Json -InputObject (Get-Date -Format 'yyyy-MM-dd HH:mm') -Compress
$html = $tplText.Replace('__TREEMAP_DATA__', $data).Replace('__ROOT_NAME__', $nameJ).Replace('__ROOT_PATH__', $pathJ).Replace('__SCAN_TIME__', $timeJ)
# 최종 HTML 은 UTF-8 no BOM (한글 안전)
[IO.File]::WriteAllText($final, $html, (New-Object System.Text.UTF8Encoding($false)))
'TREEMAP_OK bytes=' + (Get-Item -LiteralPath $final).Length
