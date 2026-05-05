# -Currency-Converter

**Автор:** Ловков Глеб 

Простое GUI-приложение для конвертации валют с использованием ExchangeRate-API.  
Сохраняет историю операций в JSON-файл.

## Как получить API-ключ

1. Перейдите на [ExchangeRate-API](https://www.exchangerate-api.com/).
2. Зарегистрируйтесь и войдите в личный кабинет.
3. Скопируйте ключ из раздела **API Keys** (Free Plan).
4. В файле `main.py` замените `API_KEY = "YOUR_API_KEY"` на ваш ключ.

## Запуск приложения

1. Установите Python 3.7 или выше.
2. Установите зависимости:
   ```bash
   pip install requests
