#!/usr/bin/env python3
"""
MULTI-CLOUD STORAGE SCANNER
Сканирование облачных хранилищ: AWS S3, GitHub, DigitalOcean Spaces
"""

import boto3
import requests
import json
import os
import time
from pathlib import Path
from botocore.exceptions import NoCredentialsError, ClientError
from botocore.config import Config
import argparse
import sys

class MultiCloudScanner:
    def __init__(self, output_dir='./multi_cloud_results'):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        self.stats = {
            'total_scanned': 0,
            'accessible_found': 0,
            'files_downloaded': 0,
            'errors': 0
        }
        
        # Критические файлы для поиска
        self.target_files = [
            '.env', '.env.local', '.env.production', '.env.development',
            'config.json', 'config.xml', 'config.yml', 'config.yaml',
            'settings.json', 'database.yml', 'secrets.json', 'credentials.json',
            'backup.zip', 'backup.sql', 'dump.sql', 'private.key', 'id_rsa',
            'wp-config.php', 'config.php', 'settings.py', 'docker-compose.yml'
        ]
    
    def scan_aws_s3(self, bucket_names):
        """Сканирование AWS S3 бакетов"""
        print("\n🔍 СКАНИРОВАНИЕ AWS S3")
        print("=" * 50)
        
        try:
            s3 = boto3.client('s3')
            # Проверяем credentials
            sts = boto3.client('sts')
            identity = sts.get_caller_identity()
            print(f"🔑 AWS Identity: {identity.get('Arn', 'Unknown')}")
        except NoCredentialsError:
            print("❌ AWS credentials не настроены!")
            print("💡 Выполните: aws configure")
            return
        except Exception as e:
            print(f"❌ Ошибка AWS: {e}")
            return
        
        for bucket_name in bucket_names:
            self.stats['total_scanned'] += 1
            print(f"\n📂 Проверяю AWS бакет: {bucket_name}")
            
            try:
                # Проверяем доступ к бакету
                s3.head_bucket(Bucket=bucket_name)
                
                # Получаем список объектов
                response = s3.list_objects_v2(Bucket=bucket_name, MaxKeys=100)
                objects = response.get('Contents', [])
                
                print(f"  ✅ Доступен! Найдено объектов: {len(objects)}")
                self.stats['accessible_found'] += 1
                
                # Ищем критические файлы
                critical_files = []
                for obj in objects:
                    obj_key = obj['Key']
                    if any(target in obj_key.lower() for target in self.target_files):
                        critical_files.append(obj_key)
                
                if critical_files:
                    print(f"  🎯 Критические файлы: {critical_files}")
                    
                    # Скачиваем критические файлы
                    aws_dir = self.output_dir / 'aws_s3' / bucket_name
                    aws_dir.mkdir(parents=True, exist_ok=True)
                    
                    for file_key in critical_files:
                        try:
                            safe_name = file_key.replace('/', '_')
                            local_path = aws_dir / safe_name
                            s3.download_file(bucket_name, file_key, str(local_path))
                            print(f"    ✅ Скачан: {file_key}")
                            self.stats['files_downloaded'] += 1
                        except Exception as e:
                            print(f"    ❌ Ошибка скачивания {file_key}: {e}")
                            self.stats['errors'] += 1
                
            except ClientError as e:
                error_code = e.response['Error']['Code']
                print(f"  ❌ Ошибка {error_code}: {e.response['Error']['Message']}")
                self.stats['errors'] += 1
            except Exception as e:
                print(f"  ❌ Неизвестная ошибка: {e}")
                self.stats['errors'] += 1
    
    def scan_digitalocean_spaces(self, space_names, region='nyc3'):
        """Сканирование DigitalOcean Spaces"""
        print("\n🔍 СКАНИРОВАНИЕ DIGITALOCEAN SPACES")
        print("=" * 50)
        
        # DigitalOcean Spaces использует S3-совместимый API
        try:
            # Настройка для DigitalOcean Spaces
            session = boto3.session.Session()
            spaces_client = session.client(
                's3',
                region_name=region,
                endpoint_url=f'https://{region}.digitaloceanspaces.com',
                aws_access_key_id=os.getenv('DO_ACCESS_KEY_ID'),
                aws_secret_access_key=os.getenv('DO_SECRET_ACCESS_KEY')
            )
            
            if not os.getenv('DO_ACCESS_KEY_ID'):
                print("❌ DigitalOcean credentials не настроены!")
                print("💡 Установите переменные: DO_ACCESS_KEY_ID, DO_SECRET_ACCESS_KEY")
                return
            
            print(f"🔑 DigitalOcean регион: {region}")
            
        except Exception as e:
            print(f"❌ Ошибка подключения к DigitalOcean: {e}")
            return
        
        for space_name in space_names:
            self.stats['total_scanned'] += 1
            print(f"\n📂 Проверяю DO Space: {space_name}")
            
            try:
                # Получаем список объектов
                response = spaces_client.list_objects_v2(Bucket=space_name, MaxKeys=100)
                objects = response.get('Contents', [])
                
                print(f"  ✅ Доступен! Найдено объектов: {len(objects)}")
                self.stats['accessible_found'] += 1
                
                # Ищем критические файлы
                critical_files = []
                for obj in objects:
                    obj_key = obj['Key']
                    if any(target in obj_key.lower() for target in self.target_files):
                        critical_files.append(obj_key)
                
                if critical_files:
                    print(f"  🎯 Критические файлы: {critical_files}")
                    
                    # Скачиваем
                    do_dir = self.output_dir / 'digitalocean_spaces' / space_name
                    do_dir.mkdir(parents=True, exist_ok=True)
                    
                    for file_key in critical_files:
                        try:
                            safe_name = file_key.replace('/', '_')
                            local_path = do_dir / safe_name
                            spaces_client.download_file(space_name, file_key, str(local_path))
                            print(f"    ✅ Скачан: {file_key}")
                            self.stats['files_downloaded'] += 1
                        except Exception as e:
                            print(f"    ❌ Ошибка скачивания {file_key}: {e}")
                            self.stats['errors'] += 1
                
            except Exception as e:
                print(f"  ❌ Ошибка: {e}")
                self.stats['errors'] += 1
    
    def scan_github_repos(self, repo_queries, github_token=None):
        """Сканирование GitHub репозиториев"""
        print("\n🔍 СКАНИРОВАНИЕ GITHUB REPOSITORIES")
        print("=" * 50)
        
        headers = {}
        if github_token:
            headers['Authorization'] = f'token {github_token}'
            print("🔑 GitHub token настроен")
        else:
            print("⚠️  GitHub token не настроен (ограниченный доступ)")
        
        for query in repo_queries:
            self.stats['total_scanned'] += 1
            print(f"\n🔍 Поиск в GitHub: {query}")
            
            try:
                # Поиск репозиториев
                search_url = f"https://api.github.com/search/repositories?q={query}&sort=updated&per_page=10"
                response = requests.get(search_url, headers=headers, timeout=10)
                
                if response.status_code == 200:
                    data = response.json()
                    repos = data.get('items', [])
                    print(f"  ✅ Найдено репозиториев: {len(repos)}")
                    
                    for repo in repos[:5]:  # Берем первые 5
                        repo_name = repo['full_name']
                        print(f"\n  📂 Репозиторий: {repo_name}")
                        
                        # Ищем критические файлы в репозитории
                        self.search_files_in_repo(repo_name, headers)
                        
                else:
                    print(f"  ❌ Ошибка поиска: {response.status_code}")
                    self.stats['errors'] += 1
                
            except Exception as e:
                print(f"  ❌ Ошибка GitHub API: {e}")
                self.stats['errors'] += 1
            
            time.sleep(1)  # Пауза между запросами
    
    def search_files_in_repo(self, repo_name, headers):
        """Поиск файлов в конкретном репозитории"""
        try:
            # Получаем содержимое репозитория
            contents_url = f"https://api.github.com/repos/{repo_name}/contents"
            response = requests.get(contents_url, headers=headers, timeout=10)
            
            if response.status_code == 200:
                contents = response.json()
                
                critical_files = []
                for item in contents:
                    if item['type'] == 'file':
                        filename = item['name'].lower()
                        if any(target in filename for target in self.target_files):
                            critical_files.append(item)
                
                if critical_files:
                    print(f"    🎯 Найдено критических файлов: {len(critical_files)}")
                    self.stats['accessible_found'] += 1
                    
                    # Скачиваем файлы
                    github_dir = self.output_dir / 'github' / repo_name.replace('/', '_')
                    github_dir.mkdir(parents=True, exist_ok=True)
                    
                    for file_item in critical_files:
                        self.download_github_file(file_item, github_dir, headers)
                
            else:
                print(f"    ❌ Не удалось получить содержимое: {response.status_code}")
                
        except Exception as e:
            print(f"    ❌ Ошибка поиска файлов: {e}")
    
    def download_github_file(self, file_item, output_dir, headers):
        """Скачивание файла из GitHub"""
        try:
            file_url = file_item['download_url']
            filename = file_item['name']
            
            response = requests.get(file_url, headers=headers, timeout=10)
            if response.status_code == 200:
                file_path = output_dir / filename
                with open(file_path, 'wb') as f:
                    f.write(response.content)
                
                print(f"      ✅ Скачан: {filename}")
                self.stats['files_downloaded'] += 1
            else:
                print(f"      ❌ Ошибка скачивания {filename}: {response.status_code}")
                self.stats['errors'] += 1
                
        except Exception as e:
            print(f"      ❌ Ошибка скачивания: {e}")
            self.stats['errors'] += 1
    
    def generate_report(self):
        """Генерация итогового отчета"""
        print("\n" + "=" * 60)
        print("📊 ИТОГОВЫЙ ОТЧЕТ MULTI-CLOUD СКАНИРОВАНИЯ")
        print("=" * 60)
        
        print(f"🔍 Всего проверено: {self.stats['total_scanned']}")
        print(f"✅ Найдено доступных: {self.stats['accessible_found']}")
        print(f"💾 Скачано файлов: {self.stats['files_downloaded']}")
        print(f"❌ Ошибок: {self.stats['errors']}")
        
        if self.stats['total_scanned'] > 0:
            success_rate = (self.stats['accessible_found'] / self.stats['total_scanned']) * 100
            print(f"📈 Процент успеха: {success_rate:.1f}%")
        
        print(f"📁 Результаты сохранены в: {self.output_dir.absolute()}")
        
        # Показываем структуру скачанных файлов
        self.show_results_structure()
    
    def show_results_structure(self):
        """Показать структуру результатов"""
        print(f"\n📁 СТРУКТУРА РЕЗУЛЬТАТОВ:")
        
        for provider_dir in self.output_dir.iterdir():
            if provider_dir.is_dir():
                print(f"\n  📂 {provider_dir.name.upper()}/")
                
                for bucket_dir in provider_dir.iterdir():
                    if bucket_dir.is_dir():
                        files = list(bucket_dir.glob('*'))
                        if files:
                            print(f"    📂 {bucket_dir.name}/")
                            for file_path in files:
                                if file_path.is_file():
                                    size = file_path.stat().st_size
                                    print(f"      📄 {file_path.name} ({size} байт)")

