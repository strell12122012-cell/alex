import subprocess
import sys
import time
import os

print("=" * 60)
print("🤖 СТАБИЛЬНЫЙ ЗАПУСК БОТА")
print("=" * 60)

while True:
    try:
        print("\n🔄 Запускаю бота...")
        # Запускаем бота как отдельный процесс
        result = subprocess.run([sys.executable, "bot.py"])

        if result.returncode == 0:
            print("✅ Бот завершил работу нормально")
            break
        else:
            print(f"⚠️ Бот завершился с кодом {result.returncode}")
            print("🔄 Перезапуск через 10 секунд...")
            time.sleep(10)

    except KeyboardInterrupt:
        print("\n🛑 Остановка по требованию пользователя")
        break
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        print("🔄 Перезапуск через 30 секунд...")
        time.sleep(30)