"""
СИСТЕМА ФИЛЬТРОВ ПОИСКА
- Фильтры по типам хранилищ
- Фильтры по типам данных
- Фильтры по облачным провайдерам
"""

import re
from typing import Dict, List, Set

class SearchFilters:
    def __init__(self):
        # Типы хранилищ
        self.storage_types = {
            "S3 / Object Storage": {
                "patterns": [r"s3", r"bucket", r"object.?storage", r"minio", r"ceph"],
                "extensions": [".s3", ".bucket"],
                "keywords": ["s3", "bucket", "object", "storage", "aws", "minio"]
            },
            "DB Backups": {
                "patterns": [r"backup", r"dump", r"\.sql", r"\.db", r"database"],
                "extensions": [".sql", ".db", ".dump", ".bak", ".backup"],
                "keywords": ["backup", "dump", "database", "mysql", "postgres", "mongo"]
            },
            "File Server": {
                "patterns": [r"file.?server", r"nas", r"smb", r"nfs", r"share"],
                "extensions": [],
                "keywords": ["fileserver", "nas", "smb", "nfs", "share", "network"]
            },
            "Cloud VM Storage": {
                "patterns": [r"vm", r"virtual", r"disk", r"volume", r"instance"],
                "extensions": [".vhd", ".vmdk", ".qcow2", ".img"],
                "keywords": ["vm", "virtual", "disk", "volume", "instance", "machine"]
            },
            "FTP / SFTP": {
                "patterns": [r"ftp", r"sftp", r"ftps"],
                "extensions": [],
                "keywords": ["ftp", "sftp", "ftps", "file", "transfer"]
            },
            "Custom": {
                "patterns": [r"custom", r"other", r"misc"],
                "extensions": [],
                "keywords": ["custom", "other", "misc", "unknown"]
            }
        }
        
        # Типы данных
        self.data_types = {
            "Конфигурации": {
                "patterns": [r"config", r"\.env", r"\.ini", r"\.yml", r"\.yaml", r"\.conf"],
                "extensions": [".env", ".ini", ".yml", ".yaml", ".conf", ".config", ".cfg"],
                "keywords": ["config", "configuration", "settings", "env", "environment"]
            },
            "Секреты / ключи": {
                "patterns": [r"secret", r"key", r"password", r"token", r"api.?key", r"private.?key"],
                "extensions": [".key", ".pem", ".p12", ".pfx", ".crt", ".cert"],
                "keywords": ["secret", "key", "password", "token", "api", "private", "auth"]
            },
            "Базы данных": {
                "patterns": [r"\.sql", r"\.db", r"dump", r"database", r"mysql", r"postgres", r"mongo"],
                "extensions": [".sql", ".db", ".sqlite", ".dump", ".bak", ".backup"],
                "keywords": ["database", "sql", "mysql", "postgres", "mongodb", "dump", "backup"]
            },
            "Медиа файлы": {
                "patterns": [r"media", r"image", r"video", r"audio"],
                "extensions": [".jpg", ".jpeg", ".png", ".gif", ".mp4", ".avi", ".mp3", ".wav", ".pdf"],
                "keywords": ["media", "image", "video", "audio", "photo", "picture", "movie"]
            },
            "Документы": {
                "patterns": [r"document", r"doc", r"pdf", r"text"],
                "extensions": [".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx", ".txt"],
                "keywords": ["document", "doc", "pdf", "text", "office", "word", "excel"]
            },
            "Архивы": {
                "patterns": [r"archive", r"\.zip", r"\.tar", r"\.gz", r"\.rar"],
                "extensions": [".zip", ".tar", ".gz", ".rar", ".7z", ".bz2", ".xz"],
                "keywords": ["archive", "zip", "tar", "compressed", "backup"]
            },
            "Логи / отчеты": {
                "patterns": [r"log", r"report", r"\.log", r"\.txt"],
                "extensions": [".log", ".txt", ".out", ".err"],
                "keywords": ["log", "report", "output", "error", "debug", "trace"]
            },
            "Скрипты": {
                "patterns": [r"script", r"\.sh", r"\.py", r"\.js", r"\.ps1"],
                "extensions": [".sh", ".py", ".js", ".ps1", ".bat", ".cmd", ".pl"],
                "keywords": ["script", "code", "automation", "bash", "python", "javascript"]
            }
        }
        
        # Облачные провайдеры
        self.cloud_providers = {
            "AWS": {
                "patterns": [r"aws", r"amazon", r"s3", r"ec2", r"lambda"],
                "keywords": ["aws", "amazon", "s3", "ec2", "lambda", "cloudfront"]
            },
            "Google Cloud": {
                "patterns": [r"gcp", r"google", r"cloud", r"storage"],
                "keywords": ["gcp", "google", "cloud", "storage", "compute", "bigquery"]
            },
            "DigitalOcean": {
                "patterns": [r"digitalocean", r"do", r"droplet"],
                "keywords": ["digitalocean", "droplet", "spaces", "kubernetes"]
            },
            "Azure": {
                "patterns": [r"azure", r"microsoft", r"blob"],
                "keywords": ["azure", "microsoft", "blob", "storage", "vm"]
            },
            "Scaleway": {
                "patterns": [r"scaleway", r"scw"],
                "keywords": ["scaleway", "scw", "object", "storage"]
            },
            "Linode": {
                "patterns": [r"linode"],
                "keywords": ["linode", "object", "storage", "compute"]
            },
            "DreamHost": {
                "patterns": [r"dreamhost", r"dream"],
                "keywords": ["dreamhost", "dream", "hosting", "cloud"]
            }
        }
    
    def match_storage_type(self, text: str) -> List[str]:
        """Определение типа хранилища по тексту"""
        matches = []
        text_lower = text.lower()
        
        for storage_type, config in self.storage_types.items():
            # Проверяем паттерны
            for pattern in config["patterns"]:
                if re.search(pattern, text_lower):
                    matches.append(storage_type)
                    break
            
            # Проверяем ключевые слова
            for keyword in config["keywords"]:
                if keyword in text_lower:
                    matches.append(storage_type)
                    break
        
        return list(set(matches))  # Убираем дубликаты
    
    def match_data_type(self, filename: str, content: str = "") -> List[str]:
        """Определение типа данных по имени файла и содержимому"""
        matches = []
        filename_lower = filename.lower()
        content_lower = content.lower()
        
        for data_type, config in self.data_types.items():
            matched = False
            
            # Проверяем расширения
            for ext in config["extensions"]:
                if filename_lower.endswith(ext):
                    matches.append(data_type)
                    matched = True
                    break
            
            if not matched:
                # Проверяем паттерны в имени файла
                for pattern in config["patterns"]:
                    if re.search(pattern, filename_lower):
                        matches.append(data_type)
                        matched = True
                        break
                
                # Проверяем ключевые слова в содержимом
                if not matched and content:
                    for keyword in config["keywords"]:
                        if keyword in content_lower:
                            matches.append(data_type)
                            break
        
        return list(set(matches))
    
    def match_cloud_provider(self, text: str) -> List[str]:
        """Определение облачного провайдера"""
        matches = []
        text_lower = text.lower()
        
        for provider, config in self.cloud_providers.items():
            # Проверяем паттерны
            for pattern in config["patterns"]:
                if re.search(pattern, text_lower):
                    matches.append(provider)
                    break
            
            # Проверяем ключевые слова
            if provider not in matches:
                for keyword in config["keywords"]:
                    if keyword in text_lower:
                        matches.append(provider)
                        break
        
        return list(set(matches))
    
    def filter_results_exclude(self, results: List[Dict], 
                              storage_filters: Set[str] = None,
                              data_filters: Set[str] = None,
                              provider_filters: Set[str] = None) -> List[Dict]:
        """Фильтрация результатов с ИСКЛЮЧЕНИЕМ заданных критериев"""
        if not any([storage_filters, data_filters, provider_filters]):
            return results
        
        filtered = []
        
        for result in results:
            exclude = False
            
            # Проверяем нужно ли исключить по типу хранилища
            if storage_filters:
                storage_matches = self.match_storage_type(str(result))
                if any(match in storage_filters for match in storage_matches):
                    exclude = True
            
            # Проверяем нужно ли исключить по типу данных
            if data_filters and not exclude:
                filename = result.get('filename', result.get('key', ''))
                content = result.get('content', '')
                data_matches = self.match_data_type(filename, content)
                if any(match in data_filters for match in data_matches):
                    exclude = True
            
            # Проверяем нужно ли исключить по провайдеру
            if provider_filters and not exclude:
                provider_matches = self.match_cloud_provider(str(result))
                if any(match in provider_filters for match in provider_matches):
                    exclude = True
            
            # Добавляем результат только если его НЕ нужно исключать
            if not exclude:
                filtered.append(result)
        
        return filtered
    
    def filter_results(self, results: List[Dict], 
                      storage_filters: Set[str] = None,
                      data_filters: Set[str] = None,
                      provider_filters: Set[str] = None) -> List[Dict]:
        """Фильтрация результатов по заданным критериям"""
        if not any([storage_filters, data_filters, provider_filters]):
            return results
        
        filtered = []
        
        for result in results:
            include = True
            
            # Фильтр по типу хранилища
            if storage_filters:
                storage_matches = self.match_storage_type(str(result))
                if not any(match in storage_filters for match in storage_matches):
                    include = False
            
            # Фильтр по типу данных
            if data_filters and include:
                filename = result.get('filename', result.get('key', ''))
                content = result.get('content', '')
                data_matches = self.match_data_type(filename, content)
                if not any(match in data_filters for match in data_matches):
                    include = False
            
            # Фильтр по провайдеру
            if provider_filters and include:
                provider_matches = self.match_cloud_provider(str(result))
                if not any(match in provider_filters for match in provider_matches):
                    include = False
            
            if include:
                filtered.append(result)
        
        return filtered
    
    def get_filter_stats(self, results: List[Dict]) -> Dict:
        """Получение статистики по фильтрам"""
        stats = {
            "storage_types": {},
            "data_types": {},
            "cloud_providers": {}
        }
        
        for result in results:
            # Статистика типов хранилища
            storage_matches = self.match_storage_type(str(result))
            for match in storage_matches:
                stats["storage_types"][match] = stats["storage_types"].get(match, 0) + 1
            
            # Статистика типов данных
            filename = result.get('filename', result.get('key', ''))
            content = result.get('content', '')
            data_matches = self.match_data_type(filename, content)
            for match in data_matches:
                stats["data_types"][match] = stats["data_types"].get(match, 0) + 1
            
            # Статистика провайдеров
            provider_matches = self.match_cloud_provider(str(result))
            for match in provider_matches:
                stats["cloud_providers"][match] = stats["cloud_providers"].get(match, 0) + 1
        
        return stats
