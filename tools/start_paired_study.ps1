param(
    [Parameter(Mandatory=$true)][ValidateSet('terminal','mixed')][string]$Scope,
    [Parameter(Mandatory=$true)][string]$ApprovedUsd
)
$ErrorActionPreference = 'Stop'
$addedKey = -not $env:OPENAI_API_KEY
Push-Location (Join-Path $PSScriptRoot '..')
try {
    if (Test-Path -LiteralPath '.benchmark-cache/deps') {
        $deps = (Resolve-Path -LiteralPath '.benchmark-cache/deps').Path
        $env:PYTHONPATH = if ($env:PYTHONPATH) { "$deps;$env:PYTHONPATH" } else { $deps }
    }
    if ($addedKey) {
        $key = Read-Host 'OpenAI project API key (input is masked)' -AsSecureString
        $pointer = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($key)
        try { $env:OPENAI_API_KEY = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($pointer) }
        finally {
            [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($pointer)
            $key.Dispose()
        }
    }
    if (-not $env:OPENAI_API_KEY) { throw 'An API key is required.' }
    python -m tools.paired_study --scope $Scope --approved-usd $ApprovedUsd
    exit $LASTEXITCODE
} finally {
    if ($addedKey) { Remove-Item Env:OPENAI_API_KEY -ErrorAction SilentlyContinue }
    Pop-Location
}
