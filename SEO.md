# SEO: запуск на официальном адресе

Временная версия остаётся с `noindex`: не подавайте её на индексацию и не отправляйте черновой sitemap. На GitHub Pages проекта файл из подкаталога не заменяет robots.txt в корне хоста. [Как размещается robots.txt](https://developers.google.com/search/docs/crawling-indexing/robots/robots_txt).

После привязки официального адреса и отдельного решения о публикации:

1. Запустите `python3 scripts/prepare-pages.py https://ВАШ-ОФИЦИАЛЬНЫЙ-ДОМЕН/ --ready`. Команда не деплоит.
2. Разместите содержимое `dist/` и проверьте HTTPS, главную, `/robots.txt`, `/sitemap.xml` и картинку Open Graph. Канонический URL и карта сайта должны указывать на один и тот же адрес. Черновики документов в карту не попадают.
3. Подтвердите права на сайт в Яндекс Вебмастере и Google Search Console, добавьте именно карту официального адреса. [Яндекс: использование Sitemap](https://yandex.ru/support/webmaster/ru/controlling-robot/sitemap) · [Google: создание и отправка Sitemap](https://developers.google.com/search/docs/crawling-indexing/sitemaps/build-sitemap).
4. Проверяйте сначала статус главной, затем показы по запросам. Sitemap помогает обнаружить страницу, но не гарантирует её попадание в поиск. Переезд временной страницы и подключение аналитики не входят в этот шаг.
