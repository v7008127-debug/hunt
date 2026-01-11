"""
S3SCANNER WRAPPER - интеграция внешнего s3scanner
"""

import subprocess
import json
import os
from pathlib import Path

class S3ScannerWrapper:
    def __init__(self):
        self.scanner_path = Path(__file__).parent / "s3scanner_bin"
        self.results = {}
        
    def scan_bucket(self, bucket_name, output_format="json"):
        """Сканирование бакета через s3scanner"""
        try:
            # Проверяем что s3scanner существует
            if not self.scanner_path.exists():
                return False, "s3scanner не найден в папке проекта"
            
            # Делаем файл исполняемым
            os.chmod(self.scanner_path, 0o755)
            
            # Запускаем s3scanner
            cmd = [str(self.scanner_path), "-bucket", bucket_name]
            
            if output_format == "json":
                cmd.extend(["-json"])
            
            result = subprocess.run(
                cmd, 
                capture_output=True, 
                text=True, 
                timeout=60
            )
            
            if result.returncode == 0:
                if output_format == "json":
                    try:
                        data = json.loads(result.stdout)
                        return True, data
                    except json.JSONDecodeError:
                        return True, {"output": result.stdout, "error": result.stderr}
                else:
                    return True, {"output": result.stdout, "error": result.stderr}
            else:
                return False, f"Ошибка s3scanner: {result.stderr}"
                
        except subprocess.TimeoutExpired:
            return False, "Таймаут s3scanner (60 сек)"
        except Exception as e:
            return False, f"Ошибка запуска s3scanner: {str(e)}"
    
    def scan_multiple_buckets(self, bucket_list):
        """Сканирование нескольких бакетов"""
        results = {}
        
        for bucket in bucket_list:
            success, result = self.scan_bucket(bucket)
            results[bucket] = {
                "success": success,
                "data": result
            }
            
        return results
    
    def scan_from_wordlist(self, wordlist_path, provider="aws"):
        """Сканирование из wordlist файла"""
        try:
            if not os.path.exists(wordlist_path):
                return False, "Wordlist файл не найден"
            
            cmd = [
                str(self.scanner_path), 
                "-provider", provider,
                "-enumerate", 
                "-bucket-file", wordlist_path,
                "-json"
            ]
            
            result = subprocess.run(
                cmd, 
                capture_output=True, 
                text=True, 
                timeout=300  # 5 минут для wordlist
            )
            
            if result.returncode == 0:
                try:
                    data = json.loads(result.stdout)
                    return True, data
                except json.JSONDecodeError:
                    return True, {"output": result.stdout, "error": result.stderr}
            else:
                return False, f"Ошибка s3scanner wordlist: {result.stderr}"
                
        except subprocess.TimeoutExpired:
            return False, "Таймаут s3scanner wordlist (5 мин)"
        except Exception as e:
            return False, f"Ошибка wordlist сканирования: {str(e)}"
    
    def get_scanner_version(self):
        """Получение версии s3scanner"""
        try:
            result = subprocess.run(
                [str(self.scanner_path), "-version"], 
                capture_output=True, 
                text=True, 
                timeout=10
            )
            return result.stdout.strip()
        except:
            return "Неизвестная версия"
