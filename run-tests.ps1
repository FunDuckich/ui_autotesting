$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot

function Install-WinGetPackage($id) {
    if (-not (Get-Command winget.exe -ErrorAction SilentlyContinue)) {
        throw "Для установки $id нужен WinGet. Установите «Установщик приложений» и повторите запуск."
    }
    Write-Host "Устанавливаю $id..."
    winget.exe install --id $id --exact --source winget --silent --accept-package-agreements --accept-source-agreements
    if ($LASTEXITCODE -ne 0) { throw "WinGet не смог установить $id (код $LASTEXITCODE)." }

    # Установщик меняет PATH в реестре, а текущий CMD уже запущен.
    $machinePath = [Environment]::GetEnvironmentVariable('Path', 'Machine')
    $userPath = [Environment]::GetEnvironmentVariable('Path', 'User')
    $env:Path = "$machinePath;$userPath;$env:Path"
}

function Find-Python {
    $probe = 'import sys; sys.exit(1) if sys.version_info < (3, 10) else print(sys.executable)'
    if (Get-Command py.exe -ErrorAction SilentlyContinue) {
        $path = py.exe -3 -c $probe
        if ($LASTEXITCODE -eq 0) { return $path }
    }
    foreach ($command in Get-Command python.exe -All -ErrorAction SilentlyContinue) {
        if ($command.Source -like '*\Microsoft\WindowsApps\python.exe') { continue }
        $path = & $command.Source -c $probe
        if ($LASTEXITCODE -eq 0) { return $path }
    }
}

try {
    $browser = $env:COLORLON_BROWSER
    if (-not $browser) { $browser = 'chromium' }
    if ($browser -cnotin 'chromium', 'firefox', 'webkit') {
        throw 'COLORLON_BROWSER должен быть chromium, firefox или webkit.'
    }
    $env:COLORLON_HEADED = '1'
    $env:PYTHONUTF8 = '1'
    $env:PYTHONIOENCODING = 'utf-8'

    $python = '.\.venv\Scripts\python.exe'
    if (Test-Path $python) {
        & $python -c 'import sys; sys.exit(sys.version_info < (3, 10))'
    }
    if (-not (Test-Path $python) -or $LASTEXITCODE -ne 0) {
        $systemPython = Find-Python
        if (-not $systemPython) {
            Install-WinGetPackage 'Python.Python.3.12'
            $systemPython = Find-Python
        }
        if (-not $systemPython) { throw 'Не удалось найти Python после установки.' }
        & $systemPython -m venv .venv
        if ($LASTEXITCODE -ne 0) { throw 'Не удалось создать окружение Python.' }
    }

    if (-not (Get-Command java.exe -ErrorAction SilentlyContinue)) {
        Install-WinGetPackage 'EclipseAdoptium.Temurin.17.JRE'
    }
    $allureVersion = '2.35.1'
    $allureDir = ".venv\allure-$allureVersion"
    $allure = ".\$allureDir\node_modules\allure-commandline\dist\bin\allure.bat"
    if (-not (Test-Path $allure)) {
        if (-not (Get-Command npm.cmd -ErrorAction SilentlyContinue)) {
            Install-WinGetPackage 'OpenJS.NodeJS.LTS'
        }
        npm.cmd install --prefix $allureDir --no-save --no-package-lock --no-audit --no-fund "allure-commandline@$allureVersion"
        if ($LASTEXITCODE -ne 0) { throw 'Не удалось установить Allure.' }
    }

    & $python -m pip --disable-pip-version-check install -r requirements.txt
    if ($LASTEXITCODE -ne 0) { throw 'Не удалось установить зависимости Python.' }
    & $python -m playwright install $browser
    if ($LASTEXITCODE -ne 0) { throw "Не удалось установить браузер $browser." }

    Write-Host "Запускаю проверки в $browser..."
    & $python -m pytest --alluredir artifacts\allure-results --clean-alluredir
    $testExit = $LASTEXITCODE
    if ($testExit -gt 1) { exit $testExit }

    & $allure generate --single-file --clean --output artifacts\allure-report artifacts\allure-results
    $report = 'artifacts\allure-report\index.html'
    if ($LASTEXITCODE -ne 0 -or -not (Test-Path $report)) { throw 'Allure не собрал отчёт.' }
    Write-Host "Отчёт: $report"
    if (-not $env:COLORLON_NO_OPEN) { Invoke-Item -LiteralPath $report }
    exit $testExit
} catch {
    [Console]::Error.WriteLine($_.Exception.Message)
    exit 2
}
