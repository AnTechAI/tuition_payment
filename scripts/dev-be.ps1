Param(
  [string]$BindHost = "127.0.0.1",
  [int]$Port = 8000,
  [switch]$UseGmailApi
)

$ErrorActionPreference = 'Stop'

# Move to backend directory (script location is tuition_ibanking/scripts)
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$BackendDir = Split-Path -Parent $ScriptDir
Set-Location $BackendDir

if ($UseGmailApi.IsPresent) {
  $env:USE_GMAIL_API = "true"
} else {
  $env:USE_GMAIL_API = "false"
}

python -m uvicorn main:app --host $BindHost --port $Port --reload


