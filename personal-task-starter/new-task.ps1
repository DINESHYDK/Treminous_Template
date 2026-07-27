param(
    [Parameter(Mandatory = $true, Position = 0)]
    [string]$TaskName
)

$ErrorActionPreference = "Stop"
$RepoRoot = Resolve-Path (Join-Path $PSScriptRoot "..")
$TemplateDir = Join-Path $PSScriptRoot "task-template"
$TargetDir = Join-Path $RepoRoot "tasks\$TaskName"

if (-not (Test-Path $TemplateDir)) {
    throw "Template not found: $TemplateDir"
}

if (Test-Path $TargetDir) {
    throw "Task already exists: $TargetDir"
}

New-Item -ItemType Directory -Path (Join-Path $RepoRoot "tasks") -Force | Out-Null
Copy-Item -Path $TemplateDir -Destination $TargetDir -Recurse

Write-Host "Created task at: $TargetDir"
Write-Host ""
Write-Host "Next steps:"
Write-Host "  1. Write specs\$TaskName.md (Step 2a)"
Write-Host "  2. Edit tasks\$TaskName\instruction.md and environment/"
Write-Host "  3. Run: python scripts/tb3_doctor.py"
