#!/usr/bin/env python3
"""
OSINT CLOUD HUNTER - Продвинутый сканер облачных хранилищ и утечек
Поддержка: AWS S3, GitHub, DigitalOcean, файлохранилища, OSINT ресурсы
"""

import boto3
import requests
import json
import os
import time
import re
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
from botocore.exceptions import NoCredentialsError, ClientError
import argparse
import urllib.parse
import urllib3
from datetime import datetime

# Отключаем предупреждения SSL
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

class OSINTCloudHunter:
    def __init__(self, output_dir='./osint_results'):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        self.stats = {
            'total_scanned': 0,
            'leaks_found': 0,
            'files_downloaded': 0,
            'osint_hits': 0,
            'errors': 0
        }
        
        # Критические файлы и паттерны
        self.critical_files = [
            '.env', '.env.local', '.env.production', '.env.development',
            'config.json', 'config.xml', 'config.yml', 'config.yaml',
            'settings.json', 'database.yml', 'secrets.json', 'credentials.json',
            'backup.zip', 'backup.sql', 'dump.sql', 'private.key', 'id_rsa',
            'wp-config.php', 'config.php', 'settings.py', 'docker-compose.yml',
            'firebase-adminsdk.json', 'service-account.json', '.aws/credentials'
        ]
        
        # OSINT источники утечек
        self.osint_sources = {
            'haveibeenpwned': 'https://haveibeenpwned.com/api/v3/breaches',
            'dehashed': 'https://api.dehashed.com/search',
            'leakcheck': 'https://leakcheck.io/api/public',
            'intelx': 'https://2.intelx.io/phonebook/search'
        }
        
        # Файлохранилища
        self.file_storages = [
            'mega.nz', 'dropbox.com', 'drive.google.com', 'onedrive.live.com',
            'box.com', 'mediafire.com', 'sendspace.com', 'zippyshare.com',
            'rapidshare.com', '4shared.com', 'uploaded.net', 'turbobit.net'
        ]
        
        # Облачные провайдеры
        self.cloud_providers = {
            'aws': {'endpoint': 's3.amazonaws.com', 'regions': ['us-east-1', 'us-west-2', 'eu-west-1']},
            'digitalocean': {'endpoint': 'digitaloceanspaces.com', 'regions': ['nyc3', 'fra1', 'sgp1']},
            'linode': {'endpoint': 'linodeobjects.com', 'regions': ['us-east-1', 'eu-central-1']},
            'vultr': {'endpoint': 'vultrobjects.com', 'regions': ['ewr1', 'lax1']},
            'scaleway': {'endpoint': 's3.fr-par.scw.cloud', 'regions': ['fr-par', 'nl-ams']},
            'wasabi': {'endpoint': 's3.wasabisys.com', 'regions': ['us-east-1', 'eu-central-1']},
            'google': {'endpoint': 'storage.googleapis.com', 'regions': ['us']},
            'azure': {'endpoint': 'blob.core.windows.net', 'regions': ['us']},
            'dreamhost': {'endpoint': 'objects-us-east-1.dream.io', 'regions': ['us-east-1']},
            'ibm': {'endpoint': 's3.us.cloud-object-storage.appdomain.cloud', 'regions': ['us']},
            'alibaba': {'endpoint': 'oss-us-east-1.aliyuncs.com', 'regions': ['oss-us-east-1', 'oss-cn-hangzhou']},
            'oracle': {'endpoint': 'compat.objectstorage.us-ashburn-1.oraclecloud.com', 'regions': ['us-ashburn-1']}
        }
    
    def scan_cloud_provider(self, provider, bucket_names, region='us-east-1'):
        """Сканирование конкретного облачного провайдера"""
        print(f"\n🔍 СКАНИРОВАНИЕ {provider.upper()}")
        print("=" * 50)
        
        if provider == 'aws':
            return self.scan_aws_s3(bucket_names)
        elif provider == 'digitalocean':
            return self.scan_digitalocean_spaces(bucket_names, region)
        else:
            return self.scan_generic_s3(provider, bucket_names, region)
    
    def scan_aws_s3(self, bucket_names):
        """AWS S3 сканирование"""
        try:
            s3 = boto3.client('s3')
            sts = boto3.client('sts')
            identity = sts.get_caller_identity()
            print(f"🔑 AWS Identity: {identity.get('Arn', 'Unknown')}")
        except NoCredentialsError:
            print("⚠️  AWS credentials не настроены, пробуем анонимный доступ")
            s3 = boto3.client('s3', config=boto3.session.Config(signature_version=boto3.session.UNSIGNED))
        
        results = []
        for bucket_name in bucket_names:
            result = self.check_s3_bucket(s3, bucket_name, 'aws')
            if result:
                results.append(result)
        
        return results
    
    def scan_digitalocean_spaces(self, space_names, region='nyc3'):
        """DigitalOcean Spaces сканирование"""
        # Если ключей нет, переходим к публичному сканированию
        if not os.getenv('DO_ACCESS_KEY_ID') or not os.getenv('DO_SECRET_ACCESS_KEY'):
            print("⚠️  DigitalOcean ключи не найдены. Переходим к публичному сканированию...")
            return self.scan_generic_s3('digitalocean', space_names, region)
            
        try:
            spaces_client = boto3.client(
                's3',
                region_name=region,
                endpoint_url=f'https://{region}.digitaloceanspaces.com',
                aws_access_key_id=os.getenv('DO_ACCESS_KEY_ID'),
                aws_secret_access_key=os.getenv('DO_SECRET_ACCESS_KEY')
            )
            print(f"🔑 DigitalOcean регион: {region}")
        except Exception as e:
            print(f"⚠️  Ошибка авторизации DO: {e}. Пробуем публичное сканирование...")
            return self.scan_generic_s3('digitalocean', space_names, region)
        
        results = []
        for space_name in space_names:
            result = self.check_s3_bucket(spaces_client, space_name, 'digitalocean')
            if result:
                results.append(result)
        
        return results
    
    def scan_generic_s3(self, provider, bucket_names, region):
        """Сканирование других S3-совместимых провайдеров"""
        provider_config = self.cloud_providers.get(provider)
        if not provider_config:
            print(f"❌ Неизвестный провайдер: {provider}")
            return []
        
        endpoint = provider_config['endpoint']
        regions = provider_config.get('regions', [])
        
        results = []
        for bucket_name in bucket_names:
            self.stats['total_scanned'] += 1
            print(f"\n📂 Проверяю {provider} бакет: {bucket_name}")
            
            # Пробуем разные URL форматы
            urls = [
                f"https://{bucket_name}.{endpoint}/",
                f"https://{endpoint}/{bucket_name}/",
            ]
            
            # Добавляем региональные URL для провайдеров, требующих регион (DO, Linode, Vultr и др.)
            if provider in ['digitalocean', 'linode', 'vultr', 'alibaba', 'oracle']:
                for reg in regions:
                    urls.append(f"https://{bucket_name}.{reg}.{endpoint}/")
                    # Для некоторых провайдеров формат endpoint уже включает часть домена, поэтому пробуем склеить аккуратно
                    if provider == 'digitalocean':
                         urls.append(f"https://{bucket_name}.{reg}.digitaloceanspaces.com/")

            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
            }

            for url in urls:
                try:
                    # verify=False помогает, если у бакета кривой SSL сертификат
                    response = requests.get(url, headers=headers, timeout=5, verify=False)
                    
                    if response.status_code == 200:
                        print(f"  ✅ Доступен: {url}")
                        self.stats['leaks_found'] += 1
                        
                        # Сохраняем листинг
                        provider_dir = self.output_dir / provider / bucket_name
                        provider_dir.mkdir(parents=True, exist_ok=True)
                        
                        with open(provider_dir / 'listing.xml', 'w') as f:
                            f.write(response.text)
                        
                        results.append({
                            'provider': provider,
                            'bucket': bucket_name,
                            'url': url,
                            'status': 'accessible'
                        })
                        break
                    elif response.status_code == 403:
                        print(f"  🔒 Существует (Access Denied): {url}")
                        # Мы нашли бакет, но он закрыт. Это тоже результат.
                        results.append({
                            'provider': provider,
                            'bucket': bucket_name,
                            'url': url,
                            'status': 'protected'
                        })
                        break
                        
                except Exception as e:
                    continue
        
        return results
    
    def check_s3_bucket(self, s3_client, bucket_name, provider):
        """Проверка S3 бакета"""
        self.stats['total_scanned'] += 1
        print(f"\n📂 Проверяю {provider} бакет: {bucket_name}")
        
        try:
            response = s3_client.list_objects_v2(Bucket=bucket_name, MaxKeys=100)
            objects = response.get('Contents', [])
            
            print(f"  ✅ Доступен! Объектов: {len(objects)}")
            self.stats['leaks_found'] += 1
            
            # Ищем критические файлы
            critical_objects = []
            for obj in objects:
                obj_key = obj['Key']
                if any(critical in obj_key.lower() for critical in self.critical_files):
                    critical_objects.append(obj)
            
            if critical_objects:
                print(f"  🎯 Критических файлов: {len(critical_objects)}")
                
                # Скачиваем критические файлы
                bucket_dir = self.output_dir / provider / bucket_name
                bucket_dir.mkdir(parents=True, exist_ok=True)
                
                for obj in critical_objects:
                    try:
                        safe_name = obj['Key'].replace('/', '_')
                        local_path = bucket_dir / safe_name
                        s3_client.download_file(bucket_name, obj['Key'], str(local_path))
                        print(f"    ✅ Скачан: {obj['Key']}")
                        self.stats['files_downloaded'] += 1
                    except Exception as e:
                        print(f"    ❌ Ошибка: {e}")
                        self.stats['errors'] += 1
            
            return {
                'provider': provider,
                'bucket': bucket_name,
                'objects_count': len(objects),
                'critical_files': len(critical_objects),
                'status': 'accessible'
            }
            
        except Exception as e:
            print(f"  ❌ Недоступен: {e}")
            self.stats['errors'] += 1
            return None
    
    def scan_github_leaks(self, search_queries, github_token=None):
        """Поиск утечек в GitHub"""
        print(f"\n🔍 ПОИСК УТЕЧЕК В GITHUB")
        print("=" * 50)
        
        headers = {'Accept': 'application/vnd.github.v3+json'}
        if github_token:
            headers['Authorization'] = f'token {github_token}'
            print("🔑 GitHub token настроен")
        
        results = []
        for query in search_queries:
            self.stats['total_scanned'] += 1
            print(f"\n🔍 Поиск: {query}")
            
            try:
                # GitHub Code Search API
                search_url = f"https://api.github.com/search/code?q={urllib.parse.quote(query)}&per_page=20"
                response = requests.get(search_url, headers=headers, timeout=15)
                
                if response.status_code == 200:
                    data = response.json()
                    items = data.get('items', [])
                    print(f"  ✅ Найдено файлов: {len(items)}")
                    
                    if items:
                        self.stats['osint_hits'] += len(items)
                        
                        # Сохраняем результаты
                        github_dir = self.output_dir / 'github_leaks'
                        github_dir.mkdir(parents=True, exist_ok=True)
                        
                        for item in items[:10]:  # Берем первые 10
                            repo_name = item['repository']['full_name']
                            file_path = item['path']
                            
                            print(f"    🎯 {repo_name}/{file_path}")
                            
                            # Скачиваем файл
                            self.download_github_file(item, github_dir, headers)
                            
                            results.append({
                                'repo': repo_name,
                                'file': file_path,
                                'url': item['html_url']
                            })
                
                elif response.status_code == 403:
                    print(f"  ⚠️  Rate limit достигнут")
                else:
                    print(f"  ❌ Ошибка: {response.status_code}")
                    self.stats['errors'] += 1
                
            except Exception as e:
                print(f"  ❌ Ошибка GitHub API: {e}")
                self.stats['errors'] += 1
            
            time.sleep(2)  # Пауза для rate limit
        
        return results
    
    def download_github_file(self, item, output_dir, headers):
        """Скачивание файла из GitHub"""
        try:
            download_url = item['download_url']
            repo_name = item['repository']['full_name'].replace('/', '_')
            filename = f"{repo_name}_{item['name']}"
            
            response = requests.get(download_url, headers=headers, timeout=10)
            if response.status_code == 200:
                file_path = output_dir / filename
                with open(file_path, 'wb') as f:
                    f.write(response.content)
                
                self.stats['files_downloaded'] += 1
                return True
            
        except Exception as e:
            self.stats['errors'] += 1
            return False
    
    def scan_file_storages(self, search_terms):
        """Поиск в файлохранилищах"""
        print(f"\n🔍 ПОИСК В ФАЙЛОХРАНИЛИЩАХ")
        print("=" * 50)
        
        results = []
        for storage in self.file_storages:
            for term in search_terms:
                self.stats['total_scanned'] += 1
                print(f"\n🔍 Поиск '{term}' в {storage}")
                
                # Google Dorking для файлохранилищ
                google_query = f'site:{storage} "{term}" filetype:zip OR filetype:sql OR filetype:json'
                
                try:
                    print(f"  🔍 Google Dork: {google_query}")
                    # Реальный поиск требует API
                    
                except Exception as e:
                    self.stats['errors'] += 1
                
                time.sleep(1)
        
        return results
    
    def check_osint_databases(self, domains_or_emails):
        """Проверка в OSINT базах утечек"""
        print(f"\n🔍 ПРОВЕРКА OSINT БАЗ УТЕЧЕК")
        print("=" * 50)
        
        results = []
        for target in domains_or_emails:
            self.stats['total_scanned'] += 1
            print(f"\n🎯 Проверяю: {target}")
            
            # HaveIBeenPwned (требует API ключ)
            hibp_key = os.getenv('HIBP_API_KEY')
            if hibp_key:
                try:
                    headers = {'hibp-api-key': hibp_key}
                    url = f"https://haveibeenpwned.com/api/v3/breachedaccount/{target}"
                    response = requests.get(url, headers=headers, timeout=10)
                    
                    if response.status_code == 200:
                        breaches = response.json()
                        print(f"  ✅ HaveIBeenPwned: {len(breaches)} утечек")
                        self.stats['osint_hits'] += len(breaches)
                        results.extend(breaches)
                    
                except Exception as e:
                    print(f"  ❌ HIBP ошибка: {e}")
            
            # DeHashed (требует API ключ)
            dehashed_key = os.getenv('DEHASHED_API_KEY')
            if dehashed_key:
                try:
                    auth = ('email', dehashed_key)
                    url = f"https://api.dehashed.com/search?query={target}"
                    response = requests.get(url, auth=auth, timeout=10)
                    
                    if response.status_code == 200:
                        data = response.json()
                        entries = data.get('entries', [])
                        print(f"  ✅ DeHashed: {len(entries)} записей")
                        self.stats['osint_hits'] += len(entries)
                        results.extend(entries)
                    
                except Exception as e:
                    print(f"  ❌ DeHashed ошибка: {e}")
            
            time.sleep(1)
        
        return results
    
    def generate_comprehensive_report(self):
        """Генерация подробного отчета"""
        print("\n" + "=" * 80)
        print("📊 ИТОГОВЫЙ OSINT ОТЧЕТ")
        print("=" * 80)
        
        print(f"🔍 Всего проверено целей: {self.stats['total_scanned']}")
        print(f"💥 Найдено утечек/доступов: {self.stats['leaks_found']}")
        print(f"💾 Скачано файлов: {self.stats['files_downloaded']}")
        print(f"🎯 OSINT совпадений: {self.stats['osint_hits']}")
        print(f"❌ Ошибок: {self.stats['errors']}")
        
        # Сохраняем JSON отчет
        report_data = {
            'timestamp': datetime.now().isoformat(),
            'statistics': self.stats,
            'output_directory': str(self.output_dir.absolute())
        }
        
        report_file = self.output_dir / 'osint_report.json'
        with open(report_file, 'w') as f:
            json.dump(report_data, f, indent=2)
        
        print(f"\n📋 Подробный отчет: {report_file}")
        print(f"📁 Все результаты в: {self.output_dir.absolute()}")
        
        # Показываем структуру результатов
        self.show_results_tree()
    
    def show_results_tree(self):
        """Показать дерево результатов"""
        print(f"\n📁 СТРУКТУРА РЕЗУЛЬТАТОВ:")
        
        for item in self.output_dir.rglob('*'):
            if item.is_file():
                relative_path = item.relative_to(self.output_dir)
                size = item.stat().st_size
                print(f"  📄 {relative_path} ({size} байт)")

