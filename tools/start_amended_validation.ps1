param([string]$ApprovedCap, [string]$AcknowledgeInterruption)
$ErrorActionPreference = 'Stop'
if ($ApprovedCap -cne '1.482') {
    throw 'Run only after approval and pass -ApprovedCap 1.482.'
}

$addedKey = -not $env:OPENAI_API_KEY
Push-Location (Join-Path $PSScriptRoot '..')
try {
    if (Test-Path -LiteralPath '.benchmark-cache/deps') {
        $deps = (Resolve-Path -LiteralPath '.benchmark-cache/deps').Path
        $env:PYTHONPATH = if ($env:PYTHONPATH) { "$deps;$env:PYTHONPATH" } else { $deps }
    }
    $env:TIKTOKEN_CACHE_DIR = Join-Path (Get-Location) '.benchmark-cache/tokenizer'
    if ($addedKey) {
        $key = Read-Host 'OpenAI project API key (input is masked)' -AsSecureString
        $pointer = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($key)
        try {
            $env:OPENAI_API_KEY = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($pointer)
        } finally {
            [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($pointer)
            $key.Dispose()
        }
    }
    if (-not $env:OPENAI_API_KEY) { throw 'An API key is required.' }
    $arguments = @('--approved-cap', $ApprovedCap)
    if ($AcknowledgeInterruption) { $arguments += @('--acknowledge-interruption', $AcknowledgeInterruption) }
    python -m tools.amended_validation @arguments
    exit $LASTEXITCODE
} finally {
    if ($addedKey) { Remove-Item Env:OPENAI_API_KEY -ErrorAction SilentlyContinue }
    Pop-Location
}
