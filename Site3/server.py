#!/usr/bin/env python3
"""
Простой HTTP-сервер для раздачи сайта Site3.
Пока сервер запущен — сайт доступен в браузере по указанному порту.
"""

import http.server
import socketserver
import webbrowser
import os
import sys
import socket

# Порт, на котором будет работать сайт Site3
PORT = 8004  # Используем порт 8004 для Site3

# Папка с сайтом — та же, где лежит этот скрипт
DIRECTORY = os.path.dirname(os.path.abspath(__file__))


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=DIRECTORY, **kwargs)
    
    def end_headers(self):
        # Отключаем кэширование для HTML файлов
        if self.path.endswith('.html') or self.path == '/' or self.path == '':
            self.send_header('Cache-Control', 'no-cache, no-store, must-revalidate, max-age=0')
            self.send_header('Pragma', 'no-cache')
            self.send_header('Expires', '0')
            self.send_header('Last-Modified', self.date_time_string())
        # Кэширование для статических ресурсов (CSS, JS, изображения)
        elif self.path.endswith(('.css', '.js', '.jpg', '.jpeg', '.png', '.gif', '.webp')):
            self.send_header('Cache-Control', 'public, max-age=31536000')  # 1 год
        super().end_headers()
    
    def do_GET(self):
        # Для корневого пути всегда отдаем index.html
        if self.path == '/' or self.path == '':
            self.path = '/index.html'
        super().do_GET()


def get_local_ip():
    """Узнать IP компьютера в локальной сети (для доступа с телефона)."""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return None


def main():
    os.chdir(DIRECTORY)

    try:
        with socketserver.TCPServer(("", PORT), Handler) as httpd:
            url = f"http://127.0.0.1:{PORT}"
            print(f"Сайт Site3 запущен: {url}")
            local_ip = get_local_ip()
            if local_ip:
                print(f"С телефона (тот же Wi‑Fi): http://{local_ip}:{PORT}")
                print(f"  Страница приглашения: http://{local_ip}:{PORT}/")
            print(f"Папка: {DIRECTORY}")
            print("Остановить: Ctrl+C")
            print("-" * 40)
            # Открываем сайт в браузере по умолчанию
            print(f"Открываю браузер: {url}")
            webbrowser.open(url)
            httpd.serve_forever()
    except OSError as e:
        if e.errno == 48 or "Address already in use" in str(e):
            print(f"Порт {PORT} занят. Запустите с другим портом: python3 server.py 8080")
        else:
            print(e)
        sys.exit(1)
    except KeyboardInterrupt:
        print("\nСервер остановлен.")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        try:
            PORT = int(sys.argv[1])
        except ValueError:
            print("Порт должен быть числом, например: python server.py 8080")
            sys.exit(1)
    main()
