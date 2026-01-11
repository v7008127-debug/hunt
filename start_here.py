#!/usr/bin/env python3
"""
НАЧНИТЕ ЗДЕСЬ - ПРОСТОЙ ВЫБОР ПРОВАЙДЕРОВ
Самое простое меню для выбора облачного провайдера
"""

import sys
import subprocess

def main():
    print("\n" + "🔥" * 50)
    print("🚀 S3 HUNTER PRO - ВЫБОР ПРОВАЙДЕРА")
    print("🔥" * 50)
    print()
    print("🎯 ВЫБЕРИТЕ ОБЛАЧНЫЙ ПРОВАЙДЕР:")
    print()
    print("1️⃣  AWS S3")
    print("2️⃣  DigitalOcean Spaces") 
    print("3️⃣  Linode Objects")
    print("4️⃣  Vultr Objects")
    print("5️⃣  Scaleway")
    print("6️⃣  Wasabi")
    print("7️⃣  Google Cloud Storage")
    print("8️⃣  Azure Blob Storage")
    print("9️⃣  DreamHost Objects")
    print("🔟 IBM Cloud")
    print("1️⃣1️⃣ Alibaba Cloud OSS")
    print("1️⃣2️⃣ Oracle Cloud Object Storage")
    print("1️⃣3️⃣ Все провайдеры")
    print()
    print("1️⃣4️⃣ GitHub поиск")
    print("1️⃣5️⃣ Файлохранилища")
    print("1️⃣6️⃣ ⚡ РАСШИРЕННОЕ МЕНЮ")
    print()
    
    choice = input("👉 Ваш выбор (1-16): ").strip()
    
    if choice == "1":
        print("🚀 AWS S3...")
        subprocess.run([sys.executable, "download_with_credentials.py"])
    elif choice == "2":
        print("🚀 DigitalOcean...")
        subprocess.run([sys.executable, "osint_cloud_hunter.py", "--provider", "digitalocean"])
    elif choice == "3":
        print("🚀 Linode...")
        subprocess.run([sys.executable, "osint_cloud_hunter.py", "--provider", "linode"])
    elif choice == "4":
        print("🚀 Vultr...")
        subprocess.run([sys.executable, "osint_cloud_hunter.py", "--provider", "vultr"])
    elif choice == "5":
        print("🚀 Scaleway...")
        subprocess.run([sys.executable, "osint_cloud_hunter.py", "--provider", "scaleway"])
    elif choice == "6":
        print("🚀 Wasabi...")
        subprocess.run([sys.executable, "osint_cloud_hunter.py", "--provider", "wasabi"])
    elif choice == "7":
        print("🚀 Google Cloud Storage...")
        subprocess.run([sys.executable, "osint_cloud_hunter.py", "--provider", "google"])
    elif choice == "8":
        print("🚀 Azure Blob Storage...")
        subprocess.run([sys.executable, "osint_cloud_hunter.py", "--provider", "azure"])
    elif choice == "9":
        print("🚀 DreamHost Objects...")
        subprocess.run([sys.executable, "osint_cloud_hunter.py", "--provider", "dreamhost"])
    elif choice == "10":
        print("🚀 IBM Cloud...")
        subprocess.run([sys.executable, "osint_cloud_hunter.py", "--provider", "ibm"])
    elif choice == "11":
        print("🚀 Alibaba Cloud OSS...")
        subprocess.run([sys.executable, "osint_cloud_hunter.py", "--provider", "alibaba"])
    elif choice == "12":
        print("🚀 Oracle Cloud Object Storage...")
        subprocess.run([sys.executable, "osint_cloud_hunter.py", "--provider", "oracle"])
    elif choice == "13":
        print("🚀 Все провайдеры...")
        subprocess.run([sys.executable, "osint_cloud_hunter.py", "--provider", "all"])
    elif choice == "14":
        print("🚀 GitHub...")
        subprocess.run([sys.executable, "osint_cloud_hunter.py", "--provider", "github"])
    elif choice == "15":
        print("🚀 Файлохранилища...")
        subprocess.run([sys.executable, "file_storage_scanner.py"])
    elif choice == "16":
        print("🚀 Запуск расширенного меню...")
        subprocess.run([sys.executable, "quick_provider_menu.py"])
    else:
        print("❌ Неверный выбор!")

if __name__ == "__main__":
    main()
