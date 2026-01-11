#!/usr/bin/env python3
"""
Попытка найти публичные S3 бакеты разными способами
"""

import requests
import time
from pathlib import Path

def try_bucket_access(bucket_name):
    """Пробуем разные способы доступа к бакету"""
    print(f"\n🔍 ПРОВЕРЯЮ БАКЕТ: {bucket_name}")
    
    # Разные URL форматы
    url_formats = [
        f"https://{bucket_name}.s3.amazonaws.com/",
        f"https://s3.amazonaws.com/{bucket_name}/",
        f"https://{bucket_name}.s3-website-us-east-1.amazonaws.com/",
        f"http://{bucket_name}.s3-website-us-east-1.amazonaws.com/",
        f"https://{bucket_name}.s3-us-west-2.amazonaws.com/",
        f"https://{bucket_name}.s3-eu-west-1.amazonaws.com/",
    ]
    
    for url in url_formats:
        try:
            print(f"  Пробую: {url}")
            response = requests.get(url, timeout=5)
            
            if response.status_code == 200:
                print(f"  ✅ ДОСТУПЕН! Код: {response.status_code}")
                print(f"  📄 Размер ответа: {len(response.content)} байт")
                
                # Сохраняем листинг
                output_dir = Path('./bucket_listings')
                output_dir.mkdir(exist_ok=True)
                
                with open(output_dir / f"{bucket_name}_listing.xml", 'w') as f:
                    f.write(response.text)
                
                return True, url, response.text[:500]
                
            elif response.status_code == 403:
                print(f"  ❌ Доступ запрещен (403)")
            elif response.status_code == 404:
                print(f"  ❌ Не найден (404)")
            else:
                print(f"  ❌ Код: {response.status_code}")
                
        except Exception as e:
            print(f"  ❌ Ошибка: {e}")
        
        time.sleep(0.2)  # Пауза между запросами
    
    return False, None, None

def main():
    print("🚀 ПОИСК ПУБЛИЧНЫХ S3 БАКЕТОВ")
    print("=" * 50)
    
    # Читаем список бакетов из файла
    bucket_file = Path('./target.txt')
    if bucket_file.exists():
        with open(bucket_file, 'r') as f:
            buckets = [line.strip() for line in f if line.strip()]
    else:
        # Базовый список если файла нет
        buckets = ['backup', 'backups', 'config', 'data', 'files']
    
    print(f"📋 Проверяю {len(buckets)} бакетов...")
    
    accessible_buckets = []
    
    for bucket in buckets:
        success, url, content = try_bucket_access(bucket)
        if success:
            accessible_buckets.append({
                'name': bucket,
                'url': url,
                'preview': content
            })
    
    print("\n" + "=" * 50)
    print("📊 РЕЗУЛЬТАТЫ")
    print("=" * 50)
    
    if accessible_buckets:
        print(f"✅ Найдено доступных бакетов: {len(accessible_buckets)}")
        for bucket in accessible_buckets:
            print(f"\n📂 {bucket['name']}")
            print(f"   URL: {bucket['url']}")
            print(f"   Превью: {bucket['preview'][:100]}...")
    else:
        print("❌ Доступных бакетов не найдено")
        print("\n💡 РЕКОМЕНДАЦИИ:")
        print("1. Настройте AWS credentials: aws configure")
        print("2. Попробуйте другие имена бакетов")
        print("3. Используйте специализированные инструменты")

if __name__ == "__main__":
    main()
