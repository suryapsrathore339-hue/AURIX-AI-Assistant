# AURIX local synthesis helper. Reads JSON data only, never executes input.
# No playback: Python controls when audio begins, enabling safe fallback.
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
$utf8 = [System.Text.UTF8Encoding]::new($false)
[Console]::InputEncoding = $utf8
[Console]::OutputEncoding = $utf8
$synth = $null
try {
    Add-Type -AssemblyName System.Runtime.WindowsRuntime
    $SynthType = [Windows.Media.SpeechSynthesis.SpeechSynthesizer, Windows.Media.SpeechSynthesis, ContentType=WindowsRuntime]
    $StreamType = [Windows.Media.SpeechSynthesis.SpeechSynthesisStream, Windows.Media.SpeechSynthesis, ContentType=WindowsRuntime]
    $asTask = [System.WindowsRuntimeSystemExtensions].GetMethods() |
        Where-Object {
            $_.Name -eq 'AsTask' -and $_.IsGenericMethodDefinition -and
            $_.GetParameters().Count -eq 1 -and
            $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1'
        } | Select-Object -First 1
    if (-not $asTask) { throw 'Async bridge unavailable' }
    $synth = New-Object $SynthType.FullName
    function Invoke-AurixRequest([string]$line) {
        $audio = $inputStream = $stream = $memory = $null
        try {
            if (-not $line -or $line.Length -gt 100000) { throw 'Invalid request' }
            $request = ConvertFrom-Json -InputObject $line
            if ($request.text -isnot [string] -or
                [string]::IsNullOrWhiteSpace($request.text) -or
                $request.text.Length -gt 12000 -or
                $request.language -notin @('en','hi','en-US','en-IN','hi-IN') -or
                $request.preferred -isnot [string] -or $request.preferred.Length -gt 512 -or
                $request.female -isnot [bool]) { throw 'Invalid request' }

            $voices = @($SynthType::AllVoices)
            $voice = $null
            $prefix = if ($request.language -like 'hi*') { 'hi-' } else { 'en-' }
            $locale = if ($request.language -in @('en-US','en-IN','hi-IN')) {
                $request.language
            } elseif ($prefix -eq 'hi-') { 'hi-IN' } else { 'en-IN' }

            if ($request.preferred) {
                # Respect existing explicit override. If unavailable/incompatible, let
                # Python delegate to the legacy SAPI backend rather than silently override.
                $voice = $voices | Where-Object {
                    ($_.DisplayName.IndexOf($request.preferred,[StringComparison]::OrdinalIgnoreCase) -ge 0 -or $_.Id -eq $request.preferred) -and
                    $_.Language.StartsWith($prefix,[StringComparison]::OrdinalIgnoreCase)
                } | Select-Object -First 1
            } else {
                $matching = @($voices | Where-Object { $_.Language.StartsWith($prefix,[StringComparison]::OrdinalIgnoreCase) })
                if ($request.female) {
                    $female = @($matching | Where-Object { $_.Gender -eq 'Female' })
                    if ($female.Count -gt 0) { $matching = $female }
                }
                $voice = $matching | Where-Object { $_.Language -eq $locale } | Select-Object -First 1
                if (-not $voice) { $voice = $matching | Select-Object -First 1 }
            }
            if (-not $voice) { throw 'Compatible voice unavailable' }

            $synth.Voice = $voice
            $synth.Options.SpeakingRate = [Math]::Max(0.5,[Math]::Min(2.0,[double]$request.rate))
            $synth.Options.AudioVolume = [Math]::Max(0.0,[Math]::Min(1.0,[double]$request.volume))
            $operation = $synth.SynthesizeTextToStreamAsync($request.text)
            $task = $asTask.MakeGenericMethod($StreamType).Invoke($null,@($operation))
            if (-not $task.Wait(20000)) { throw 'Synthesis timeout' }
            $audio = $task.Result
            if ($audio.Size -le 0 -or $audio.Size -gt 16777216) { throw 'Invalid audio length' }
            $inputStream = $audio.GetInputStreamAt(0)
            $stream = [System.IO.WindowsRuntimeStreamExtensions]::AsStreamForRead($inputStream)
            $memory = New-Object System.IO.MemoryStream
            $stream.CopyTo($memory)
            if ($memory.Length -le 0 -or $memory.Length -gt 16777216) { throw 'Invalid audio length' }
            $result = @{
                voice = [string]$voice.DisplayName
                locale = [string]$voice.Language
                audio = [Convert]::ToBase64String($memory.ToArray())
            }
            [Console]::Out.WriteLine(($result | ConvertTo-Json -Compress))
        } finally {
            foreach ($resource in @($memory,$stream,$inputStream,$audio)) {
                if ($null -ne $resource) {
                    try { if ($resource -is [IDisposable]) { $resource.Dispose() } } catch {}
                }
            }
        }
    }
    while ($null -ne ($line = [Console]::In.ReadLine())) {
        Invoke-AurixRequest $line
        [Console]::Out.Flush()
        $line = $null
    }
} catch {
    # Exit on any failed request; Python may restart a clean worker next time.
    [Console]::Error.WriteLine('WinRT worker unavailable')
    exit 1
} finally {
    if ($null -ne $synth) {
        try { if ($synth -is [IDisposable]) { $synth.Dispose() } } catch {}
    }
}
