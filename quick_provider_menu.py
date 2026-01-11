#!/usr/bin/env python3
"""
БЫСТРОЕ МЕНЮ ВЫБОРА ПРОВАЙДЕРОВ
Упрощенный интерфейс для выбора облачных провайдеров
"""

import os
import sys

def show_quick_provider_menu():
    """Быстрое меню выбора провайдеров"""
    print("\n" + "=" * 70)
    print("⚡ БЫСТРЫЙ ВЫБОР ОБЛАЧНЫХ ПРОВАЙДЕРОВ")
    print("=" * 70)
    print()
    
    # AWS
    print("🟦 AWS S3:")
    print("   1️⃣  AWS S3 (с credentials)")
    print("   2️⃣  AWS S3 (анонимно)")
    print()
    
    # DigitalOcean
    print("🟢 DigitalOcean:")
    print("   3️⃣  DigitalOcean Spaces")
    print()
    
    # Другие S3-совместимые
    print("🟡 Другие S3-совместимые:")
    print("   4️⃣  Linode Objects")
    print("   5️⃣  Vultr Objects") 
    print("   6️⃣  Scaleway")
    print("   7️⃣  Wasabi")
    print("   8️⃣  DreamHost")
    print("   9️⃣  IBM Cloud")
    print("   🔟 Alibaba Cloud")
    print("   1️⃣1️⃣ Oracle Cloud")
    print()

    print("🔵 Enterprise Cloud:")
    print("   1️⃣2️⃣ Google Cloud")
    print("   1️⃣3️⃣ Azure Blob")
    print()
    
    # GitHub и OSINT
    print("🟣 OSINT и GitHub:")
    print("   1️⃣4️⃣ GitHub поиск утечек")
    print("   1️⃣5️⃣ HaveIBeenPwned")
    print("   1️⃣6️⃣ DeHashed")
    print()
    
    # Файлохранилища
    print("🟠 Файлохранилища:")
    print("   1️⃣7️⃣ Mega.nz")
    print("   1️⃣8️⃣ Dropbox")
    print("   1️⃣9️⃣ Google Drive")
    print("   2️⃣0️⃣ Все файлохранилища")
    print()
    
    # Комбо режимы
    print("🔥 КОМБО РЕЖИМЫ:")
    print("   2️⃣1️⃣ Все облачные провайдеры")
    print("   2️⃣2️⃣ Полное OSINT сканирование")
    print("   2️⃣3️⃣ Все + файлохранилища")
    print()
    
    print("0️⃣  Назад в главное меню")
    print()
    
    choice = input("👉 Выберите провайдера (1-23): ").strip()
    return choice

