$ErrorActionPreference = "Stop"
Add-Type -AssemblyName System.Runtime.WindowsRuntime
[Windows.Media.Ocr.OcrEngine, Windows.Foundation, ContentType=WindowsRuntime] | Out-Null
[Windows.Graphics.Imaging.BitmapDecoder, Windows.Foundation, ContentType=WindowsRuntime] | Out-Null
[Windows.Storage.Streams.InMemoryRandomAccessStream, Windows.Foundation, ContentType=WindowsRuntime] | Out-Null
$method = [System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object {
    $_.Name -eq 'AsTask' -and $_.IsGenericMethod -and $_.GetParameters().Count -eq 1 -and $_.GetGenericArguments().Count -eq 1
} | Select-Object -First 1
function Wait-WinOperation($operation, $type) {
    $task = $method.MakeGenericMethod($type).Invoke($null, @($operation))
    $task.GetAwaiter().GetResult()
}
$lang = [Windows.Media.Ocr.OcrEngine]::AvailableRecognizerLanguages | Where-Object LanguageTag -like 'en-*' | Select-Object -First 1
if (!$lang) { throw 'Install English OCR in Windows Language options' }
$engine = [Windows.Media.Ocr.OcrEngine]::TryCreateFromLanguage($lang)
while ($line = [Console]::ReadLine()) {
    $stream = [Windows.Storage.Streams.InMemoryRandomAccessStream]::new()
    $writer = [System.IO.WindowsRuntimeStreamExtensions]::AsStreamForWrite($stream)
    try {
        $bytes = [Convert]::FromBase64String($line)
        $writer.Write($bytes,0,$bytes.Length)
        $writer.Flush()
        $stream.Seek(0)
        $decoder = Wait-WinOperation ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($stream)) ([Windows.Graphics.Imaging.BitmapDecoder])
        $bitmap = Wait-WinOperation ($decoder.GetSoftwareBitmapAsync()) ([Windows.Graphics.Imaging.SoftwareBitmap])
        try {
            $result = Wait-WinOperation ($engine.RecognizeAsync($bitmap)) ([Windows.Media.Ocr.OcrResult])
            $rows = @(foreach ($row in $result.Lines) {
                $left = $bitmap.PixelWidth
                $top = $bitmap.PixelHeight
                $right = $bottom = 0
                foreach ($word in $row.Words) {
                    $r = $word.BoundingRect
                    $left = [Math]::Min([double]$left,[double]$r.X)
                    $top = [Math]::Min([double]$top,[double]$r.Y)
                    $right = [Math]::Max([double]$right,[double]($r.X+$r.Width))
                    $bottom = [Math]::Max([double]$bottom,[double]($r.Y+$r.Height))
                }
                @{'text'=$row.Text; 'x'=$left/$bitmap.PixelWidth; 'y'=$top/$bitmap.PixelHeight;
                  'right'=$right/$bitmap.PixelWidth; 'bottom'=$bottom/$bitmap.PixelHeight}
            })
            $json = ConvertTo-Json -InputObject $rows -Compress
            [Console]::WriteLine([Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes($json)))
        } finally { $bitmap.Dispose() }
    } finally { $writer.Dispose(); $stream.Dispose() }
}
