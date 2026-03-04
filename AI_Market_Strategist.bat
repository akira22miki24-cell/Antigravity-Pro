@echo off
chcp 65001 >nul
cd /d "%~dp0StockAnalyzerApp"

if not exist node_modules (
    echo 初回セットアップを実行しています...
    echo 少々お待ちください（数分かかる場合があります）。
    call npm install
)

echo アプリを起動しています...
cmd /k "npm start"
