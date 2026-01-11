# 🕵️ OSINT CLOUD HUNTER - Руководство

## 🚀 Возможности

### ☁️ Облачные провайдеры:
- **AWS S3** - с credentials и анонимно
- **DigitalOcean Spaces** 
- **Linode Objects**
- **Vultr Objects**
- **Scaleway**
- **Wasabi**

### 🔍 OSINT источники:
- **HaveIBeenPwned** - проверка утечек email
- **DeHashed** - поиск в базах утечек
- **GitHub** - поиск секретов в коде
- **Файлохранилища** - Mega, Dropbox, Google Drive и др.

### 📁 Что ищет:
- `.env` файлы с секретами
- `config.json`, `database.yml`
- `backup.zip`, `dump.sql`
- `private.key`, `id_rsa`
- `credentials.json`, `secrets.json`

## 🛠️ Настройка

### 1. AWS Credentials
```bash
aws configure
# или
export AWS_ACCESS_KEY_ID=your_key
export AWS_SECRET_ACCESS_KEY=your_secret
```

### 2. DigitalOcean
```bash
export DO_ACCESS_KEY_ID=your_do_key
export DO_SECRET_ACCESS_KEY=your_do_secret
```

### 3. GitHub Token
```bash
export GITHUB_TOKEN=your_github_token
```

### 4. OSINT API ключи
```bash
export HIBP_API_KEY=your_hibp_key
export DEHASHED_API_KEY=your_dehashed_key
```

## 🎯 Использование

### Полное сканирование всех провайдеров:
```bash
python3 osint_cloud_hunter.py --provider all --targets target.txt --osint-targets osint_targets.txt
```

### Только AWS S3:
```bash
python3 osint_cloud_hunter.py --provider aws --targets target.txt
```

### Только GitHub поиск:
```bash
python3 osint_cloud_hunter.py --provider github --github-token YOUR_TOKEN
```

### С OSINT проверкой:
```bash
python3 osint_cloud_hunter.py --provider all --osint-targets emails.txt
```

## 📊 Результаты

Все результаты сохраняются в `./osint_results/`:

```
osint_results/
├── aws/
│   ├── backup/
│   │   ├── .env
│   │   └── config.json
│   └── config/
├── digitalocean/
├── github_leaks/
│   ├── company_repo_.env
│   └── startup_config.json
└── osint_report.json
```

## 🔥 Продвинутые функции

### 1. Мульти-регион сканирование
Автоматически проверяет разные регионы AWS, DO и других провайдеров.

### 2. GitHub Code Search
Ищет утечки секретов в публичных репозиториях по паттернам:
- `"company" password`
- `"api_key" secret`
- `"database" credentials`

### 3. Файлохранилища Google Dorking
Генерирует поисковые запросы для:
- Mega.nz
- Dropbox
- Google Drive
- MediaFire
- и других

### 4. OSINT базы утечек
Проверяет email/домены в:
- HaveIBeenPwned
- DeHashed
- LeakCheck

## ⚠️ Безопасность

- Используйте только для легальных целей
- Получите разрешение перед сканированием
- Не злоупотребляйте API лимитами
- Храните найденные данные безопасно

## 🛡️ Rate Limits

- GitHub: 5000 запросов/час с токеном
- HaveIBeenPwned: 1 запрос/1.5 сек
- DeHashed: зависит от подписки

## 📈 Советы по эффективности

1. **Используйте специфичные цели** - вместо "backup" используйте "company-backup-2024"
2. **Комбинируйте провайдеры** - один бакет может быть на разных платформах
3. **Проверяйте разные регионы** - данные могут быть в любом регионе
4. **Мониторьте GitHub** - новые утечки появляются постоянно

## 🔧 Troubleshooting

### Ошибка AWS credentials:
```bash
aws configure list
aws sts get-caller-identity
```

### GitHub rate limit:
- Получите Personal Access Token
- Используйте несколько токенов по очереди

### DigitalOcean 403:
- Проверьте правильность ключей
- Убедитесь что регион корректный

## 📞 Поддержка

При проблемах проверьте:
1. Правильность API ключей
2. Сетевое соединение
3. Лимиты запросов
4. Логи в `osint_report.json`
