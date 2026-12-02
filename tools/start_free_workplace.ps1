param(
    [ValidateSet('gemini','qwen')][string]$Provider = 'gemini',
    [switch]$ConfirmedUnbilledProject,
    [switch]$ConfirmedQwenFreeQuotaOnly,
    [switch]$OneTask,
    [switch]$RetryGemini503,
    [switch]$GeminiLiteAfter503,
    [switch]$RerunLiteInterface,
    [switch]$ResumeStructured503,
    [switch]$PairedBatch,
    [switch]$EasyFollowOn,
    [switch]$MainFollowOn,
    [switch]$EasyExpansion,
    [switch]$EasyNext,
    [switch]$EasyRegistered,
    [switch]$EasyControls,
    [switch]$EasyControlsSupplementary,
    [switch]$EasyControlsRemaining,
    [switch]$EasyEnhanced,
    [ValidateRange(0,10)][int]$MaxControlBlocks = 0,
    [switch]$TerminalPilot,
    [switch]$ResumeTerminal503,
    [switch]$ConfirmedBatchData,
    [switch]$Qwen4,
    [Parameter(Mandatory=$true)][int]$Rpm,
    [Parameter(Mandatory=$true)][int]$RemainingRpd,
    [ValidateSet('raw','structured')][string]$Condition = 'raw'
)
$ErrorActionPreference = 'Stop'
$needed = if ($PairedBatch) { 1 } elseif ($ResumeStructured503) { 6 } elseif ($OneTask) { 16 } else { 32 }
if ($PairedBatch -and ($Provider -ne 'gemini' -or $OneTask -or $ResumeStructured503 -or
    $RerunLiteInterface -or $RetryGemini503 -or $GeminiLiteAfter503 -or $Condition -ne 'raw')) {
    throw 'Use PairedBatch on the unbilled Gemini route without individual trial switches.'
}
if ($PairedBatch -and -not $ConfirmedBatchData) {
    throw 'Confirm the selected benchmark inputs are permitted under Gemini free-tier data terms.'
}
$splitCount = [int][bool]$EasyFollowOn + [int][bool]$MainFollowOn + [int][bool]$EasyExpansion + [int][bool]$EasyControls + [int][bool]$EasyNext + [int][bool]$EasyRegistered + [int][bool]$EasyControlsSupplementary + [int][bool]$EasyControlsRemaining + [int][bool]$EasyEnhanced
if ($MaxControlBlocks -and -not $EasyControlsRemaining) {
    throw 'MaxControlBlocks requires EasyControlsRemaining.'
}
if (($splitCount -gt 0 -and -not $PairedBatch) -or $splitCount -gt 1) {
    throw 'Choose one follow-on split with PairedBatch.'
}
if ($ResumeTerminal503 -and -not $TerminalPilot) {
    throw 'ResumeTerminal503 requires TerminalPilot.'
}
if ($TerminalPilot) { $needed = if ($ResumeTerminal503) { 8 } else { 12 } }
if ($TerminalPilot -and ($Provider -ne 'gemini' -or -not $ConfirmedUnbilledProject -or $PairedBatch -or
    $OneTask -or $Condition -ne 'raw')) {
    throw 'TerminalPilot requires the unbilled Gemini route.'
}
if ($Rpm -lt 1 -or $RemainingRpd -lt $needed -or
    ($Qwen4 -and $Provider -ne 'qwen') -or
    ($Provider -eq 'gemini' -and (-not $ConfirmedUnbilledProject -or $ConfirmedQwenFreeQuotaOnly)) -or
    ($Provider -eq 'qwen' -and (-not $ConfirmedQwenFreeQuotaOnly -or $ConfirmedUnbilledProject))) {
    throw "Verify the chosen free-only billing route and at least $needed remaining requests before launch."
}
$keyName = if ($Provider -eq 'gemini') { 'GEMINI_API_KEY' } else { 'DASHSCOPE_API_KEY' }
$route = if ($Provider -eq 'gemini') { '--confirmed-unbilled-project' } else { '--confirmed-qwen-free-quota-only' }
$originalKey = [Environment]::GetEnvironmentVariable($keyName, 'Process')
Push-Location (Join-Path $PSScriptRoot '..')
try {
    if (Test-Path -LiteralPath '.benchmark-cache/deps') {
        $deps = (Resolve-Path -LiteralPath '.benchmark-cache/deps').Path
        $env:PYTHONPATH = if ($env:PYTHONPATH) { "$deps;$env:PYTHONPATH" } else { $deps }
    }
    $key = Read-Host 'API key for the verified free-only route (input is masked)' -AsSecureString
    $pointer = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($key)
    try { [Environment]::SetEnvironmentVariable($keyName, [Runtime.InteropServices.Marshal]::PtrToStringBSTR($pointer), 'Process') }
    finally {
        [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($pointer)
        $key.Dispose()
    }
    $options = @()
    if ($OneTask) { $options += '--one-task' }
    if ($Qwen4) { $options += '--qwen4' }
    if ($RetryGemini503) { $options += '--retry-gemini-503' }
    if ($GeminiLiteAfter503) { $options += '--gemini-lite-after-503' }
    if ($RerunLiteInterface) { $options += '--rerun-lite-interface' }
    if ($ResumeStructured503) { $options += '--resume-structured-503' }
    if ($TerminalPilot) {
        $terminalOptions = @()
        if ($ResumeTerminal503) { $terminalOptions += '--resume-503' }
        python -m tools.free_terminal_pilot $route --rpm $Rpm --remaining-rpd $RemainingRpd @terminalOptions
    } elseif ($PairedBatch) {
        $batchOptions = @()
        if ($EasyFollowOn) { $batchOptions += '--easy-follow-on' }
        if ($MainFollowOn) { $batchOptions += '--main-follow-on' }
        if ($EasyExpansion) { $batchOptions += '--easy-expansion' }
        if ($EasyNext) { $batchOptions += '--easy-next' }
        if ($EasyRegistered) { $batchOptions += '--easy-registered' }
        if ($EasyControls) { $batchOptions += '--easy-controls' }
        if ($EasyControlsSupplementary) { $batchOptions += '--easy-controls-supplementary' }
        if ($EasyControlsRemaining) { $batchOptions += '--easy-controls-remaining' }
        if ($EasyEnhanced) { $batchOptions += '--easy-enhanced' }
        if ($MaxControlBlocks) { $batchOptions += @('--max-control-blocks', $MaxControlBlocks) }
        python -m tools.free_workplace_batch $route --confirmed-batch-data --rpm $Rpm --remaining-rpd $RemainingRpd @batchOptions
    } else {
        python -m tools.free_workplace $route --rpm $Rpm --remaining-rpd $RemainingRpd --condition $Condition @options
    }
    exit $LASTEXITCODE
} finally {
    [Environment]::SetEnvironmentVariable($keyName, $originalKey, 'Process')
    Pop-Location
}
