#!/usr/bin/env python3
"""
Тест меню - показать только меню без запуска
"""

def show_test_menu():
    print("\n" + "=" * 70)
    print("🚀 S3 HUNTER PRO - ИНТЕРАКТИВНОЕ МЕНЮ")
    print("=" * 70)
    print()
    print("📋 ВЫБЕРИТЕ РЕЖИМ СКАНИРОВАНИЯ:")
    print()
    print("☁️  ОБЛАЧНЫЕ ПРОВАЙДЕРЫ:")
    print("   1️⃣  AWS S3 (с credentials)")
    print("   2️⃣  AWS S3 (анонимно)")
    print("   3️⃣  DigitalOcean Spaces")
    print("   🌟 ВЫБОР ПРОВАЙДЕРА (Linode, Vultr, Scaleway, Wasabi)")
    print("   4️⃣  ↑ Меню всех облачных провайдеров ↑")
    print()
    print("🕵️  OSINT И ПОИСК:")
    print("   5️⃣  GitHub поиск утечек")
    print("   6️⃣  OSINT базы утечек (HaveIBeenPwned, DeHashed)")
    print("   7️⃣  Файлохранилища (Mega, Dropbox, Drive)")
    print()
    print("🔥 КОМБО РЕЖИМЫ:")
    print("   8️⃣  Все облачные провайдеры")
    print("   9️⃣  Полное OSINT сканирование")
    print("   🔟 Простое HTTP сканирование")
    print()
    print("🔥🔥🔥 БЫСТРОЕ МЕНЮ ВСЕХ ПРОВАЙДЕРОВ 🔥🔥🔥")
    print("⚡ ← Нажмите ⚡ для выбора из 17 провайдеров!")
    print()
    print("🔧 Настройка credentials")
    print()
    print("0️⃣  Выход")
    print()
    
    print("🎯 ВЫБОР ПРОВАЙДЕРОВ ДОСТУПЕН В:")
    print("   • Пункт 4️⃣  - Детальное меню провайдеров")
    print("   • Пункт 8️⃣  - Все провайдеры сразу")
    print("   • Символ ⚡ - Быстрое меню (17 вариантов)")
    print()

if __name__ == "__main__":
    show_test_menu()
    print("👆 ВОТ ГДЕ ВЫБОР ПРОВАЙДЕРОВ!")
    print()
    print("Для запуска используйте: python3 interactive_scanner.py")
