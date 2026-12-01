param([switch]$Calibration, [switch]$ReasoningDiagnostic, [switch]$ResumeReasoning, [switch]$SequentialMain,
      [switch]$FirstThreeBlocks, [switch]$ResumeMain, [string]$AcknowledgeInterruption)
$ErrorActionPreference = 'Stop'
if ((@($Calibration,$ReasoningDiagnostic,$ResumeReasoning,$SequentialMain) | Where-Object { $_ }).Count -gt 1) {
    throw 'Select exactly one run type.'
}
if (($FirstThreeBlocks -or $ResumeMain) -and -not $SequentialMain) {
    throw 'Main-study switches require -SequentialMain.'
}
if ($AcknowledgeInterruption -and (-not $ResumeMain -or -not $FirstThreeBlocks)) {
    throw 'Interruption recovery requires -ResumeMain and -FirstThreeBlocks.'
}
$addedKey = -not $env:OPENAI_API_KEY
Push-Location (Join-Path $PSScriptRoot '..')
try {
    if (Test-Path -LiteralPath '.benchmark-cache/deps') {
        $localDependencies = (Resolve-Path -LiteralPath '.benchmark-cache/deps').Path
        if ($env:PYTHONPATH) {
            $env:PYTHONPATH = "$localDependencies;$env:PYTHONPATH"
        } else {
            $env:PYTHONPATH = $localDependencies
        }
    }
    $env:TIKTOKEN_CACHE_DIR = Join-Path (Get-Location) '.benchmark-cache/tokenizer'
    if ($addedKey) {
        $pilotKey = Read-Host 'OpenAI project API key (input is masked)' -AsSecureString
        $keyPointer = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($pilotKey)
        try {
            $env:OPENAI_API_KEY = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($keyPointer)
        } finally {
            [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($keyPointer)
            $pilotKey.Dispose()
        }
    }
    if ($SequentialMain) {
        $mainArguments = @('--paid-cap-usd', '18.39')
        if ($FirstThreeBlocks) { $mainArguments += @('--block-limit', '3') }
        if ($ResumeMain) { $mainArguments += '--resume' }
        if ($AcknowledgeInterruption) { $mainArguments += @('--acknowledge-interruption', $AcknowledgeInterruption) }
        python -m research.analysis.sequential_main @mainArguments
    } elseif ($ResumeReasoning) {
        python -m research.analysis.resume_reasoning
    } elseif ($ReasoningDiagnostic) {
        python -m research.reasoning_diagnostic --paid-cap-usd 1.48
    } elseif ($Calibration) {
        python -m research.run_pilot --calibration --paid-cap-usd 3.93
    } else {
        python -m research.run_pilot --paid-cap-usd 2.82 --output .experiment-runs/pilot
    }
    exit $LASTEXITCODE
} finally {
    if ($addedKey) {
        Remove-Item Env:OPENAI_API_KEY -ErrorAction SilentlyContinue
    }
    Pop-Location
}
