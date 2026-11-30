#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"

if [[ -z ${DISPLAY:-} ]]; then
    echo "Для показа Chromium откройте терминал в графическом сеансе Ubuntu (X11 или XWayland)." >&2
    exit 2
fi

venv=.venv-linux
python="$venv/bin/python"
browser=${COLORLON_BROWSER:-chromium}
case "$browser" in
    chromium|firefox|webkit) ;;
    *) echo "Неизвестный браузер: $browser" >&2; exit 2 ;;
esac
allure_version=2.35.1
allure="$venv/node_modules/allure-commandline/dist/bin/allure"
stamp="$venv/installed-$browser-$allure_version.txt"

if [[ ! -x $python || ! -x $allure ]] || ! cmp -s requirements.txt "$stamp"; then
    echo "Подготовка окружения. Для установки системных пакетов Ubuntu может запросить пароль sudo."
    admin=()
    if (( EUID != 0 )); then admin=(sudo); fi
    "${admin[@]}" apt-get update
    "${admin[@]}" apt-get install -y --no-install-recommends \
        python3 python3-venv ca-certificates default-jre-headless npm xdg-utils
    /usr/bin/python3 -m venv "$venv"
    "$python" -m pip install -r requirements.txt
    "$python" -m playwright install --with-deps "$browser"
    npm install --prefix "$venv" --no-save --no-package-lock --no-audit --no-fund \
        "allure-commandline@$allure_version"
    cp requirements.txt "$stamp"
fi

export COLORLON_HEADED=1
status=0
"$python" -m pytest --alluredir artifacts/allure-results --clean-alluredir || status=$?
if (( status > 1 )); then exit "$status"; fi

"$allure" generate artifacts/allure-results --single-file --clean --output artifacts/allure-report
report="$PWD/artifacts/allure-report/index.html"
echo "Отчёт: $report"
if [[ -z ${COLORLON_NO_OPEN:-} ]]; then
    xdg-open "$report" >/dev/null 2>&1 &
fi
exit "$status"
