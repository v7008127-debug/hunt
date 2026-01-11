"""
S3 ANALYZER - реальная cloud-логика для твоего GUI
"""

import json
import re
import boto3
from botocore.exceptions import ClientError
import requests
from urllib.parse import urlparse
import base64

class S3RealAnalyzer:
    def __init__(self):
        self.client = None
        self.results = {}
        
    def connect_aws(self, profile='default', provider='AWS', region='us-east-1'):
        """Подключение к облаку"""
        try:
            try:
                session = boto3.Session(profile_name=profile)
            except Exception:
                session = boto3.Session()
            
            endpoint_url = None
            if provider == 'DigitalOcean':
                endpoint_url = f'https://{region}.digitaloceanspaces.com'
            elif provider == 'Linode':
                endpoint_url = f'https://{region}.linodeobjects.com'
            elif provider == 'Vultr':
                endpoint_url = f'https://{region}.vultrobjects.com'
            elif provider == 'Wasabi':
                endpoint_url = f'https://s3.wasabisys.com'
            elif provider == 'Scaleway':
                endpoint_url = f'https://s3.fr-par.scw.cloud'
            elif provider == 'Alibaba Cloud':
                endpoint_url = f'https://oss-{region}.aliyuncs.com'
            
            if endpoint_url:
                self.client = session.client('s3', endpoint_url=endpoint_url, region_name=region)
                return True, f"✅ {provider} подключен ({region})"
            else:
                self.client = session.client('s3', region_name=region if region else None)
                return True, f"✅ {provider} подключен"
        except Exception as e:
            return False, f"❌ Ошибка подключения {provider}: {str(e)}"
    
    def analyze_bucket(self, bucket_name):
        """Полный анализ бакета"""
        findings = {
            'bucket': bucket_name,
            'public': False,
            'acl_issues': [],
            'policy_issues': [],
            'objects': [],
            'secrets_found': [],
            'score': 0
        }
        
        try:
            # 1. Проверка существования
            self.client.head_bucket(Bucket=bucket_name)
            findings['exists'] = True
            
            # 2. Проверка публичного доступа через ACL
            acl = self.client.get_bucket_acl(Bucket=bucket_name)
            findings['acl'] = self._analyze_acl(acl)
            
            # 3. Проверка политики бакета
            try:
                policy = self.client.get_bucket_policy(Bucket=bucket_name)
                findings['policy'] = self._analyze_policy(policy['Policy'])
            except:
                findings['policy'] = "No bucket policy"
            
            # 4. Проверка публичного доступа через блоки
            try:
                public_access = self.client.get_public_access_block(Bucket=bucket_name)
                findings['public_access_block'] = public_access
            except:
                pass
            
            # 5. Листинг объектов (первые 100)
            objects = self.client.list_objects_v2(Bucket=bucket_name, MaxKeys=100)
            if 'Contents' in objects:
                for obj in objects['Contents']:
                    obj_analysis = self._analyze_object(obj['Key'])
                    findings['objects'].append(obj_analysis)
                    
                    # Проверка на секреты в именах файлов
                    secrets = self._check_for_secrets(obj['Key'])
                    if secrets:
                        findings['secrets_found'].extend(secrets)
            
            # 6. Расчет скора
            findings['score'] = self._calculate_score(findings)
            findings['risk_level'] = self._get_risk_level(findings['score'])
            
            return True, findings
            
        except ClientError as e:
            error_code = e.response['Error']['Code']
            if error_code == '404':
                return False, "Bucket does not exist"
            elif error_code == '403':
                findings['exists'] = True
                findings['acl_issues'].append("Access denied - bucket is private")
                return True, findings
            else:
                return False, f"AWS Error: {error_code}"
    
    def _analyze_acl(self, acl_data):
        """Анализ ACL"""
        issues = []
        
        for grant in acl_data.get('Grants', []):
            grantee = grant.get('Grantee', {})
            
            # Проверка на публичный доступ
            if 'URI' in grantee:
                uri = grantee['URI']
                if 'AllUsers' in uri:
                    issues.append(f"PUBLIC ACCESS: {grant.get('Permission')} for AllUsers")
                elif 'AuthenticatedUsers' in uri:
                    issues.append(f"AUTHENTICATED USERS: {grant.get('Permission')} for AWS users")
        
        return {
            'owner': acl_data.get('Owner', {}).get('DisplayName', 'Unknown'),
            'issues': issues,
            'public': any('PUBLIC' in issue for issue in issues)
        }
    
    def _analyze_policy(self, policy_json):
        """Анализ политики бакета"""
        try:
            policy = json.loads(policy_json)
            issues = []
            
            for statement in policy.get('Statement', []):
                # Проверка на wildcard principal
                principal = statement.get('Principal', {})
                if principal == '*':
                    issues.append("WILDCARD PRINCIPAL: Anyone can access")
                
                # Проверка опасных действий
                actions = statement.get('Action', [])
                if isinstance(actions, str):
                    actions = [actions]
                
                dangerous = ['s3:*', 's3:Put*', 's3:Delete*']
                for action in actions:
                    if any(d in action for d in dangerous):
                        issues.append(f"DANGEROUS ACTION: {action}")
            
            return {
                'issues': issues,
                'has_dangerous': len(issues) > 0
            }
        except:
            return {"error": "Invalid policy JSON"}
    
    def _analyze_object(self, key):
        """Анализ объекта"""
        analysis = {
            'key': key,
            'sensitive': False,
            'type': 'unknown'
        }
        
        # Проверка на чувствительные имена файлов
        sensitive_patterns = [
            r'\.env$', r'config\.', r'secret', r'password', 
            r'private', r'key', r'backup', r'dump',
            r'\.sql$', r'\.pem$', r'\.key$', r'\.ppk$',
            r'wp-config\.php$', r'database\.yml$'
        ]
        
        for pattern in sensitive_patterns:
            if re.search(pattern, key, re.IGNORECASE):
                analysis['sensitive'] = True
                analysis['type'] = 'sensitive_file'
                break
        
        # Проверка расширений
        if key.endswith(('.txt', '.log', '.md')):
            analysis['type'] = 'text'
        elif key.endswith(('.jpg', '.png', '.gif', '.mp4')):
            analysis['type'] = 'media'
        elif key.endswith(('.zip', '.tar', '.gz')):
            analysis['type'] = 'archive'
        
        return analysis
    
    def _check_for_secrets(self, text):
        """Поиск секретов в тексте"""
        patterns = {
            'AWS_ACCESS_KEY': r'AKIA[0-9A-Z]{16}',
            'AWS_SECRET_KEY': r'[0-9a-zA-Z/+]{40}',
            'PRIVATE_KEY': r'-----BEGIN (RSA|DSA|EC|OPENSSH) PRIVATE KEY-----',
            'DATABASE_URL': r'(mysql|postgres|mongodb)://[^:]+:[^@]+@[^/]+/[^\s]+',
            'API_KEY': r'(api[_-]?key|secret)[=:\s]+["\']?[A-Za-z0-9_-]{20,}["\']?'
        }
        
        found = []
        for name, pattern in patterns.items():
            if re.search(pattern, text, re.IGNORECASE):
                found.append({
                    'type': name,
                    'match': re.search(pattern, text, re.IGNORECASE).group()
                })
        
        return found
    
    def _calculate_score(self, findings):
        """Расчет скора риска"""
        score = 0
        
        # ACL issues
        if findings.get('acl', {}).get('public'):
            score += 30
        
        # Policy issues
        if findings.get('policy', {}).get('has_dangerous'):
            score += 25
        
        # Sensitive objects
        sensitive_objs = sum(1 for obj in findings.get('objects', []) if obj.get('sensitive'))
        score += sensitive_objs * 5
        
        # Secrets found
        score += len(findings.get('secrets_found', [])) * 15
        
        return min(score, 100)
    
    def _get_risk_level(self, score):
        """Уровень риска"""
        if score >= 70:
            return "🔴 CRITICAL"
        elif score >= 40:
            return "🟠 HIGH"
        elif score >= 20:
            return "🟡 MEDIUM"
        else:
            return "🟢 LOW"
    
    def check_s3_url(self, url):
        """Проверка S3 URL"""
        parsed = urlparse(url)
        
        if parsed.netloc.endswith('.s3.amazonaws.com'):
            bucket = parsed.netloc.replace('.s3.amazonaws.com', '')
            key = parsed.path.lstrip('/')
            return bucket, key
        elif 's3://' in url:
            # s3://bucket/key format
            bucket = url.replace('s3://', '').split('/')[0]
            key = url.replace(f's3://{bucket}/', '')
            return bucket, key
        
        return None, None
    
    def test_permissions(self, bucket_name):
        """Тест разрешений"""
        tests = {
            'list_objects': False,
            'read_object': False,
            'write_object': False,
            'delete_object': False,
            'acl_read': False,
            'acl_write': False
        }
        
        test_key = f"test_permission_{hash(bucket_name)}.txt"
        
        try:
            # Test list
            self.client.list_objects_v2(Bucket=bucket_name, MaxKeys=1)
            tests['list_objects'] = True
        except:
            pass
        
        try:
            # Test write
            self.client.put_object(Bucket=bucket_name, Key=test_key, Body=b'test')
            tests['write_object'] = True
        except:
            pass
        
        if tests['write_object']:
            try:
                # Test read
                self.client.get_object(Bucket=bucket_name, Key=test_key)
                tests['read_object'] = True
                
                # Test delete
                self.client.delete_object(Bucket=bucket_name, Key=test_key)
                tests['delete_object'] = True
            except:
                pass
        
        return tests
