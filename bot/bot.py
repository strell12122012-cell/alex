#!/usr/bin/env python3
"""
CRYPTO БОТ ДЛЯ ПРОДАЖИ ДОСТУПА К КАНАЛУ
Оплата только через CryptoBot (USDT)
Цена: эквивалент 199 рублей в USDT
"""

import subprocess
import sys
import os
import threading
import time
import sqlite3
import secrets
from datetime import datetime, timedelta


# ========== АВТОМАТИЧЕСКАЯ УСТАНОВКА БИБЛИОТЕК ==========
def install_packages():
    """Устанавливает необходимые библиотеки"""
    packages = ['pyTelegramBotAPI', 'requests']

    for package in packages:
        try:
            __import__(package.replace('-', '_'))
            print(f"✅ {package} уже установлен")
        except ImportError:
            print(f"📦 Устанавливаю {package}...")
            try:
                subprocess.check_call([sys.executable, "-m", "pip", "install", package])
                print(f"✅ {package} успешно установлен")
            except Exception as e:
                print(f"❌ Ошибка установки {package}: {e}")
                print("\nУстановите вручную:")
                print("   pip install pyTelegramBotAPI requests")
                input("\nНажмите Enter для выхода...")
                sys.exit(1)


# ========== ВАШИ ДАННЫЕ ==========
BOT_TOKEN = '8536383660:AAGj1KUNJWwk9SSSdUCgd3g0VxYX5o1u2VA'  # ВАШ ТОКЕН
ADMIN_ID = 7988812381  # ⚠️ ЗАМЕНИТЕ НА ВАШ ID
ADMIN_USERNAME = '@jentelmaneew'  # ⚠️ ЗАМЕНИТЕ
PRIVATE_CHANNEL_LINK = 'https://t.me/+Ts_GzXEcwAE2OWNiOT'  # ⚠️ ЗАМЕНИТЕ
CHANNEL_ID = '@ваш_канал'  # ⚠️ ЗАМЕНИТЕ

# ========== НАСТРОЙКИ CRYPTO BOT ==========
CRYPTOBOT_TOKEN = '535725:AAUfq68hCAnpzjun0qsyvNoQWq4nrcI7HuR'  # ⚠️ ПОЛУЧИТЕ У @CryptoBot
CRYPTOBOT_API_URL = 'https://pay.crypt.bot/api'  # Для mainnet
# CRYPTOBOT_API_URL = 'https://testnet-pay.crypt.bot/api'  # Для тестнета

# ========== НАСТРОЙКИ ОПЛАТЫ ==========
PRICE_IN_RUB = 199  # Цена в рублях


# Функция для получения курса USDT/RUB
def get_usdt_rate():
    """
    Получает актуальный курс USDT к RUB с Binance или другого источника
    """
    try:
        # Используем API Binance для получения курса
        response = requests.get(
            'https://api.binance.com/api/v3/ticker/price?symbol=USDTUAH',
            timeout=10
        )
        if response.status_code == 200:
            data = response.json()
            # Binance дает курс USDT/UAH, конвертируем в RUB (примерно 1 UAH = 2.5 RUB)
            usdt_to_uah = float(data['price'])
            usdt_to_rub = usdt_to_uah * 2.5  # Приблизительная конвертация
            return round(usdt_to_rub, 2)
    except:
        pass

    try:
        # Запасной вариант - CoinGecko
        response = requests.get(
            'https://api.coingecko.com/api/v3/simple/price?ids=tether&vs_currencies=rub',
            timeout=10
        )
        if response.status_code == 200:
            data = response.json()
            return float(data['tether']['rub'])
    except:
        pass

    # Если не удалось получить курс, используем приблизительное значение
    print("⚠️ Не удалось получить актуальный курс USDT, использую значение по умолчанию 95 RUB/USDT")
    return 95.0  # Значение по умолчанию


# Рассчитываем цену в USDT
USDT_RATE = get_usdt_rate()
PRICE_IN_USDT = round(PRICE_IN_RUB / USDT_RATE, 2)

ASSET = 'USDT'  # Валюта оплаты
PRICE_DESCRIPTION = f"Доступ к приватному каналу на 30 дней (эквивалент {PRICE_IN_RUB} руб.)"

print(f"💰 Курс USDT: {USDT_RATE} RUB")
print(f"💰 Цена: {PRICE_IN_RUB} RUB = {PRICE_IN_USDT} USDT")

