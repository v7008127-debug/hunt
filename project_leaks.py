#!/usr/bin/env python3
"""
ПРОЕКТ 1: УТЕЧКИ (LEAKS)
Поиск секретов и проверка баз данных
"""

import sys
import os
import subprocess
from s3hunter_core import S3Analytics

def scan_local_files():
    """Сканирование локальной папки на секреты"""
    target_dir = input("\n📂 Введите путь к папке для сканирования: ").strip()
    if not os.path.exists(target_dir):
        print("❌ Папка не найдена!")
        return

    print(f"\n🔍 Сканирую файлы в: {target_dir}...")
    analytics = S3Analytics()
    found_count = 0

    for root, dirs, files in os.walk(target_dir):
        for file in files:
            file_path = os.path.join(root, file)
            try:
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                
                # Используем ядро аналитики для поиска секретов
                result = analytics.check_object_sensitivity(file, content)
                
                if result['score'] > 0:
                    print(f"\n⚠️  Найдено в {file}:")
                    print(f"   Уровень угрозы: {result['threat_level']}")
                    for pattern in result['patterns_found']:
                        print(f"   - {pattern}")
                    found_count += 1
            except Exception as e:
                continue
    
    print(f"\n✅ Сканирование завершено. Найдено подозрительных файлов: {found_count}")
    input("\nНажмите Enter для продолжения...")

def main():
    while True:
        print("\n" + "="*60)
        print("💧 ПРОЕКТ 1: УТЕЧКИ (LEAKS)")
        print("="*60)
        print("1️⃣  Поиск в базах утечек (HIBP, DeHashed)")
        print("2️⃣  Поиск секретов в локальных файлах")
        print("3️⃣  Настройка API ключей (OSINT)")
        print("0️⃣  Назад в главное меню")
        
        choice = input("\n👉 Ваш выбор: ").strip()
        
        if choice == "1":
            print("\n🚀 Запуск OSINT сканера...")
            subprocess.run([sys.executable, "osint_cloud_hunter.py", "--osint-targets", "osint_targets.txt"])
        elif choice == "2":
            scan_local_files()
        elif choice == "3":
            subprocess.run([sys.executable, "interactive_scanner.py"]) # Используем меню настроек оттуда
        elif choice == "0":
            break

if __name__ == "__main__":
    main()