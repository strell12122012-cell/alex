@echo off
title Бот с автоперезапуском
echo ====================================
echo   ЗАПУСК БОТА С АВТОПЕРЕЗАПУСКОМ
echo ====================================
echo.

call .venv\Scripts\activate

:loop
echo.
echo [%date% %time%] Запуск бота...
python stable_bot.py

echo.
echo [%date% %time%] Бот остановлен. Перезапуск через 10 секунд...
timeout /t 10
goto loop