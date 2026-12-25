param([Parameter(Mandatory=$true)][ValidateSet('Enable','Disable','Status')][string]$Mode)
$ErrorActionPreference = 'Stop'
$key = 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Run'
$name = 'AURIX'
if ($Mode -eq 'Enable') {
    $root = Split-Path -Parent $PSScriptRoot
    $python = Join-Path $root '.venv\Scripts\pythonw.exe'
    if (-not (Test-Path -LiteralPath $python)) { throw 'AURIX virtual environment missing' }
    # Use a fixed launcher with an explicit working directory.
    $launcher = Join-Path $PSScriptRoot 'aurix_startup.vbs'
    $command = '"' + (Join-Path $env:SystemRoot 'System32\wscript.exe') + '" "' + $launcher + '"'
    New-ItemProperty -Path $key -Name $name -Value $command -PropertyType String -Force | Out-Null
} elseif ($Mode -eq 'Disable') {
    Remove-ItemProperty -Path $key -Name $name -ErrorAction SilentlyContinue
}
Get-ItemPropertyValue -Path $key -Name $name -ErrorAction SilentlyContinue
