param([Parameter(Mandatory=$true)][switch]$ConfirmedUnbilledProject, [switch]$Followup)
$ErrorActionPreference = 'Stop'
Push-Location (Join-Path $PSScriptRoot '..')
$addedKey = -not ($env:GEMINI_API_KEY -or $env:GOOGLE_API_KEY)
try {
    if (Test-Path .benchmark-cache/deps) {
        $env:PYTHONPATH = (Resolve-Path .benchmark-cache/deps).Path
    }
    if ($addedKey) {
        $secret = Read-Host 'Gemini API key for the unbilled project (input is masked)' -AsSecureString
        $pointer = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($secret)
        try {
            $env:GEMINI_API_KEY = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($pointer)
        } finally {
            [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($pointer)
            $secret.Dispose()
        }
    }
    $probeArgs = @('--confirmed-unbilled-project')
    if ($Followup) { $probeArgs += '--followup' }
    python -m research.analysis.gemini_probe @probeArgs
    exit $LASTEXITCODE
} finally {
    if ($addedKey) { Remove-Item Env:GEMINI_API_KEY -ErrorAction SilentlyContinue }
    Pop-Location
}
