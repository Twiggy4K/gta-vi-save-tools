param()
$ErrorActionPreference='Stop'
$root=Split-Path $PSScriptRoot -Parent
$desktop=Join-Path $root 'desktop'
$csc=Join-Path $env:WINDIR 'Microsoft.NET\Framework64\v4.0.30319\csc.exe'
if(-not(Test-Path -LiteralPath $csc)){throw 'The Windows .NET Framework compiler is required for building from source'}
Add-Type -AssemblyName System.Drawing
$image=[Drawing.Bitmap]::new(64,64);$graphics=[Drawing.Graphics]::FromImage($image)
try {
 $graphics.SmoothingMode='AntiAlias';$graphics.Clear([Drawing.Color]::FromArgb(23,19,35))
 $font=[Drawing.Font]::new('Bahnschrift',25,[Drawing.FontStyle]::Bold)
 $brush=[Drawing.SolidBrush]::new([Drawing.Color]::FromArgb(194,165,255))
 $pen=[Drawing.Pen]::new([Drawing.Color]::FromArgb(237,181,151),3)
 try{$graphics.DrawString('SW',$font,$brush,1,12);$graphics.DrawLine($pen,10,53,53,53)}finally{$font.Dispose();$brush.Dispose();$pen.Dispose()}
 $icon=[Drawing.Icon]::FromHandle($image.GetHicon());$stream=[IO.File]::Create((Join-Path $desktop 'workbench.ico'))
 try{$icon.Save($stream)}finally{$stream.Dispose()}
}finally{$graphics.Dispose();$image.Dispose()}
$argsList=@('/nologo','/target:winexe','/platform:x64',('/win32icon:'+(Join-Path $desktop 'workbench.ico')),('/out:'+(Join-Path $desktop 'StoryWorkbench.exe')),'/reference:System.dll','/reference:System.Core.dll','/reference:System.Drawing.dll','/reference:System.Windows.Forms.dll',('/reference:'+(Join-Path $desktop 'Microsoft.Web.WebView2.Core.dll')),('/reference:'+(Join-Path $desktop 'Microsoft.Web.WebView2.WinForms.dll')),(Join-Path $desktop 'StoryWorkbench.cs'))
& $csc @argsList
if($LASTEXITCODE -ne 0){throw 'Desktop build failed'}
Write-Output (Join-Path $desktop 'StoryWorkbench.exe')