# ========== ПРОВЕРКА ДАННЫХ ==========
if ADMIN_ID == 123456789:
    print("=" * 60)
    print("❌ ВНИМАНИЕ: Вы не заменили ваш ID!")
    print("=" * 60)
    print("1. Получите ваш ID у @userinfobot в Telegram")
    print("2. Замените ADMIN_ID в коде")
    print("=" * 60)
    input("Нажмите Enter для выхода...")
    sys.exit(1)

if CRYPTOBOT_TOKEN == 'ВАШ_ТОКЕН_CRYPTOBOT':
    print("=" * 60)
    print("❌ ВНИМАНИЕ: Вы не указали токен CryptoBot!")
    print("=" * 60)
    print("1. Напишите @CryptoBot → /start → /api")
    print("2. Создайте API ключ с правами на создание счетов")
    print("3. Вставьте его в CRYPTOBOT_TOKEN")
    print("=" * 60)
    input("Нажмите Enter для выхода...")
    sys.exit(1)

# ========== УСТАНОВКА И ЗАПУСК ==========
print("=" * 60)
print("🤖 CRYPTO БОТ ДЛЯ ПРОДАЖИ ДОСТУПА К КАНАЛУ")
print("=" * 60)

install_packages()

print("=" * 60)
print("🚀 ЗАПУСКАЮ БОТА")
print("=" * 60)

import telebot
from telebot import types
import telebot.apihelper
import requests
import json

# Увеличиваем таймауты
telebot.apihelper.READ_TIMEOUT = 60
telebot.apihelper.CONNECT_TIMEOUT = 60

bot = telebot.TeleBot(BOT_TOKEN)


# ========== ФУНКЦИИ БЕЗОПАСНОЙ ОТПРАВКИ СООБЩЕНИЙ ==========
def safe_send_message(chat_id, text, **kwargs):
    """Безопасная отправка сообщений с обработкой ошибок 403"""
    try:
        return bot.send_message(chat_id, text, **kwargs)
    except Exception as e:
        if "403" in str(e) or "blocked" in str(e):
            print(f"⚠️ Пользователь {chat_id} заблокировал бота")
        else:
            print(f"⚠️ Ошибка отправки сообщения пользователю {chat_id}: {e}")
        return None


def safe_edit_message(message_id, chat_id, text, **kwargs):
    """Безопасное редактирование сообщений с обработкой ошибок"""
    try:
        return bot.edit_message_text(text, chat_id, message_id, **kwargs)
    except Exception as e:
        if "403" in str(e) or "blocked" in str(e):
            print(f"⚠️ Пользователь {chat_id} заблокировал бота")
        elif "message to edit not found" in str(e).lower():
            print(f"⚠️ Сообщение {message_id} не найдено")
        else:
            print(f"⚠️ Ошибка редактирования сообщения: {e}")
        return None


# ========== ФУНКЦИИ ДЛЯ РАБОТЫ С БАЗОЙ ДАННЫХ ==========
def get_db_connection():
    """Создает соединение с базой данных"""
    return sqlite3.connect('bot_payments.db', timeout=30)


