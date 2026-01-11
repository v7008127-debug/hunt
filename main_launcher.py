#!/usr/bin/env python3
"""
S3 HUNTER PRO: GLOBAL LAUNCHER
Главное меню разделения проектов
"""

import sys
import os
import subprocess

def main():
    while True:
        print("\n" + "="*60)
        print("🚀 S3 HUNTER PRO: ГЛОБАЛЬНОЕ МЕНЮ")
        print("="*60)
        print()
        print("1️⃣  ПРОЕКТ 1: УТЕЧКИ (Leaks & Secrets)")
        print("    ↳ Поиск секретов, ключей, проверка баз утечек")
        print()
        print("2️⃣  ПРОЕКТ 2: ОБЛАКО (Cloud Storage)")
        print("    ↳ AWS, DigitalOcean, Azure, Google Cloud (GUI/CLI)")
        print()
        print("3️⃣  ПРОЕКТ 3: АРХИВЫ (Archives & GitHub)")
        print("    ↳ Mega, Dropbox, GitHub репозитории")
        print()
        print("0️⃣  Выход")
        
        choice = input("\n👉 Ваш выбор: ").strip()
        
        if choice == "1":
            print("\n🚀 Запуск S3 Hunter Pro (Режим Утечек)...")
            subprocess.run([sys.executable, "s3hunter_gui_pro.py"])
        elif choice == "2":
            subprocess.run([sys.executable, "project_cloud.py"])
        elif choice == "3":
            subprocess.run([sys.executable, "project_archives.py"])
        elif choice == "0":
            sys.exit()

if __name__ == "__main__":
    main()