def main():
    parser = argparse.ArgumentParser(description='Multi-Cloud Storage Scanner')
    parser.add_argument('--provider', choices=['aws', 'github', 'digitalocean', 'all'], 
                       default='all', help='Выберите провайдера для сканирования')
    parser.add_argument('--targets', default='target.txt', 
                       help='Файл с именами бакетов/репозиториев')
    parser.add_argument('--github-token', help='GitHub Personal Access Token')
    parser.add_argument('--do-region', default='nyc3', help='DigitalOcean регион')
    
    args = parser.parse_args()
    
    print("🚀 MULTI-CLOUD STORAGE SCANNER")
    print("=" * 60)
    print(f"🎯 Провайдер: {args.provider.upper()}")
    
    scanner = MultiCloudScanner()
    
    # Загружаем список целей
    targets_file = Path(args.targets)
    if targets_file.exists():
        with open(targets_file, 'r') as f:
            targets = [line.strip() for line in f if line.strip()]
        print(f"📋 Загружено целей: {len(targets)}")
    else:
        print(f"❌ Файл {args.targets} не найден!")
        targets = ['backup', 'config', 'data']  # Базовый список
        print(f"📋 Используется базовый список: {targets}")
    
    # Выполняем сканирование
    if args.provider in ['aws', 'all']:
        scanner.scan_aws_s3(targets)
    
    if args.provider in ['digitalocean', 'all']:
        scanner.scan_digitalocean_spaces(targets, args.do_region)
    
    if args.provider in ['github', 'all']:
        # Для GitHub используем поисковые запросы
        github_queries = [f'"{target}" filename:.env', f'"{target}" filename:config.json' for target in targets[:5]]
        scanner.scan_github_repos(github_queries, args.github_token)
    
    scanner.generate_report()

if __name__ == "__main__":
    main()
