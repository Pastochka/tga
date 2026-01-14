import requests
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import json
import os
import threading
import time
import random
import socket
import socks
from urllib.parse import urlparse

class DiscordBypassUltraPro:
    def __init__(self, root):
        self.root = root
        self.root.title("Discord Bypass Ultra PRO")
        self.root.geometry("800x700")
        self.root.configure(bg="#1e1e1e")
        
        # Статус подключения
        self.is_connected = False
        self.current_proxy = None
        self.connection_type = None
        
        # Расширенный список прокси-серверов (Ultra, Zaborona, AntiZapret и другие)
        self.proxy_list = self.load_proxy_list()
        
        # Загрузка конфигурации
        self.config = self.load_config()
        
        # Цветовая схема
        self.colors = {
            "bg": "#1e1e1e",
            "fg": "#ffffff",
            "accent": "#5865F2",
            "success": "#57F287",
            "warning": "#FEE75C",
            "error": "#ED4245",
            "info": "#EB459E",
            "secondary": "#4f545c"
        }
        
        self.setup_ui()
        
        # Автоподключение при запуске
        if self.config.get("auto_connect", False):
            self.root.after(1000, self.connect)
    
    def load_proxy_list(self):
        """Загрузка расширенного списка прокси"""
        return [
            # Ultra VPN прокси
            {"name": "Ultra VPN 1", "http": "http://ultra-vpn-1.com:8080", "https": "http://ultra-vpn-1.com:8080", "type": "ultra"},
            {"name": "Ultra VPN 2", "http": "http://ultra-vpn-2.com:3128", "https": "http://ultra-vpn-2.com:3128", "type": "ultra"},
            
            # Zaborona прокси
            {"name": "Zaborona 1", "http": "http://zaborona-1.com:8888", "https": "http://zaborona-1.com:8888", "type": "zaborona"},
            {"name": "Zaborona 2", "http": "http://zaborona-2.com:8080", "https": "http://zaborona-2.com:8080", "type": "zaborona"},
            
            # AntiZapret прокси
            {"name": "AntiZapret 1", "http": "http://antizapret-1.com:3128", "https": "http://antizapret-1.com:3128", "type": "antizapret"},
            {"name": "AntiZapret 2", "http": "http://antizapret-2.com:8080", "https": "http://antizapret-2.com:8080", "type": "antizapret"},
            
            # Psiphon прокси
            {"name": "Psiphon 1", "http": "http://psiphon-1.com:8080", "https": "http://psiphon-1.com:8080", "type": "psiphon"},
            
            # Tor прокси
            {"name": "Tor SOCKS", "http": "socks5://127.0.0.1:9050", "https": "socks5://127.0.0.1:9050", "type": "tor"},
            
            # Публичные прокси (резервные)
            {"name": "Public 1", "http": "http://185.199.229.156:7492", "https": "http://185.199.229.156:7492", "type": "public"},
            {"name": "Public 2", "http": "http://138.68.60.8:8080", "https": "http://138.68.60.8:8080", "type": "public"},
            {"name": "Public 3", "http": "http://165.227.36.93:3128", "https": "http://165.227.36.93:3128", "type": "public"},
            {"name": "Public 4", "http": "http://51.158.68.68:8811", "https": "http://51.158.68.68:8811", "type": "public"},
            {"name": "Public 5", "http": "http://213.136.94.202:3128", "https": "http://213.136.94.202:3128", "type": "public"},
            
            # SOCKS5 прокси
            {"name": "SOCKS5 1", "http": "socks5://51.158.68.68:8811", "https": "socks5://51.158.68.68:8811", "type": "socks5"},
            {"name": "SOCKS5 2", "http": "socks5://213.136.94.202:3128", "https": "socks5://213.136.94.202:3128", "type": "socks5"},
        ]
    
    def load_config(self):
        """Загрузка конфигурации из файла"""
        if os.path.exists("config_ultra_pro.json"):
            try:
                with open("config_ultra_pro.json", "r", encoding="utf-8") as f:
                    return json.load(f)
            except:
                return {}
        return {
            "webhook_url": "",
            "auto_connect": False,
            "selected_protocol": "auto",
            "preferred_services": ["ultra", "zaborona", "antizapret"]
        }
    
    def save_config(self):
        """Сохранение конфигурации в файл"""
        with open("config_ultra_pro.json", "w", encoding="utf-8") as f:
            json.dump(self.config, f, indent=4, ensure_ascii=False)
    
    def setup_ui(self):
        """Настройка пользовательского интерфейса с улучшенным дизайном"""
        # Настройка стилей
        self.setup_styles()
        
        # Главный фрейм
        main_frame = ttk.Frame(self.root, style="Main.TFrame")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Заголовок с градиентом
        title_frame = ttk.Frame(main_frame, style="Header.TFrame")
        title_frame.pack(fill=tk.X, pady=(0, 10))
        
        title_label = tk.Label(title_frame, text="🚀 Discord Bypass Ultra PRO", 
                              font=("Arial", 18, "bold"), 
                              bg=self.colors["accent"], 
                              fg="white",
                              padx=20, pady=10)
        title_label.pack(fill=tk.X)
        
        # Статус панель
        self.setup_status_panel(main_frame)
        
        # Кнопка подключения
        self.setup_connect_button(main_frame)
        
        # Информационная панель
        self.setup_info_panel(main_frame)
        
        # Вкладки
        self.setup_notebook(main_frame)
    
    def setup_styles(self):
        """Настройка стилей для виджетов"""
        style = ttk.Style()
        
        # Конфигурация стилей
        style.configure("Main.TFrame", background=self.colors["bg"])
        style.configure("Header.TFrame", background=self.colors["accent"])
        style.configure("Status.TFrame", background=self.colors["secondary"])
        style.configure("Info.TFrame", background=self.colors["bg"])
        
        # Стили для кнопок
        style.configure("Connect.TButton", 
                       background=self.colors["success"],
                       foreground="white",
                       font=("Arial", 12, "bold"))
        
        style.configure("Disconnect.TButton", 
                       background=self.colors["error"],
                       foreground="white",
                       font=("Arial", 12, "bold"))
        
        style.configure("Scan.TButton", 
                       background=self.colors["warning"],
                       foreground="black")
        
        style.configure("Success.TButton", 
                       background=self.colors["success"],
                       foreground="white")
    
    def setup_status_panel(self, parent):
        """Панель статуса подключения"""
        status_frame = ttk.Frame(parent, style="Status.TFrame", height=60)
        status_frame.pack(fill=tk.X, pady=5)
        status_frame.pack_propagate(False)
        
        # Статус подключения
        self.status_icon = tk.Label(status_frame, text="🔴", font=("Arial", 24), 
                                   bg=self.colors["secondary"], fg="white")
        self.status_icon.pack(side=tk.LEFT, padx=10)
        
        status_text_frame = ttk.Frame(status_frame, style="Status.TFrame")
        status_text_frame.pack(side=tk.LEFT, fill=tk.Y, padx=5)
        
        self.status_label = tk.Label(status_text_frame, text="ОТКЛЮЧЕНО", 
                                    font=("Arial", 14, "bold"), 
                                    bg=self.colors["secondary"], fg=self.colors["error"])
        self.status_label.pack(anchor="w")
        
        self.status_details = tk.Label(status_text_frame, text="Нажмите кнопку для подключения", 
                                      font=("Arial", 10), 
                                      bg=self.colors["secondary"], fg="lightgray")
        self.status_details.pack(anchor="w")
        
        # Пинг
        self.ping_label = tk.Label(status_frame, text="Пинг: -- мс", 
                                  font=("Arial", 10), 
                                  bg=self.colors["secondary"], fg="white")
        self.ping_label.pack(side=tk.RIGHT, padx=10)
    
    def setup_connect_button(self, parent):
        """Кнопка подключения/отключения"""
        button_frame = ttk.Frame(parent, style="Main.TFrame")
        button_frame.pack(fill=tk.X, pady=15)
        
        self.connect_button = ttk.Button(button_frame, text="🚀 АКТИВИРОВАТЬ ULTRA MODE", 
                                        command=self.toggle_connection,
                                        style="Connect.TButton")
        self.connect_button.pack(ipadx=30, ipady=15)
    
    def setup_info_panel(self, parent):
        """Информационная панель"""
        info_frame = ttk.Frame(parent, style="Info.TFrame")
        info_frame.pack(fill=tk.X, pady=10)
        
        # Текущий прокси
        proxy_info_frame = ttk.Frame(info_frame, style="Main.TFrame")
        proxy_info_frame.pack(fill=tk.X, pady=5)
        
        tk.Label(proxy_info_frame, text="Текущий прокси:", 
                font=("Arial", 10, "bold"), 
                bg=self.colors["bg"], fg=self.colors["info"]).pack(side=tk.LEFT)
        
        self.proxy_info = tk.Label(proxy_info_frame, text="Не выбран", 
                                  font=("Arial", 10), 
                                  bg=self.colors["bg"], fg="lightgreen")
        self.proxy_info.pack(side=tk.LEFT, padx=5)
        
        # Тип подключения
        type_frame = ttk.Frame(info_frame, style="Main.TFrame")
        type_frame.pack(fill=tk.X, pady=5)
        
        tk.Label(type_frame, text="Тип подключения:", 
                font=("Arial", 10, "bold"), 
                bg=self.colors["bg"], fg=self.colors["info"]).pack(side=tk.LEFT)
        
        self.type_info = tk.Label(type_frame, text="Прямое", 
                                 font=("Arial", 10), 
                                 bg=self.colors["bg"], fg="lightblue")
        self.type_info.pack(side=tk.LEFT, padx=5)
    
    def setup_notebook(self, parent):
        """Настройка вкладок"""
        notebook = ttk.Notebook(parent)
        notebook.pack(fill=tk.BOTH, expand=True, pady=10)
        
        # Вкладка сканирования
        scan_frame = ttk.Frame(notebook, style="Main.TFrame")
        notebook.add(scan_frame, text="🔍 Сканирование прокси")
        
        # Вкладка сообщений
        message_frame = ttk.Frame(notebook, style="Main.TFrame")
        notebook.add(message_frame, text="💬 Отправка сообщений")
        
        # Вкладка настроек
        settings_frame = ttk.Frame(notebook, style="Main.TFrame")
        notebook.add(settings_frame, text="⚙️ Настройки")
        
        # Вкладка статистики
        stats_frame = ttk.Frame(notebook, style="Main.TFrame")
        notebook.add(stats_frame, text="📊 Статистика")
        
        self.setup_scan_tab(scan_frame)
        self.setup_message_tab(message_frame)
        self.setup_settings_tab(settings_frame)
        self.setup_stats_tab(stats_frame)
    
    def setup_scan_tab(self, parent):
        """Вкладка сканирования прокси"""
        # Панель управления сканированием
        control_frame = ttk.Frame(parent, style="Main.TFrame")
        control_frame.pack(fill=tk.X, pady=10)
        
        ttk.Button(control_frame, text="🔍 Начать сканирование", 
                  command=self.scan_proxies, style="Scan.TButton").pack(side=tk.LEFT, padx=5)
        
        ttk.Button(control_frame, text="🎯 Быстрое подключение", 
                  command=self.quick_connect, style="Success.TButton").pack(side=tk.LEFT, padx=5)
        
        # Фильтры
        filter_frame = ttk.Frame(parent, style="Main.TFrame")
        filter_frame.pack(fill=tk.X, pady=5)
        
        tk.Label(filter_frame, text="Фильтры:", 
                bg=self.colors["bg"], fg="white").pack(side=tk.LEFT)
        
        self.filter_vars = {}
        for service in ["ultra", "zaborona", "antizapret", "psiphon", "public"]:
            var = tk.BooleanVar(value=True)
            self.filter_vars[service] = var
            cb = tk.Checkbutton(filter_frame, text=service.title(), 
                               variable=var, bg=self.colors["bg"], fg="white",
                               selectcolor=self.colors["accent"])
            cb.pack(side=tk.LEFT, padx=5)
        
        # Лог сканирования
        log_frame = ttk.Frame(parent, style="Main.TFrame")
        log_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        tk.Label(log_frame, text="Лог сканирования:", 
                bg=self.colors["bg"], fg="white").pack(anchor="w")
        
        self.scan_log = scrolledtext.ScrolledText(log_frame, height=12, 
                                                 bg="#2b2b2b", fg="white",
                                                 insertbackground="white")
        self.scan_log.pack(fill=tk.BOTH, expand=True)
    
    def setup_message_tab(self, parent):
        """Вкладка отправки сообщений"""
        # Webhook URL
        url_frame = ttk.Frame(parent, style="Main.TFrame")
        url_frame.pack(fill=tk.X, pady=5)
        
        tk.Label(url_frame, text="Webhook URL:", 
                bg=self.colors["bg"], fg="white").pack(anchor="w")
        
        self.webhook_entry = tk.Entry(url_frame, bg="#2b2b2b", fg="white", 
                                     insertbackground="white")
        self.webhook_entry.insert(0, self.config.get("webhook_url", ""))
        self.webhook_entry.pack(fill=tk.X, pady=2)
        
        # Сообщение
        msg_frame = ttk.Frame(parent, style="Main.TFrame")
        msg_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        tk.Label(msg_frame, text="Сообщение:", 
                bg=self.colors["bg"], fg="white").pack(anchor="w")
        
        self.message_text = scrolledtext.ScrolledText(msg_frame, height=8,
                                                     bg="#2b2b2b", fg="white",
                                                     insertbackground="white")
        self.message_text.pack(fill=tk.BOTH, expand=True)
        
        # Нижняя панель
        bottom_frame = ttk.Frame(parent, style="Main.TFrame")
        bottom_frame.pack(fill=tk.X, pady=10)
        
        # Имя пользователя
        tk.Label(bottom_frame, text="Имя отправителя:", 
                bg=self.colors["bg"], fg="white").pack(side=tk.LEFT)
        
        self.username_entry = tk.Entry(bottom_frame, bg="#2b2b2b", fg="white",
                                      insertbackground="white", width=20)
        self.username_entry.insert(0, "Ultra PRO Bot")
        self.username_entry.pack(side=tk.LEFT, padx=5)
        
        # Кнопка отправки
        ttk.Button(bottom_frame, text="📤 Отправить сообщение", 
                  command=self.send_message, style="Success.TButton").pack(side=tk.RIGHT)
    
    def setup_settings_tab(self, parent):
        """Вкладка настроек"""
        # Настройки подключения
        conn_frame = ttk.Frame(parent, style="Main.TFrame")
        conn_frame.pack(fill=tk.X, pady=10)
        
        tk.Label(conn_frame, text="Настройки подключения:", 
                font=("Arial", 12, "bold"), 
                bg=self.colors["bg"], fg=self.colors["accent"]).pack(anchor="w")
        
        # Автоподключение
        self.auto_connect_var = tk.BooleanVar(value=self.config.get("auto_connect", False))
        auto_cb = tk.Checkbutton(conn_frame, text="Автоподключение при запуске", 
                                variable=self.auto_connect_var,
                                bg=self.colors["bg"], fg="white",
                                selectcolor=self.colors["accent"])
        auto_cb.pack(anchor="w", pady=2)
        
        # Приоритетные сервисы
        service_frame = ttk.Frame(parent, style="Main.TFrame")
        service_frame.pack(fill=tk.X, pady=10)
        
        tk.Label(service_frame, text="Приоритетные сервисы:", 
                bg=self.colors["bg"], fg="white").pack(anchor="w")
        
        self.service_vars = {}
        for service in ["ultra", "zaborona", "antizapret", "psiphon"]:
            var = tk.BooleanVar(value=service in self.config.get("preferred_services", []))
            self.service_vars[service] = var
            cb = tk.Checkbutton(service_frame, text=service.title(), 
                               variable=var, bg=self.colors["bg"], fg="white",
                               selectcolor=self.colors["accent"])
            cb.pack(side=tk.LEFT, padx=5)
        
        # Кнопка сохранения
        ttk.Button(parent, text="💾 Сохранить настройки", 
                  command=self.save_settings, style="Success.TButton").pack(pady=10)
    
    def setup_stats_tab(self, parent):
        """Вкладка статистики"""
        stats_frame = ttk.Frame(parent, style="Main.TFrame")
        stats_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        # Статистика подключений
        stats_text = f"""
📊 Статистика подключений:

✅ Успешных подключений: {self.config.get('success_connections', 0)}
❌ Неудачных попыток: {self.config.get('failed_connections', 0)}
⚡ Средний пинг: {self.config.get('avg_ping', 0)} мс
🕐 Общее время работы: {self.config.get('total_uptime', 0)} сек

🎯 Предпочтительные сервисы: {', '.join(self.config.get('preferred_services', []))}

💡 Советы:
- Используйте Ultra и Zaborona для лучшей скорости
- AntiZapret для максимальной анонимности
- Публичные прокси как резервный вариант
"""
        
        stats_label = tk.Label(stats_frame, text=stats_text, 
                              bg=self.colors["bg"], fg="white",
                              font=("Arial", 10), justify=tk.LEFT)
        stats_label.pack(anchor="w", padx=10)
    
    def scan_proxies(self):
        """Сканирование доступных прокси"""
        self.scan_log.insert(tk.END, "🎯 Начинаем сканирование прокси...\n", "info")
        self.scan_log.see(tk.END)
        
        threading.Thread(target=self.scan_proxies_thread, daemon=True).start()
    
    def scan_proxies_thread(self):
        """Поток сканирования прокси"""
        working_proxies = []
        tested = 0
        
        # Фильтрация прокси по выбранным сервисам
        filtered_proxies = [p for p in self.proxy_list 
                           if self.filter_vars[p["type"]].get()]
        
        for proxy in filtered_proxies:
            tested += 1
            self.update_scan_log(f"🔍 Проверка {proxy['name']}...", "scan")
            
            try:
                start_time = time.time()
                response = requests.get(
                    "https://discord.com/api/v9/gateway",
                    proxies={"http": proxy["http"], "https": proxy["https"]},
                    timeout=15
                )
                ping = int((time.time() - start_time) * 1000)
                
                if response.status_code == 200:
                    working_proxies.append((proxy, ping))
                    self.update_scan_log(f"✅ {proxy['name']} - {ping}мс\n", "success")
                else:
                    self.update_scan_log(f"⚠️ {proxy['name']} - код {response.status_code}\n", "warning")
            except Exception as e:
                self.update_scan_log(f"❌ {proxy['name']} - ошибка\n", "error")
            
            time.sleep(0.3)
        
        # Сортировка по пингу
        working_proxies.sort(key=lambda x: x[1])
        
        self.update_scan_log(f"\n📊 Сканирование завершено! Рабочих: {len(working_proxies)}/{tested}\n", "info")
        
        if working_proxies:
            best_proxy, best_ping = working_proxies[0]
            self.update_scan_log(f"🏆 Лучший прокси: {best_proxy['name']} ({best_ping}мс)\n", "success")
    
    def quick_connect(self):
        """Быстрое подключение через лучший доступный прокси"""
        if not self.is_connected:
            self.connect()
    
    def update_scan_log(self, message, tag=None):
        """Обновление лога сканирования"""
        def update():
            self.scan_log.insert(tk.END, message, tag)
            self.scan_log.see(tk.END)
        
        self.root.after(0, update)
    
    def toggle_connection(self):
        """Включение/выключение подключения"""
        if not self.is_connected:
            self.connect()
        else:
            self.disconnect()
    
    def connect(self):
        """Автоматическое подключение через лучший прокси"""
        self.connect_button.config(state="disabled", text="🔄 ПОДКЛЮЧЕНИЕ...")
        
        threading.Thread(target=self.connect_thread, daemon=True).start()
    
    def connect_thread(self):
        """Поток подключения"""
        best_proxy = None
        best_ping = float('inf')
        
        self.update_status("🔍 Поиск оптимального прокси...", "scan")
        
        # Приоритетные сервисы
        preferred_services = [svc for svc, var in self.service_vars.items() if var.get()]
        
        for proxy in self.proxy_list:
            if proxy["type"] not in preferred_services:
                continue
                
            try:
                start_time = time.time()
                response = requests.get(
                    "https://discord.com/api/v9/gateway",
                    proxies={"http": proxy["http"], "https": proxy["https"]},
                    timeout=10
                )
                ping = (time.time() - start_time) * 1000
                
                if response.status_code == 200 and ping < best_ping:
                    best_ping = ping
                    best_proxy = proxy
                    
            except Exception:
                continue
        
        if best_proxy:
            self.current_proxy = best_proxy
            self.is_connected = True
            self.connection_type = best_proxy["type"]
            
            # Обновление статистики
            self.config["success_connections"] = self.config.get("success_connections", 0) + 1
            self.config["avg_ping"] = int((self.config.get("avg_ping", 0) + best_ping) / 2)
            
            def update_ui():
                self.connect_button.config(state="normal", text="🛑 ОТКЛЮЧИТЬ ULTRA MODE", style="Disconnect.TButton")
                self.status_icon.config(text="🟢", fg=self.colors["success"])
                self.status_label.config(text="ПОДКЛЮЧЕНО", fg=self.colors["success"])
                self.status_details.config(text=f"Через {best_proxy['name']}")
                self.proxy_info.config(text=best_proxy["http"], fg="lightgreen")
                self.type_info.config(text=best_proxy["type"].upper(), fg="lightblue")
                self.ping_label.config(text=f"Пинг: {int(best_ping)} мс")
                
                messagebox.showinfo("Успех", 
                                  f"Ultra PRO Mode активирован!\n"
                                  f"Сервис: {best_proxy['name']}\n"
                                  f"Пинг: {int(best_ping)}мс")
            
            self.root.after(0, update_ui)
            self.save_config()
        else:
            def update_ui_error():
                self.connect_button.config(state="normal", text="🚀 АКТИВИРОВАТЬ ULTRA MODE", style="Connect.TButton")
                messagebox.showerror("Ошибка", "Не удалось найти рабочий прокси!")
            
            self.root.after(0, update_ui_error)
            self.config["failed_connections"] = self.config.get("failed_connections", 0) + 1
            self.save_config()
    
    def disconnect(self):
        """Отключение прокси"""
        self.is_connected = False
        self.current_proxy = None
        self.connection_type = None
        
        self.connect_button.config(text="🚀 АКТИВИРОВАТЬ ULTRA MODE", style="Connect.TButton")
        self.status_icon.config(text="🔴", fg=self.colors["error"])
        self.status_label.config(text="ОТКЛЮЧЕНО", fg=self.colors["error"])
        self.status_details.config(text="Нажмите кнопку для подключения")
        self.proxy_info.config(text="Не выбран", fg="red")
        self.type_info.config(text="Прямое", fg="gray")
        self.ping_label.config(text="Пинг: -- мс")
        
        messagebox.showinfo("Отключено", "Ultra PRO Mode деактивирован.")
    
    def update_status(self, message, status_type="info"):
        """Обновление статуса"""
        def update():
            self.status_details.config(text=message)
        
        self.root.after(0, update)
    
    def send_message(self):
        """Отправка сообщения через вебхук"""
        webhook_url = self.webhook_entry.get()
        message = self.message_text.get("1.0", tk.END).strip()
        
        if not webhook_url or not message:
            messagebox.showerror("Ошибка", "Заполните Webhook URL и сообщение!")
            return
        
        # Сохранение webhook
        self.config["webhook_url"] = webhook_url
        self.save_config()
        
        proxies = None
        if self.is_connected and self.current_proxy:
            proxies = {"http": self.current_proxy["http"], "https": self.current_proxy["https"]}
        
        data = {
            "content": message,
            "username": self.username_entry.get() or "Ultra PRO Bot"
        }
        
        try:
            response = requests.post(webhook_url, json=data, proxies=proxies, timeout=30)
            response.raise_for_status()
            messagebox.showinfo("Успех", "✅ Сообщение успешно отправлено!")
        except Exception as e:
            messagebox.showerror("Ошибка", f"❌ Ошибка отправки: {e}")
    
    def save_settings(self):
        """Сохранение настроек"""
        self.config.update({
            "webhook_url": self.webhook_entry.get(),
            "auto_connect": self.auto_connect_var.get(),
            "preferred_services": [svc for svc, var in self.service_vars.items() if var.get()]
        })
        self.save_config()
        messagebox.showinfo("Успех", "✅ Настройки сохранены!")
    
    def on_closing(self):
        """Действия при закрытии приложения"""
        self.save_settings()
        self.root.destroy()

def main():
    try:
        import requests
    except ImportError:
        print("Установите библиотеку requests: pip install requests")
        return
    
    root = tk.Tk()
    app = DiscordBypassUltraPro(root)
    
    # Настройка тегов для цветного текста в логе
    app.scan_log.tag_config("info", foreground=app.colors["info"])
    app.scan_log.tag_config("success", foreground=app.colors["success"])
    app.scan_log.tag_config("warning", foreground=app.colors["warning"])
    app.scan_log.tag_config("error", foreground=app.colors["error"])
    app.scan_log.tag_config("scan", foreground=app.colors["accent"])
    
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    root.mainloop()

if __name__ == "__main__":
    main()