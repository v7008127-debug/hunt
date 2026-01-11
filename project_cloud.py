#!/usr/bin/env python3
"""
ПРОЕКТ 2: ОБЛАКО (CLOUD)
Работа с S3, DigitalOcean, Azure и другими
"""

import sys
import subprocess

def main():
    while True:
        print("\n" + "="*60)
        print("☁️  ПРОЕКТ 2: ОБЛАКО (CLOUD)")
        print("="*60)
        print("1️⃣  GUI Сканер (S3 Hunter Pro) - Рекомендуется")
        print("2️⃣  CLI Мульти-сканер (Все провайдеры)")
        print("3️⃣  Скачивание с ключами (AWS Credentials)")
        print("4️⃣  Быстрое меню провайдеров")
        print("0️⃣  Назад в главное меню")
        
        choice = input("\n👉 Ваш выбор: ").strip()
        
        if choice == "1":
            print("\n🚀 Запуск графического интерфейса...")
            subprocess.run([sys.executable, "s3hunter_gui_pro.py"])
        elif choice == "2":
            print("\n🚀 Запуск CLI сканера...")
            subprocess.run([sys.executable, "osint_cloud_hunter.py", "--provider", "all"])
        elif choice == "3":
            print("\n🚀 Запуск загрузчика с ключами...")
            subprocess.run([sys.executable, "download_with_credentials.py"])
        elif choice == "4":
            print("\n🚀 Запуск меню провайдеров...")
            subprocess.run([sys.executable, "quick_provider_menu.py"])
        elif choice == "0":
            break

if __name__ == "__main__":
    main()