def update_database_for_crypto():
    """Обновляет структуру БД для CryptoBot"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # Проверяем структуру таблицы payments
        cursor.execute("PRAGMA table_info(payments)")
        columns = [col[1] for col in cursor.fetchall()]
        print(f"📊 Структура БД: {columns}")

        # Добавляем недостающие колонки
        if 'invoice_id' not in columns:
            print("🔄 Добавляю колонку invoice_id...")
            cursor.execute('ALTER TABLE payments ADD COLUMN invoice_id TEXT')

        if 'asset' not in columns:
            print("🔄 Добавляю колонку asset...")
            cursor.execute('ALTER TABLE payments ADD COLUMN asset TEXT')

        if 'rub_amount' not in columns:
            print("🔄 Добавляю колонку rub_amount...")
            cursor.execute('ALTER TABLE payments ADD COLUMN rub_amount INTEGER')

        if 'payload' not in columns:
            print("🔄 Добавляю колонку payload...")
            cursor.execute('ALTER TABLE payments ADD COLUMN payload TEXT')

        # Создаем индекс для быстрого поиска
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_invoice_id ON payments(invoice_id)')

        conn.commit()
        conn.close()
        print("✅ База данных обновлена для CryptoBot")

    except Exception as e:
        print(f"⚠️ Ошибка при обновлении БД: {e}")


def init_db():
    """Создает базу данных"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # Создаем таблицу payments
        cursor.execute('''
                       CREATE TABLE IF NOT EXISTS payments
                       (
                           id
                           INTEGER
                           PRIMARY
                           KEY
                           AUTOINCREMENT,
                           user_id
                           INTEGER,
                           username
                           TEXT,
                           invoice_id
                           TEXT
                           UNIQUE,
                           asset
                           TEXT,
                           amount
                           REAL,
                           rub_amount
                           INTEGER,
                           status
                           TEXT
                           DEFAULT
                           'pending',
                           created_at
                           TIMESTAMP
                           DEFAULT
                           CURRENT_TIMESTAMP,
                           paid_at
                           TIMESTAMP,
                           payload
                           TEXT
                       )
                       ''')

        cursor.execute('''
                       CREATE TABLE IF NOT EXISTS users_access
                       (
                           user_id
                           INTEGER
                           PRIMARY
                           KEY,
                           username
                           TEXT,
                           access_granted
                           TIMESTAMP
                           DEFAULT
                           CURRENT_TIMESTAMP,
                           expires_at
                           TIMESTAMP,
                           payment_id
                           INTEGER,
                           channel_member
                           BOOLEAN
                           DEFAULT
                           1
                       )
                       ''')

        cursor.execute('''
                       CREATE TABLE IF NOT EXISTS banned_users
                       (
                           user_id
                           INTEGER
                           PRIMARY
                           KEY,
                           username
                           TEXT,
                           banned_at
                           TIMESTAMP
                           DEFAULT
                           CURRENT_TIMESTAMP,
                           reason
                           TEXT
                       )
                       ''')

        cursor.execute('''
                       CREATE TABLE IF NOT EXISTS exchange_rates
                       (
                           id
                           INTEGER
                           PRIMARY
                           KEY
                           AUTOINCREMENT,
                           asset
                           TEXT,
                           rate
                           REAL,
                           rub_per_unit
                           REAL,
                           updated_at
                           TIMESTAMP
                           DEFAULT
                           CURRENT_TIMESTAMP
                       )
                       ''')

        # Создаем индексы
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_invoice_id ON payments(invoice_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_status ON payments(status)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_user_id ON payments(user_id)')

        conn.commit()
        conn.close()
        print("✅ База данных создана")

        # Обновляем структуру
        update_database_for_crypto()

    except Exception as e:
        print(f"❌ Ошибка при создании БД: {e}")


def save_exchange_rate(asset, rate, rub_per_unit):
    """Сохраняет курс обмена в базу"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('''
                       INSERT INTO exchange_rates (asset, rate, rub_per_unit)
                       VALUES (?, ?, ?)
                       ''', (asset, rate, rub_per_unit))
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"⚠️ Ошибка сохранения курса: {e}")


# ========== ФУНКЦИИ ДЛЯ РАБОТЫ С CRYPTO PAY API ==========
def create_crypto_invoice(user_id, amount_usdt=PRICE_IN_USDT, asset=ASSET):
    """
    Создает счет для оплаты через Crypto Pay API
    """
    url = f"{CRYPTOBOT_API_URL}/createInvoice"
    headers = {
        'Crypto-Pay-API-Token': CRYPTOBOT_TOKEN,
        'Content-Type': 'application/json'
    }

    # Уникальный payload для идентификации пользователя
    payload_str = f"user_{user_id}_{int(time.time())}"

    data = {
        'asset': asset,
        'amount': str(amount_usdt),
        'description': f"{PRICE_DESCRIPTION} (≈{PRICE_IN_RUB} руб.)",
        'hidden_message': 'Спасибо за покупку! Ссылка на канал будет отправлена автоматически.',
        'paid_btn_name': 'openChannel',
        'paid_btn_url': PRIVATE_CHANNEL_LINK,
        'payload': payload_str,
        'allow_comments': False,
        'allow_anonymous': False,
        'expires_in': 3600  # 1 час
    }

    try:
        response = requests.post(url, headers=headers, json=data, timeout=30)
        result = response.json()

        if result.get('ok'):
            invoice = result['result']

            # Сохраняем информацию о платеже в БД
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute('''
                           INSERT INTO payments (user_id, username, invoice_id, asset, amount, rub_amount, status,
                                                 payload)
                           VALUES (?, ?, ?, ?, ?, ?, 'pending', ?)
                           ''', (user_id, None, invoice['invoice_id'], asset, amount_usdt, PRICE_IN_RUB, payload_str))
            conn.commit()
            conn.close()

            return {
                'success': True,
                'invoice_id': invoice['invoice_id'],
                'pay_url': invoice['pay_url'],
                'payload': payload_str,
                'amount_usdt': amount_usdt,
                'amount_rub': PRICE_IN_RUB,
                'asset': asset
            }
        else:
            print(f"❌ Ошибка Crypto Pay API: {result}")
            return {'success': False, 'error': result.get('error', 'Unknown error')}

    except Exception as e:
        print(f"❌ Ошибка при создании счета: {e}")
        return {'success': False, 'error': str(e)}


def check_invoice_status(invoice_id):
    """
    Проверяет статус счета по invoice_id
    """
    url = f"{CRYPTOBOT_API_URL}/getInvoices"
    headers = {'Crypto-Pay-API-Token': CRYPTOBOT_TOKEN}
    params = {'invoice_ids': str(invoice_id)}

    try:
        response = requests.get(url, headers=headers, params=params, timeout=30)
        result = response.json()

        if result.get('ok') and result.get('result', {}).get('items'):
            invoice = result['result']['items'][0]
            return {
                'success': True,
                'status': invoice['status'],  # active, paid, expired
                'paid_at': invoice.get('paid_at'),
                'payload': invoice.get('payload')
            }
        return {'success': False, 'status': 'unknown'}

    except Exception as e:
        print(f"❌ Ошибка при проверке счета: {e}")
        return {'success': False, 'error': str(e)}


# ========== ФУНКЦИИ ДЛЯ РАБОТЫ С КАНАЛОМ ==========
def remove_expired_users():
    """Проверяет и удаляет пользователей с истекшей подпиской"""
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute('''
                   SELECT user_id, username, expires_at
                   FROM users_access
                   WHERE expires_at < datetime('now')
                     AND channel_member = 1
                   ''')

    expired_users = cursor.fetchall()

    for user_id, username, expires_at in expired_users:
        try:
            # Удаляем пользователя из канала
            bot.ban_chat_member(
                chat_id=CHANNEL_ID,
                user_id=user_id,
                until_date=int(time.time()) + 30
            )

            cursor.execute('''
                           UPDATE users_access
                           SET channel_member = 0
                           WHERE user_id = ?
                           ''', (user_id,))

            cursor.execute('''
                           INSERT
                           OR IGNORE INTO banned_users (user_id, username, reason)
                VALUES (?, ?, 'Подписка истекла')
                           ''', (user_id, username or f'id{user_id}'))

            print(f"⚠️ Удален пользователь {username} (ID: {user_id}) - подписка истекла")

            # Отправляем уведомление с обработкой ошибки
            try:
                bot.send_message(
                    user_id,
                    f"⚠️ *Ваша подписка истекла!*\n\n"
                    f"Доступ к приватному каналу закрыт.\n"
                    f"Чтобы продлить подписку, нажмите '💰 Купить доступ'.",
                    parse_mode='Markdown'
                )
            except Exception as e:
                if "403" in str(e) or "blocked" in str(e):
                    print(f"⚠️ Пользователь {user_id} заблокировал бота")
                else:
                    print(f"⚠️ Не удалось отправить уведомление пользователю {user_id}: {e}")

        except Exception as e:
            if "403" in str(e) or "blocked" in str(e):
                print(f"⚠️ Не удалось удалить пользователя {user_id} из канала (бот заблокирован?)")
            else:
                print(f"❌ Ошибка удаления пользователя {user_id}: {e}")

            cursor.execute('''
                           UPDATE users_access
                           SET channel_member = 0
                           WHERE user_id = ?
                           ''', (user_id,))

    conn.commit()
    conn.close()
    return len(expired_users)


# ========== ФОНОВАЯ ПРОВЕРКА ПОДПИСОК ==========
def subscription_checker():
    """Фоновая проверка подписок каждые 6 часов"""
    while True:
        try:
            deleted_count = remove_expired_users()
            if deleted_count > 0:
                print(f"🔄 Проверка подписок: удалено {deleted_count} пользователей")
            time.sleep(21600)  # 6 часов
        except Exception as e:
            print(f"❌ Ошибка в фоновой проверке: {e}")
            time.sleep(3600)


# Запускаем фоновую проверку
checker_thread = threading.Thread(target=subscription_checker, daemon=True)
checker_thread.start()


# ========== КОМАНДЫ БОТА ==========
@bot.message_handler(commands=['start', 'help'])
def start_command(message):
    """Обработчик команды /start"""
    user = message.from_user

    welcome_text = f"""
👋 Привет, {user.first_name}!

Я крипто-бот для продажи доступа к приватному каналу.

💎 *Что вы получите:*
- Эксклюзивный контент
- Закрытое сообщество
- Личные рекомендации

💰 *Стоимость:* {PRICE_IN_RUB} рублей (≈{PRICE_IN_USDT} USDT)
⏳ *Доступ:* 30 дней
💳 *Оплата:* Только через CryptoBot (USDT)

Нажмите *"💰 Купить доступ"* чтобы начать!
"""

    # Создаем меню
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add(
        types.KeyboardButton('💰 Купить доступ'),
        types.KeyboardButton('📊 Моя подписка'),
        types.KeyboardButton('📞 Поддержка')
    )

    safe_send_message(message.chat.id, welcome_text,
                      reply_markup=markup, parse_mode='Markdown')


@bot.message_handler(func=lambda m: m.text == '💰 Купить доступ')
def buy_access(message):
    """Покупка доступа"""
    user = message.from_user

    # Проверяем существующую подписку
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
                   SELECT expires_at
                   FROM users_access
                   WHERE user_id = ?
                     AND expires_at > datetime('now')
                   ''', (user.id,))

    existing = cursor.fetchone()
    conn.close()

    if existing:
        expires_date = datetime.strptime(existing[0], '%Y-%m-%d %H:%M:%S')
        days_left = (expires_date - datetime.now()).days

        markup = types.InlineKeyboardMarkup()
        markup.add(types.InlineKeyboardButton('✅ Продлить', callback_data='extend_subscription'))
        markup.add(types.InlineKeyboardButton('❌ Отмена', callback_data='cancel_extend'))

        safe_send_message(
            message.chat.id,
            f"ℹ️ *У вас уже есть активная подписка!*\n\n"
            f"Она истекает через {days_left} дней.\n"
            f"Если хотите продлить, нажмите кнопку ниже.",
            reply_markup=markup,
            parse_mode='Markdown'
        )
        return

    # Получаем актуальный курс
    global USDT_RATE, PRICE_IN_USDT
    USDT_RATE = get_usdt_rate()
    PRICE_IN_USDT = round(PRICE_IN_RUB / USDT_RATE, 2)

    # Создаем счет
    loading_msg = safe_send_message(message.chat.id, "🔄 Создаю счет для оплаты...")

    invoice = create_crypto_invoice(user.id)

    if not invoice['success']:
        if loading_msg:
            safe_edit_message(
                loading_msg.message_id,
                message.chat.id,
                "❌ Не удалось создать счет. Попробуйте позже."
            )
        return

    # Сохраняем username пользователя
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
                   UPDATE payments
                   SET username = ?
                   WHERE invoice_id = ?
                   ''', (user.username or f"id{user.id}", invoice['invoice_id']))
    conn.commit()
    conn.close()

    # Формируем сообщение с инструкцией
    instruction = f"""
💳 *ОПЛАТА ДОСТУПА*

💰 *Сумма:* {PRICE_IN_RUB} ₽ = {invoice['amount_usdt']} USDT
📊 *Курс:* 1 USDT = {USDT_RATE} ₽
⏳ *Срок действия счета:* 1 час

📝 *ИНСТРУКЦИЯ ПО ОПЛАТЕ:*

1. У вас должен быть установлен @CryptoBot
2. Нажмите кнопку *"💳 Оплатить через CryptoBot"*
3. В открывшемся окне подтвердите оплату
4. После оплаты нажмите *"✅ Я оплатил"*

🔗 *Ссылка для оплаты:*
`{invoice['pay_url']}`

✅ *После оплаты доступ придет автоматически*
"""

    markup = types.InlineKeyboardMarkup(row_width=1)
    markup.add(
        types.InlineKeyboardButton('💳 Оплатить через CryptoBot', url=invoice['pay_url']),
        types.InlineKeyboardButton('✅ Я оплатил', callback_data=f'check_{invoice["invoice_id"]}'),
        types.InlineKeyboardButton('❌ Отмена', callback_data='cancel_payment')
    )

    if loading_msg:
        safe_edit_message(
            loading_msg.message_id,
            message.chat.id,
            instruction,
            reply_markup=markup,
            parse_mode='Markdown'
        )


@bot.callback_query_handler(func=lambda call: call.data.startswith('check_'))
def check_payment(call):
    """Проверка статуса оплаты"""
    invoice_id = call.data.replace('check_', '')
    user_id = call.from_user.id

    bot.answer_callback_query(call.id, "🔍 Проверяю статус оплаты...")

    # Проверяем статус
    status_info = check_invoice_status(invoice_id)

    if not status_info['success']:
        safe_send_message(
            user_id,
            "❌ Не удалось проверить статус оплаты. Попробуйте позже."
        )
        return

    if status_info['status'] == 'paid':
        # Платеж успешен - выдаем доступ
        conn = get_db_connection()
        cursor = conn.cursor()

        # Получаем информацию о платеже
        cursor.execute('''
                       SELECT user_id, username, amount, rub_amount
                       FROM payments
                       WHERE invoice_id = ?
                         AND status = 'pending'
                       ''', (invoice_id,))

        payment = cursor.fetchone()

        if payment:
            user_id, username, amount_usdt, amount_rub = payment

            # Обновляем статус платежа
            cursor.execute('''
                           UPDATE payments
                           SET status  = 'paid',
                               paid_at = CURRENT_TIMESTAMP
                           WHERE invoice_id = ?
                           ''', (invoice_id,))

            # Проверяем существующую подписку
            cursor.execute('''
                           SELECT expires_at
                           FROM users_access
                           WHERE user_id = ?
                           ''', (user_id,))

            existing = cursor.fetchone()

            if existing:
                # Продлеваем
                cursor.execute('''
                               UPDATE users_access
                               SET expires_at     = datetime(expires_at, '+30 days'),
                                   access_granted = CURRENT_TIMESTAMP,
                                   channel_member = 1,
                                   username       = ?
                               WHERE user_id = ?
                               ''', (username, user_id))
                action = "продлена"
            else:
                # Новая подписка
                cursor.execute('''
                               INSERT INTO users_access (user_id, username, expires_at, channel_member)
                               VALUES (?, ?, datetime('now', '+30 days'), 1)
                               ''', (user_id, username))
                action = "активирована"

            conn.commit()

            # Отправляем сообщение об успехе
            success_msg = f"""
🎉 *ОПЛАТА ПОДТВЕРЖДЕНА!*

✅ Спасибо за покупку! Ваша подписка {action}.

💰 *Сумма:* {amount_rub} ₽ ({amount_usdt} USDT)
⏳ *Доступ:* 30 дней

🔗 *Ссылка на приватный канал:*
{PRIVATE_CHANNEL_LINK}

⚠️ *Не передавайте ссылку другим!*
"""

            safe_send_message(user_id, success_msg, parse_mode='Markdown')

            # Уведомляем админа
            safe_send_message(
                ADMIN_ID,
                f"💰 *Новый платеж!*\n"
                f"👤 Пользователь: @{username}\n"
                f"🆔 ID: {user_id}\n"
                f"💵 Сумма: {amount_rub} ₽ ({amount_usdt} USDT)\n"
                f"📅 Действие: {action}",
                parse_mode='Markdown'
            )

            bot.answer_callback_query(call.id, "✅ Оплата подтверждена!")

        conn.close()

    elif status_info['status'] == 'active':
        safe_send_message(
            user_id,
            "⏳ Платеж еще не поступил. Если вы оплатили, подождите 1-2 минуты и проверьте снова."
        )
    else:
        safe_send_message(
            user_id,
            "❌ Счет не оплачен или истек. Создайте новый счет."
        )


@bot.callback_query_handler(func=lambda call: call.data == 'cancel_payment')
def cancel_payment(call):
    """Отмена платежа"""
    bot.answer_callback_query(call.id, "❌ Платеж отменен")
    safe_send_message(
        call.from_user.id,
        "❌ Платеж отменен. Если хотите попробовать снова, нажмите '💰 Купить доступ'"
    )


@bot.callback_query_handler(func=lambda call: call.data == 'extend_subscription')
def extend_subscription(call):
    """Продление подписки"""
    bot.answer_callback_query(call.id, "🔄 Создаю счет для продления...")

    # Удаляем старое сообщение
    try:
        bot.delete_message(call.message.chat.id, call.message.message_id)
    except:
        pass

    # Создаем новый платеж (используем ту же функцию покупки)
    buy_access(call.message)


@bot.callback_query_handler(func=lambda call: call.data == 'cancel_extend')
def cancel_extend(call):
    """Отмена продления"""
    bot.answer_callback_query(call.id, "❌ Продление отменено")
    try:
        bot.delete_message(call.message.chat.id, call.message.message_id)
    except:
        pass


@bot.message_handler(func=lambda m: m.text == '📊 Моя подписка')
def check_subscription(message):
    """Проверка статуса подписки"""
    user_id = message.from_user.id

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute('''
                   SELECT expires_at
                   FROM users_access
                   WHERE user_id = ?
                     AND expires_at > datetime('now')
                   ''', (user_id,))

    subscription = cursor.fetchone()
    conn.close()

    if subscription:
        expires_at = subscription[0]
        expires_date = datetime.strptime(expires_at, '%Y-%m-%d %H:%M:%S')
        days_left = (expires_date - datetime.now()).days
        hours_left = int((expires_date - datetime.now()).seconds / 3600)

        status_text = f"""
✅ *У вас есть активная подписка!*

📅 *Истекает:* {expires_date.strftime('%d.%m.%Y %H:%M')}
⏳ *Осталось:* {days_left} дней {hours_left} часов

Чтобы продлить подписку, нажмите *"💰 Купить доступ"*
"""
    else:
        status_text = """
📭 *У вас нет активной подписки*

Нажмите *"💰 Купить доступ"* чтобы приобрести доступ к приватному каналу!
"""

    safe_send_message(message.chat.id, status_text, parse_mode='Markdown')


@bot.message_handler(func=lambda m: m.text == '📞 Поддержка')
def support_command(message):
    """Команда поддержки"""
    support_text = f"""
📞 *ПОДДЕРЖКА*

По всем вопросам обращайтесь к администратору:
{ADMIN_USERNAME}

📋 *Что указать в сообщении:*
1. Ваш ID: `{message.from_user.id}`
2. Проблему, с которой столкнулись
3. ID платежа (если есть)

⏰ *Время ответа:* 5-30 минут
"""
    safe_send_message(message.chat.id, support_text, parse_mode='Markdown')


# ========== АДМИН КОМАНДЫ ==========
@bot.message_handler(commands=['admin'])
def admin_panel(message):
    """Панель администратора"""
    if message.from_user.id != ADMIN_ID:
        safe_send_message(message.chat.id, "⛔ Доступ запрещен")
        return

    markup = types.InlineKeyboardMarkup(row_width=2)
    markup.add(
        types.InlineKeyboardButton('📊 Статистика', callback_data='admin_stats'),
        types.InlineKeyboardButton('👥 Активные', callback_data='admin_active'),
        types.InlineKeyboardButton('⏰ Проверить истекшие', callback_data='admin_check'),
        types.InlineKeyboardButton('💱 Курс USDT', callback_data='admin_rate')
    )

    safe_send_message(
        message.chat.id,
        "👑 *Панель администратора*",
        reply_markup=markup,
        parse_mode='Markdown'
    )


@bot.callback_query_handler(func=lambda call: call.data == 'admin_stats')
def admin_stats(call):
    """Статистика"""
    if call.from_user.id != ADMIN_ID:
        return

    conn = get_db_connection()
    cursor = conn.cursor()

    # Общая статистика
    cursor.execute("SELECT COUNT(*) FROM users_access WHERE expires_at > datetime('now')")
    active_users = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM payments WHERE status = 'paid'")
    total_payments = cursor.fetchone()[0]

    cursor.execute("SELECT SUM(rub_amount) FROM payments WHERE status = 'paid'")
    total_revenue = cursor.fetchone()[0] or 0

    cursor.execute("SELECT COUNT(*) FROM users_access WHERE expires_at < datetime('now') AND channel_member = 1")
    expired_to_remove = cursor.fetchone()[0]

    conn.close()

    stats_text = f"""
📊 *СТАТИСТИКА*

👥 Активных подписок: {active_users}
💰 Всего платежей: {total_payments}
💵 Общий доход: {total_revenue:.2f} ₽
⚠️ Истекших к удалению: {expired_to_remove}

💱 Текущий курс: 1 USDT = {USDT_RATE} ₽
💲 Цена: {PRICE_IN_RUB} ₽ = {PRICE_IN_USDT} USDT
"""

    bot.answer_callback_query(call.id)
    safe_send_message(call.from_user.id, stats_text, parse_mode='Markdown')


@bot.callback_query_handler(func=lambda call: call.data == 'admin_check')
def admin_check_expired(call):
    """Ручная проверка истекших"""
    if call.from_user.id != ADMIN_ID:
        return

    bot.answer_callback_query(call.id, "🔄 Проверяю...")
    deleted = remove_expired_users()

    safe_send_message(
        call.from_user.id,
        f"✅ Проверка завершена\nУдалено пользователей: {deleted}"
    )


@bot.callback_query_handler(func=lambda call: call.data == 'admin_rate')
def admin_rate(call):
    """Обновление курса"""
    if call.from_user.id != ADMIN_ID:
        return

    global USDT_RATE, PRICE_IN_USDT

    old_rate = USDT_RATE
    USDT_RATE = get_usdt_rate()
    PRICE_IN_USDT = round(PRICE_IN_RUB / USDT_RATE, 2)

    bot.answer_callback_query(call.id, "✅ Курс обновлен")
    safe_send_message(
        call.from_user.id,
        f"💱 *Курс обновлен*\n\n"
        f"Было: 1 USDT = {old_rate} ₽\n"
        f"Стало: 1 USDT = {USDT_RATE} ₽\n"
        f"Цена: {PRICE_IN_RUB} ₽ = {PRICE_IN_USDT} USDT",
        parse_mode='Markdown'
    )


@bot.callback_query_handler(func=lambda call: call.data == 'admin_active')
def admin_active(call):
    """Список активных подписок"""
    if call.from_user.id != ADMIN_ID:
        return

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute('''
                   SELECT username, user_id, expires_at
                   FROM users_access
                   WHERE expires_at > datetime('now')
                   ORDER BY expires_at LIMIT 20
                   ''')

    active = cursor.fetchall()
    conn.close()

    if not active:
        safe_send_message(call.from_user.id, "📭 Нет активных подписок")
        return

    text = "👥 *Активные подписки:*\n\n"
    for username, user_id, expires in active:
        expires_date = datetime.strptime(expires, '%Y-%m-%d %H:%M:%S')
        days_left = (expires_date - datetime.now()).days
        text += f"• @{username} (ID: {user_id}) - {days_left} дн.\n"

    safe_send_message(call.from_user.id, text, parse_mode='Markdown')


# ========== ИСПРАВЛЕННЫЙ БЛОК ЗАПУСКА ==========
if __name__ == '__main__':
    # Инициализация
    print("=" * 60)
    print("🔄 Инициализация базы данных...")
    init_db()

    # Сохраняем текущий курс
    save_exchange_rate('USDT', USDT_RATE, PRICE_IN_USDT)

    # Получаем информацию о боте
    try:
        bot_info = bot.get_me()
        print("=" * 60)
        print("✅ CRYPTO БОТ УСПЕШНО ЗАПУЩЕН!")
        print("=" * 60)
        print(f"📱 Username: @{bot_info.username}")
        print(f"💰 Цена: {PRICE_IN_RUB} ₽ = {PRICE_IN_USDT} USDT")
        print(f"💱 Курс: {USDT_RATE} ₽/USDT")
        print("=" * 60)
        print("🔄 Фоновая проверка подписок запущена")
        print("⏰ Автоматическое удаление каждые 6 часов")
        print("=" * 60)
        print("📱 Нажмите Ctrl+C для остановки")
        print("=" * 60)
    except Exception as e:
        print(f"⚠️ Предупреждение: {e}")

    # ПРОСТОЙ ЗАПУСК
    try:
        # Запускаем бота
        bot.polling(none_stop=True, interval=0, timeout=30)
    except KeyboardInterrupt:
        print("\n🛑 Бот остановлен пользователем")
    except Exception as e:
        print(f"\n❌ Ошибка: {e}")
        print("🔄 Перезапустите бота командой: python bot.py")