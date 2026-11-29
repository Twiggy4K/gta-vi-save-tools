param([Parameter(Mandatory=$true)][string]$OutputDirectory)
$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.IO.Compression.FileSystem
$root=Split-Path $PSScriptRoot -Parent
$out=[IO.Path]::GetFullPath($OutputDirectory)
if($out -eq $root -or $out.StartsWith($root.TrimEnd('\')+'\',[StringComparison]::OrdinalIgnoreCase)){throw 'Package outside the app folder'}
[void][IO.Directory]::CreateDirectory($out)
$target=Join-Path $out 'GTA6-Story-Workbench-0.11.0-desktop-preview.3-Windows-x64-GPL.zip'
$files=@(Get-ChildItem -LiteralPath $root -Recurse -File -Force | Where-Object {
    $rel=$_.FullName.Substring($root.Length+1).Replace('\','/')
    $rel -notmatch '(^|/)(\.git|private-workbench|data|__pycache__|build_out|dist|\.venv)/' -and $rel -notmatch '^assets/' -and $rel -ne 'scripts/sign_release.py' -and $_.Extension -notin @('.pyc','.log')
})
$stream=[IO.File]::Open($target,[IO.FileMode]::CreateNew)
$zip=[IO.Compression.ZipArchive]::new($stream,[IO.Compression.ZipArchiveMode]::Create)
try { foreach($file in $files){
    $name=$file.FullName.Substring($root.Length+1).Replace('\','/')
    [IO.Compression.ZipFileExtensions]::CreateEntryFromFile($zip,$file.FullName,$name,[IO.Compression.CompressionLevel]::Optimal)|Out-Null
} } finally {$zip.Dispose();$stream.Dispose()}
$hash=(Get-FileHash -LiteralPath $target).Hash.ToLowerInvariant()
[IO.File]::WriteAllText((Join-Path $out 'SHA256SUMS.txt'),($hash+'  '+[IO.Path]::GetFileName($target)+"`n"))
Write-Output $target
