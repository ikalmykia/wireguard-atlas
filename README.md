# WireGuard IP Atlas

[Открыть сайт](https://ikalmykia.github.io/wireguard-atlas/).

Конструктор AllowedIPs: сервисы, IPv4/IPv6, импорт локального конфига, точное сравнение покрытия, DNS и экспорт.

## Источники и обновление

Общественная база [iamwildtuna](https://gist.github.com/iamwildtuna/7772b7c84a11bf6e1385f23096a73a15) и официальные источники Cloudflare, Telegram, Google, GitHub, OpenAI Voice. Ежедневный workflow в 03:17 UTC обновляет data/services.json, сохраняет последнее успешное значение каждого источника при ошибках, записывает историю в git и публикует сайт. Интерфейс также поддерживает прямые запросы. Дата загрузки не доказывает актуальность каждого адреса.

## Публикация

Settings → Pages → Source → GitHub Actions. Затем Actions → Refresh IP database and deploy → Run workflow (ветка cursor-test). Если изменится основная ветка, обновите ветку в workflow.

## Тесты

    node --check assets/atlas.js
    node --test tests/cidr.test.cjs
    python3 scripts/test_update.py
    python3 scripts/update-data.py
    python3 -m http.server 8000

## Структура

index.html — интерфейс; assets/cidr.js — операции над сетями; assets/atlas.js — контроллер; scripts/update-data.py — получение публичных данных; data/services.json — снимок; tests/ — тесты.

## Ограничения

Не гарантируется принадлежность всех IP или доступность сервиса. Общие сети CDN и облаков охватывают сторонние сайты. Неизвестные разделы Gist пропускаются. DNS показывает отдельные текущие ответы, а не все серверы. Личные конфиги не отправляются и не публикуются; DNS-запросы передают выбранные домены Google. Проверяйте маршруты до замены. Встроенные резервные списки не проверяются при каждом открытии.