def run_provider_scan(choice):
    """Запуск сканирования выбранного провайдера"""
    
    if choice == "1":
        print("🚀 Запуск AWS S3 с credentials...")
        os.system("python3 download_with_credentials.py")
    
    elif choice == "2":
        print("🚀 Запуск AWS S3 анонимно...")
        os.system("python3 simple_download.py")
    
    elif choice == "3":
        print("🚀 Запуск DigitalOcean Spaces...")
        os.system("python3 osint_cloud_hunter.py --provider digitalocean")
    
    elif choice == "4":
        print("🚀 Запуск Linode Objects...")
        os.system("python3 osint_cloud_hunter.py --provider linode")
    
    elif choice == "5":
        print("🚀 Запуск Vultr Objects...")
        os.system("python3 osint_cloud_hunter.py --provider vultr")
    
    elif choice == "6":
        print("🚀 Запуск Scaleway...")
        os.system("python3 osint_cloud_hunter.py --provider scaleway")
    
    elif choice == "7":
        print("🚀 Запуск Wasabi...")
        os.system("python3 osint_cloud_hunter.py --provider wasabi")
    
    elif choice == "8":
        print("🚀 Запуск DreamHost...")
        os.system("python3 osint_cloud_hunter.py --provider dreamhost")

    elif choice == "9":
        print("🚀 Запуск IBM Cloud...")
        os.system("python3 osint_cloud_hunter.py --provider ibm")

    elif choice == "10":
        print("🚀 Запуск Alibaba Cloud...")
        os.system("python3 osint_cloud_hunter.py --provider alibaba")

    elif choice == "11":
        print("🚀 Запуск Oracle Cloud...")
        os.system("python3 osint_cloud_hunter.py --provider oracle")

    elif choice == "12":
        print("🚀 Запуск Google Cloud...")
        os.system("python3 osint_cloud_hunter.py --provider google")

    elif choice == "13":
        print("🚀 Запуск Azure Blob...")
        os.system("python3 osint_cloud_hunter.py --provider azure")
    
    elif choice == "14":
        print("🚀 Запуск GitHub поиска...")
        github_token = os.getenv('GITHUB_TOKEN', '')
        if github_token:
            os.system(f"python3 osint_cloud_hunter.py --provider github --github-token {github_token}")
        else:
            print("❌ GitHub token не настроен!")
            print("💡 Установите: export GITHUB_TOKEN=your_token")
    
    elif choice == "15":
        print("🚀 Запуск HaveIBeenPwned...")
        hibp_key = os.getenv('HIBP_API_KEY', '')
        if hibp_key:
            os.system("python3 osint_cloud_hunter.py --osint-targets osint_targets.txt")
        else:
            print("❌ HIBP API ключ не настроен!")
            print("💡 Установите: export HIBP_API_KEY=your_key")
    
    elif choice == "16":
        print("🚀 Запуск DeHashed...")
        dehashed_key = os.getenv('DEHASHED_API_KEY', '')
        if dehashed_key:
            os.system("python3 osint_cloud_hunter.py --osint-targets osint_targets.txt")
        else:
            print("❌ DeHashed API ключ не настроен!")
            print("💡 Установите: export DEHASHED_API_KEY=your_key")
    
    elif choice == "17":
        print("🚀 Поиск в Mega.nz...")
        os.system("python3 file_storage_scanner.py")
    
    elif choice == "18":
        print("🚀 Поиск в Dropbox...")
        os.system("python3 file_storage_scanner.py")
    
    elif choice == "19":
        print("🚀 Поиск в Google Drive...")
        os.system("python3 file_storage_scanner.py")
    
    elif choice == "20":
        print("🚀 Поиск во всех файлохранилищах...")
        os.system("python3 file_storage_scanner.py")
    
    elif choice == "21":
        print("🚀 Сканирование всех облачных провайдеров...")
        os.system("python3 osint_cloud_hunter.py --provider all")
    
    elif choice == "22":
        print("🚀 Полное OSINT сканирование...")
        os.system("python3 osint_cloud_hunter.py --provider all --targets target.txt --osint-targets osint_targets.txt")
    
    elif choice == "23":
        print("🚀 Максимальное сканирование (все + файлохранилища)...")
        print("📋 Этап 1: Облачные провайдеры")
        os.system("python3 osint_cloud_hunter.py --provider all --targets target.txt")
        print("\n📋 Этап 2: OSINT базы")
        os.system("python3 osint_cloud_hunter.py --osint-targets osint_targets.txt")
        print("\n📋 Этап 3: Файлохранилища")
        os.system("python3 file_storage_scanner.py")
    
    elif choice == "0":
        return False
    
    else:
        print("❌ Неверный выбор!")
    
    input("\nНажмите Enter для продолжения...")
    return True

def show_credentials_status():
    """Показать статус всех credentials"""
    print("\n" + "=" * 50)
    print("🔑 СТАТУС CREDENTIALS")
    print("=" * 50)
    
    # AWS
    print("\n☁️  AWS:")
    aws_status = os.system("aws sts get-caller-identity >/dev/null 2>&1")
    if aws_status == 0:
        print("   ✅ AWS credentials настроены")
    else:
        print("   ❌ AWS credentials не настроены")
        print("   💡 Выполните: aws configure")
    
    # DigitalOcean
    print("\n🌊 DigitalOcean:")
    if os.getenv('DO_ACCESS_KEY_ID') and os.getenv('DO_SECRET_ACCESS_KEY'):
        print("   ✅ DO credentials настроены")
    else:
        print("   ❌ DO credentials не настроены")
        print("   💡 Установите: DO_ACCESS_KEY_ID, DO_SECRET_ACCESS_KEY")
    
    # GitHub
    print("\n🐙 GitHub:")
    if os.getenv('GITHUB_TOKEN'):
        print("   ✅ GitHub token настроен")
    else:
        print("   ❌ GitHub token не настроен")
        print("   💡 Установите: GITHUB_TOKEN")
    
    # OSINT API ключи
    print("\n🔐 OSINT API:")
    if os.getenv('HIBP_API_KEY'):
        print("   ✅ HaveIBeenPwned API настроен")
    else:
        print("   ❌ HaveIBeenPwned API не настроен")
    
    if os.getenv('DEHASHED_API_KEY'):
        print("   ✅ DeHashed API настроен")
    else:
        print("   ❌ DeHashed API не настроен")
    
    print("\n💡 Для настройки используйте главное меню → пункт 10")

def main():
    """Главная функция быстрого меню"""
    while True:
        choice = show_quick_provider_menu()
        
        if choice == "0":
            break
        
        # Показываем статус credentials перед запуском
        if choice in ["1", "3", "8", "9", "10", "15", "16", "17"]:
            show_credentials_status()
            
            confirm = input("\n❓ Продолжить сканирование? (y/n): ").strip().lower()
            if confirm not in ['y', 'yes', 'да', 'д']:
                continue
        
        if not run_provider_scan(choice):
            break
    
    print("\n👋 Возврат в главное меню...")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Программа прервана пользователем")
    except Exception as e:
        print(f"\n❌ Ошибка: {e}")
        input("Нажмите Enter для выхода...")
