@echo off
setlocal
chcp 65001 >nul
pushd "%~dp0" || exit /b 2
set "PYTHONUTF8=1"
set "PYTHONIOENCODING=utf-8"
set "PY=.venv\Scripts\python.exe"
set "ALLURE=allure-commandline@2.35.1"
set "EXIT_CODE=2"

where npx.cmd >nul 2>nul || goto missing_node
where java.exe >nul 2>nul || goto missing_java

if exist "%PY%" goto dependencies
where python.exe >nul 2>nul || goto missing_python
python -m venv .venv
if errorlevel 1 goto setup_failed

:dependencies
fc /b requirements.txt .venv\installed-requirements.txt >nul 2>nul
if not errorlevel 1 goto tests
echo Первый запуск: устанавливаю библиотеки и Chromium.
"%PY%" -m pip install -r requirements.txt
if errorlevel 1 goto setup_failed
"%PY%" -m playwright install chromium
if errorlevel 1 goto setup_failed
copy /y requirements.txt .venv\installed-requirements.txt >nul
if errorlevel 1 goto setup_failed

:tests
echo Запускаю проверки...
"%PY%" -m pytest --alluredir artifacts\allure-results --clean-alluredir
set "TEST_EXIT=%ERRORLEVEL%"
if %TEST_EXIT% GTR 1 goto tests_interrupted
echo Собираю отчёт Allure...
call npx.cmd --yes %ALLURE% generate --single-file --clean --output artifacts\allure-report artifacts\allure-results
if errorlevel 1 goto report_failed
if not exist "artifacts\allure-report\index.html" goto report_failed
echo Отчёт: artifacts\allure-report\index.html
if not defined COLORLON_NO_OPEN start "" "%CD%\artifacts\allure-report\index.html"
set "EXIT_CODE=%TEST_EXIT%"
goto finish

:missing_node
echo Не найден npm. Установите Node.js с npm.
goto finish
:missing_java
echo Не найдена Java. Она нужна для сборки Allure.
goto finish
:missing_python
echo Не найден Python. Установите Python 3.12 и добавьте его в PATH.
goto finish
:setup_failed
echo Не удалось подготовить окружение. Проверьте сообщение выше.
goto finish
:tests_interrupted
echo pytest прервался. Проверьте сообщение выше.
set "EXIT_CODE=%TEST_EXIT%"
goto finish
:report_failed
echo Allure не собрал отчёт. Сырые результаты лежат в artifacts\allure-results.

:finish
if not defined COLORLON_NO_OPEN pause
popd
exit /b %EXIT_CODE%
