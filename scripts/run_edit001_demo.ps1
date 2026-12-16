$ErrorActionPreference = 'Stop'
$node = "$env:USERPROFILE\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\node\bin\node.exe"
$wt = "E:\dsh\dsh-cad-turing\.build\dev-loop\worktree"
$tmp = Join-Path $env:TEMP ("gouxing-dev016-demo-" + [guid]::NewGuid().ToString("N").Substring(0, 8))
New-Item -ItemType Directory -Force -Path $tmp | Out-Null
$part = Join-Path $tmp "DEV-016-Demo-Plate.SLDPRT"
$tpl = "C:\ProgramData\SOLIDWORKS\SOLIDWORKS 2026\templates\gb_part.prtdot"
$exe = "C:\Users\解语秋\AppData\Local\Temp\DEV-016-builder-fixture.exe"
$redist = "E:\solidworks\SOLIDWORKS\api\redist"

$inner = Join-Path $tmp "inner-edit001.ps1"
@"
Write-Output "" | & '$exe' '$redist' `$env:GOUXING_TEST_SW_PID `$env:GOUXING_TEST_SW_STARTED '$part' '$tpl'
if (`$LASTEXITCODE -ne 0) { exit `$LASTEXITCODE }
& '$node' '$wt\desktop\test\turing-adoption-live-check.mjs' --run --delivery --part '$part'
exit `$LASTEXITCODE
"@ | Set-Content -Path $inner -Encoding UTF8

Set-Location $wt
& $node scripts\cad-live-harness.mjs -- powershell -NoProfile -ExecutionPolicy Bypass -File $inner
exit $LASTEXITCODE
