# Read the text in images with the OCR built into Windows 10/11 (no download, no internet).
# usage: powershell -NoProfile -ExecutionPolicy Bypass -File ocr_windows.ps1 <image path> [<image path> ...]
# Prints the recognized lines of each image as UTF-8, with a line "=====BONDHU-NEXT=====" between images,
# so several cleaned-up versions of one photo can be read in a single run (starting PowerShell is the slow part).
# Windows only has the languages installed in Settings > Language. Set BONDHU_OCR_LANG to pick one.
param([Parameter(ValueFromRemainingArguments = $true)][string[]]$Paths)
$ErrorActionPreference = "Stop"
[Console]::OutputEncoding = [Text.Encoding]::UTF8
Add-Type -AssemblyName System.Runtime.WindowsRuntime
$null = [Windows.Storage.StorageFile, Windows.Storage, ContentType = WindowsRuntime]
$null = [Windows.Media.Ocr.OcrEngine, Windows.Foundation, ContentType = WindowsRuntime]
$null = [Windows.Graphics.Imaging.BitmapDecoder, Windows.Graphics, ContentType = WindowsRuntime]
$asTask = [System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object {
    $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' } | Select-Object -First 1
function Wait-Op($op, [Type]$type) { $t = $asTask.MakeGenericMethod($type).Invoke($null, @($op)); $t.Wait(-1) | Out-Null; $t.Result }
Add-Type -AssemblyName System.Drawing
$engine = $null
if ($env:BONDHU_OCR_LANG) { $engine = [Windows.Media.Ocr.OcrEngine]::TryCreateFromLanguage([Windows.Globalization.Language]::new($env:BONDHU_OCR_LANG)) }
if (-not $engine) { $engine = [Windows.Media.Ocr.OcrEngine]::TryCreateFromUserProfileLanguages() }
$first = $true
foreach ($Path in $Paths) {
    if (-not $first) { "=====BONDHU-NEXT=====" }
    $first = $false
    $tmp = $null
    try {
        # Small screenshots read badly (an "=" gets lost): blow them up to about 2000 px wide first.
        $src = [Drawing.Image]::FromFile($Path)
        if ($src.Width -lt 1800) {
            $k = [Math]::Min(4.0, 2000.0 / $src.Width)
            $big = New-Object Drawing.Bitmap ([int]($src.Width * $k)), ([int]($src.Height * $k))
            $g = [Drawing.Graphics]::FromImage($big); $g.InterpolationMode = 'HighQualityBicubic'
            $g.Clear([Drawing.Color]::White); $g.DrawImage($src, 0, 0, $big.Width, $big.Height); $g.Dispose()
            $tmp = Join-Path ([IO.Path]::GetTempPath()) ("bondhu-ocr-" + [Guid]::NewGuid().ToString("N") + ".png")
            $big.Save($tmp, [Drawing.Imaging.ImageFormat]::Png); $big.Dispose()
        }
        $src.Dispose()
        $read = if ($tmp) { $tmp } else { $Path }
        $file = Wait-Op ([Windows.Storage.StorageFile]::GetFileFromPathAsync($read)) ([Windows.Storage.StorageFile])
        $stream = Wait-Op ($file.OpenAsync([Windows.Storage.FileAccessMode]::Read)) ([Windows.Storage.Streams.IRandomAccessStream])
        $decoder = Wait-Op ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($stream)) ([Windows.Graphics.Imaging.BitmapDecoder])
        $bitmap = Wait-Op ($decoder.GetSoftwareBitmapAsync()) ([Windows.Graphics.Imaging.SoftwareBitmap])
        if ($bitmap.PixelWidth -le [Windows.Media.Ocr.OcrEngine]::MaxImageDimension -and $bitmap.PixelHeight -le [Windows.Media.Ocr.OcrEngine]::MaxImageDimension) {
            $result = Wait-Op ($engine.RecognizeAsync($bitmap)) ([Windows.Media.Ocr.OcrResult])
            $result.Lines | ForEach-Object { $_.Text }
        }
        $stream.Dispose()
    } catch { }
    finally { if ($tmp) { Remove-Item $tmp -ErrorAction SilentlyContinue } }
}
