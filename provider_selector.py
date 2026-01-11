#!/usr/bin/env python3
"""
ПРОСТОЙ ВЫБОР ПРОВАЙДЕРОВ
Только выбор облачных провайдеров без лишних меню
"""

import os
import sys

def show_providers_only():
    """Показать только провайдеров"""
    print("\n" + "=" * 60)
    print("☁️  ВЫБОР ОБЛАЧНОГО ПРОВАЙДЕРА")
    print("=" * 60)
    print()
    
    print("🔵 AWS:")
    print("   1️⃣  AWS S3 (с ключами)")
    print("   2️⃣  AWS S3 (без ключей)")
    print()
    
    print("🟢 DigitalOcean:")
    print("   3️⃣  DigitalOcean Spaces")
    print()
    
    print("🟡 Другие S3-совместимые:")
    print("   4️⃣  Linode Objects")
    print("   5️⃣  Vultr Objects")
    print("   6️⃣  Scaleway")
    print("   7️⃣  Wasabi")
    print()
    
    print("🟣 Google & Microsoft:")
    print("   8️⃣  Google Cloud Storage")
    print("   9️⃣  Azure Blob Storage")
    print()
    
    print("🟠 Другие облака:")
    print("   1️⃣0️⃣ DreamHost Objects")
    print("   1️⃣1️⃣ IBM Cloud")
    print("   1️⃣2️⃣ Alibaba Cloud OSS")
    print("   1️⃣3️⃣ Oracle Cloud Object Storage")
    print()
    
    print("🔥 Все сразу:")
    print("   1️⃣4️⃣ Все S3-совместимые")
    print("   1️⃣5️⃣ Все провайдеры")
    print()
    
    print("0️⃣  Назад")
    print()
    
    choice = input("👉 Выберите провайдера (1-15): ").strip()
    return choice

def run_provider(choice):
    """Запуск выбранного провайдера"""
    
    if choice == "1":
        print("🚀 Запуск AWS S3 с ключами...")
        os.system("python3 download_with_credentials.py")
    
    elif choice == "2":
        print("🚀 Запуск AWS S3 без ключей...")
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
        print("🚀 Google Cloud Storage...")
        os.system("python3 osint_cloud_hunter.py --provider google")
    
    elif choice == "9":
        print("🚀 Azure Blob Storage...")
        os.system("python3 osint_cloud_hunter.py --provider azure")
    
    elif choice == "10":
        print("🚀 DreamHost Objects...")
        os.system("python3 osint_cloud_hunter.py --provider dreamhost")

    elif choice == "11":
        print("🚀 IBM Cloud...")
        os.system("python3 osint_cloud_hunter.py --provider ibm")

    elif choice == "12":
        print("🚀 Alibaba Cloud OSS...")
        os.system("python3 osint_cloud_hunter.py --provider alibaba")

    elif choice == "13":
        print("🚀 Oracle Cloud Object Storage...")
        os.system("python3 osint_cloud_hunter.py --provider oracle")
    
    elif choice == "14":
        print("🚀 Запуск всех S3-совместимых...")
        providers = ["aws", "digitalocean", "linode", "vultr", "scaleway", "wasabi", "dreamhost", "ibm", "alibaba", "oracle"]
        for provider in providers:
            print(f"   Сканирую {provider}...")
            os.system(f"python3 osint_cloud_hunter.py --provider {provider}")
    
    elif choice == "15":
        print("🚀 Запуск ВСЕХ провайдеров...")
        os.system("python3 osint_cloud_hunter.py --provider all")
    
    elif choice == "0":
        return False
    
    else:
        print("❌ Неверный выбор!")
    
    input("\nНажмите Enter для продолжения...")
    return True

def main():
    """Главная функция"""
    while True:
        choice = show_providers_only()
        
        if not run_provider(choice):
            break
    
    print("👋 Возврат в главное меню...")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n👋 Выход...")
    except Exception as e:
        print(f"❌ Ошибка: {e}")
