#!/usr/bin/env python3
"""
Сервер для Site3.
Для публичного доступа запустите ngrok вручную в другом терминале: ngrok http 8004
"""

import http.server
import socketserver
import os
import sys
import gzip
import io

PORT = 8004  # Используем порт 8004 для Site3
DIRECTORY = os.path.dirname(os.path.abspath(__file__))


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=DIRECTORY, **kwargs)
    
    def end_headers(self):
        # Кэширование для статических ресурсов (CSS, JS, изображения) - ускоряет загрузку
        if self.path.endswith(('.css', '.js', '.jpg', '.jpeg', '.png', '.gif', '.webp')):
            self.send_header('Cache-Control', 'public, max-age=86400')  # 1 день
        # Отключаем кэширование для HTML файлов
        elif self.path.endswith('.html') or self.path == '/' or self.path == '':
            self.send_header('Cache-Control', 'no-cache, no-store, must-revalidate')
        # Добавляем заголовок для пропуска страницы предупреждения ngrok
        self.send_header('ngrok-skip-browser-warning', 'true')
        super().end_headers()
    
    def do_GET(self):
        # Для корневого пути всегда отдаем index.html
        if self.path == '/' or self.path == '':
            self.path = '/index.html'
        
        # Определяем тип контента для сжатия
        content_type = 'text/html'
        if self.path.endswith('.css'):
            content_type = 'text/css'
        elif self.path.endswith('.js'):
            content_type = 'application/javascript'
        
        # Если это большой файл (CSS/JS), используем сжатие для ускорения загрузки через ngrok
        if self.path.endswith(('.css', '.js')):
            try:
                file_path = os.path.join(DIRECTORY, self.path.lstrip('/'))
                if os.path.exists(file_path) and os.path.isfile(file_path):
                    with open(file_path, 'rb') as f:
                        content = f.read()
                    
                    # Сжимаем если клиент поддерживает gzip (уменьшает размер в 3-5 раз)
                    accept_encoding = self.headers.get('Accept-Encoding', '')
                    if 'gzip' in accept_encoding and len(content) > 1024:  # Сжимаем файлы больше 1KB
                        compressed = io.BytesIO()
                        with gzip.GzipFile(fileobj=compressed, mode='wb', compresslevel=6) as gz:
                            gz.write(content)
                        compressed.seek(0)
                        compressed_content = compressed.read()
                        self.send_response(200)
                        self.send_header('Content-Type', content_type)
                        self.send_header('Content-Encoding', 'gzip')
                        self.send_header('Content-Length', str(len(compressed_content)))
                        self.end_headers()
                        self.wfile.write(compressed_content)
                        return
            except Exception:
                pass  # Если ошибка, используем стандартную обработку
        
        super().do_GET()
    
    def log_error(self, format, *args):
        # Подавляем ошибки BrokenPipeError и ConnectionResetError - это нормальное поведение
        if len(args) > 0:
            error_str = str(args[-1]) if args else ""
            if "Broken pipe" in error_str or "Connection reset by peer" in error_str:
                return  # Не логируем эти ошибки
        super().log_error(format, *args)
    
    def copyfile(self, source, outputfile):
        # Обрабатываем BrokenPipeError и ConnectionResetError при отправке файлов
        try:
            super().copyfile(source, outputfile)
        except (BrokenPipeError, ConnectionResetError):
            # Клиент закрыл соединение - это нормально, просто игнорируем
            pass


def main():
    global PORT
    os.chdir(DIRECTORY)
    
    # Пробуем найти свободный порт
    port = PORT
    for _ in range(10):
        try:
            httpd = socketserver.TCPServer(("", port), Handler)
            PORT = port  # Обновляем глобальный PORT на фактически используемый
            break
        except OSError as e:
            if e.errno == 48:  # Address already in use
                port += 1
                continue
            raise
    else:
        print(f"Не удалось найти свободный порт (пробовали {PORT}..{port-1})")
        return
    
    print(f"Сайт Site3 запущен на порту {PORT}: http://127.0.0.1:{PORT}")
    print()
    print("Для публичного доступа запустите ngrok в другом терминале:")
    print(f"  ngrok http {PORT}")
    print()
    print("Остановить сервер: Ctrl+C")
    print()
    
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nСервер остановлен.")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        try:
            PORT = int(sys.argv[1])
        except ValueError:
            print("Порт — число, например: python3 server_public.py 8080")
            sys.exit(1)
    main()
