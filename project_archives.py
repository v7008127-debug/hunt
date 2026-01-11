#!/usr/bin/env python3
"""
ПРОЕКТ 3: АРХИВЫ И GITHUB
Поиск в файлообменниках и репозиториях
"""

import sys
import subprocess
import os

class ArchivesManager:
    """Управление инструментами архивов и GitHub"""
    
    def run_file_storage_scan(self):
        """Запуск сканера файлохранилищ"""
        print("\n🚀 Запуск сканера файлохранилищ...")
        subprocess.run([sys.executable, "file_storage_scanner.py"])

    def run_github_leak_scan(self):
        """Запуск поиска утечек в GitHub"""
        print("\n🚀 Запуск GitHub сканера...")
        token = os.getenv('GITHUB_TOKEN', '')
        if token:
            subprocess.run([sys.executable, "osint_cloud_hunter.py", "--provider", "github", "--github-token", token])
        else:
            print("⚠️  GITHUB_TOKEN не найден. Запуск в ограниченном режиме.")
            subprocess.run([sys.executable, "osint_cloud_hunter.py", "--provider", "github"])

    def run_repo_scan(self):
        """Запуск сканирования репозиториев"""
        print("\n🚀 Запуск сканирования репозиториев...")
        subprocess.run([sys.executable, "multi_cloud_scanner.py", "--provider", "github"])

def main():
    while True:
        print("\n" + "="*60)
        print("📦 ПРОЕКТ 3: АРХИВЫ И GITHUB")
        print("="*60)
        print("1️⃣  Запустить GUI Архивов (Рекомендуется)")
        print("0️⃣  Назад в главное меню")
        
        choice = input("\n👉 Ваш выбор: ").strip()
        
        if choice == "1":
            print("\n🚀 Запуск графического интерфейса Архивов...")
            subprocess.run([sys.executable, "archives_gui.py"])
        elif choice == "0":
            break

if __name__ == "__main__":
    main()