def main():
    parser = argparse.ArgumentParser(description='OSINT Cloud Hunter - Продвинутый сканер утечек')
    parser.add_argument('--provider', choices=['aws', 'github', 'digitalocean', 'all'], 
                       default='all', help='Провайдер для сканирования')
    parser.add_argument('--targets', default='target.txt', help='Файл с целями')
    parser.add_argument('--github-token', help='GitHub Personal Access Token')
    parser.add_argument('--osint-targets', help='Файл с email/доменами для OSINT')
    
    args = parser.parse_args()
    
    print("🚀 OSINT CLOUD HUNTER - ПРОДВИНУТЫЙ СКАНЕР УТЕЧЕК")
    print("=" * 80)
    
    hunter = OSINTCloudHunter()
    
    # Загружаем цели
    targets_file = Path(args.targets)
    if targets_file.exists():
        with open(targets_file, 'r') as f:
            targets = [line.strip() for line in f if line.strip()]
    else:
        targets = ['backup', 'config', 'data', 'files', 'uploads']
    
    print(f"📋 Загружено целей: {len(targets)}")
    
    # Выполняем сканирование
    if args.provider in ['aws', 'all']:
        hunter.scan_cloud_provider('aws', targets)
    
    if args.provider in ['digitalocean', 'all']:
        hunter.scan_cloud_provider('digitalocean', targets)
    
    if args.provider in ['github', 'all']:
        # GitHub поиск утечек
        github_queries = [
            f'"{target}" password', f'"{target}" api_key', 
            f'"{target}" secret', f'"{target}" token'
            for target in targets[:5]
        ]
        hunter.scan_github_leaks(github_queries, args.github_token)
    
    # Поиск в файлохранилищах
    hunter.scan_file_storages(targets[:3])
    
    # OSINT проверка
    if args.osint_targets:
        osint_file = Path(args.osint_targets)
        if osint_file.exists():
            with open(osint_file, 'r') as f:
                osint_targets = [line.strip() for line in f if line.strip()]
            hunter.check_osint_databases(osint_targets)
    
    hunter.generate_comprehensive_report()

if __name__ == "__main__":
    main()
