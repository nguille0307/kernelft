param([Parameter(Mandatory=$true)][string]$InnoCompiler, [switch]$WithoutPlanner)
$ErrorActionPreference = 'Stop'
$releaseRoot = Split-Path -Parent $PSScriptRoot
Push-Location $releaseRoot
try {
    if (-not (Test-Path '.venv-release/Scripts/python.exe')) {
        python -m venv .venv-release
        if ($LASTEXITCODE -ne 0) { throw 'Cannot create build environment' }
    }
    & '.venv-release/Scripts/python.exe' -m pip install -r packaging/requirements-windows.txt
    if ($LASTEXITCODE -ne 0) { throw 'Dependency installation failed' }
    & '.venv-release/Scripts/python.exe' -m PyInstaller --noconfirm --distpath dist --workpath build/frozen packaging/kernel.spec
    if ($LASTEXITCODE -ne 0) { throw 'Executable build failed' }
    $smokeOutput = Join-Path $releaseRoot 'build/release-smoke.json'
    # Official builds must contain the staged Qwen planner; -WithoutPlanner builds a setup
    # whose Full type has no planner to offer (Recommended/Editor only are unaffected).
    if ($WithoutPlanner) { Remove-Item Env:KERNELFT_REQUIRE_PLANNER -ErrorAction SilentlyContinue }
    else { $env:KERNELFT_REQUIRE_PLANNER = '1' }
    $smoke = Start-Process -FilePath (Join-Path $releaseRoot 'dist/KernelFT/KernelFT.exe') -ArgumentList @('--self-test', ('"' + $smokeOutput + '"')) -WindowStyle Hidden -Wait -PassThru
    if ($smoke.ExitCode -ne 0) { throw "Runtime diagnostic failed; inspect $smokeOutput" }
    & $InnoCompiler packaging/installer.iss
    if ($LASTEXITCODE -ne 0) { throw 'Installer compilation failed' }
    $releaseVersion = & '.venv-release/Scripts/python.exe' -c 'from kernelft import __version__; print(__version__)'
    if ($LASTEXITCODE -ne 0) { throw 'Cannot read release version' }
    $releaseAssets = Get-ChildItem -File -Path "dist/installers/KernelFT-$releaseVersion-windows-x64-setup*" | Where-Object { $_.Extension -in @('.exe', '.bin') }
    $checksumLines = $releaseAssets | ForEach-Object {
        $digest = (Get-FileHash -LiteralPath $_.FullName -Algorithm SHA256).Hash.ToLowerInvariant()
        $digest + '  ' + $_.Name
    }
    [IO.File]::WriteAllLines((Join-Path $releaseRoot "dist/installers/SHA256SUMS-$releaseVersion.txt"), [string[]]$checksumLines, [Text.Encoding]::ASCII)
} finally { Pop-Location }
