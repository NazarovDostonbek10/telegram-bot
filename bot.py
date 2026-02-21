"""
╔══════════════════════════════════════════════════════════════╗
║                     PRO MAX SHOP BOT v2.0                    ║
║                    Professional magazin boti                 ║
╚══════════════════════════════════════════════════════════════╝
"""

import asyncio
import logging
import sqlite3
from datetime import datetime
from typing import Dict, List, Optional
import json
import random
import string
import sys
import os

from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import (
    ReplyKeyboardMarkup, KeyboardButton, 
    InlineKeyboardMarkup, InlineKeyboardButton,
    Message, CallbackQuery
)
from aiogram.utils.keyboard import ReplyKeyboardBuilder, InlineKeyboardBuilder
import re

# ============================================
# 1. KONFIGURATSIYA - TOKEN VA ADMIN ID
# ============================================

# TOKEN - @BotFather dan olingan tokenni shu yerga yozing
BOT_TOKEN = "8591839729:AAGi0PXlApGlCQ05Fh86XyCWo5kMDeGKnWI"  # O'Z TOKENINGIZ

# Admin ID - @userinfobot dan olingan ID ni shu yerga yozing
ADMIN_IDS = [123456789]  # O'Z IDINGIZ

# ============================================
# 2. TOKEN TEKSHIRISH
# ============================================

if not BOT_TOKEN:
    print("\n" + "="*60)
    print("❌ XATO: BOT_TOKEN topilmadi!")
    print("📝 Iltimos, bot.py faylida BOT_TOKEN ni o'zgartiring:")
    print(f'BOT_TOKEN = "8591839729:AAGi0PXlApGlCQ05Fh86XyCWo5kMDeGKnWI"  # O\'z tokeningiz')
    print("="*60 + "\n")
    sys.exit(1)

# ============================================
# 3. BOTNI SOZLASH
# ============================================

try:
    bot = Bot(token=BOT_TOKEN)
    print("✅ Bot yaratildi")
except Exception as e:
    print(f"❌ Bot yaratishda xato: {e}")
    print("🔍 Token noto'g'ri yoki internet aloqasi yo'q!")
    sys.exit(1)

storage = MemoryStorage()
dp = Dispatcher(storage=storage)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ============================================
# QOLGAN KOD O'ZGARMASIDAN DAVOM ETAVERADI
# ============================================
# ============================================
# 4. MA'LUMOTLAR BAZASI
# ============================================

class Database:
    def __init__(self):
        try:
            self.conn = sqlite3.connect('shop.db', check_same_thread=False)
            self.conn.row_factory = sqlite3.Row
            self.cursor = self.conn.cursor()
            self.create_tables()
            self.add_test_data()  # BU ENDI ISHLAYDI
            print("✅ Ma'lumotlar bazasi ulandi")
        except Exception as e:
            print(f"❌ Ma'lumotlar bazasida xato: {e}")
            sys.exit(1)
    
    def create_tables(self):
        # Foydalanuvchilar
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                username TEXT,
                full_name TEXT,
                phone TEXT,
                address TEXT,
                registered_date TEXT,
                is_admin INTEGER DEFAULT 0
            )
        ''')
        
        # Kategoriyalar
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE,
                description TEXT
            )
        ''')
        
        # Mahsulotlar
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category_id INTEGER,
                name TEXT,
                description TEXT,
                price REAL,
                stock INTEGER DEFAULT 0,
                sold_count INTEGER DEFAULT 0,
                FOREIGN KEY (category_id) REFERENCES categories(id)
            )
        ''')
        
        # Savat
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS cart (
                user_id INTEGER,
                product_id INTEGER,
                quantity INTEGER,
                PRIMARY KEY (user_id, product_id)
            )
        ''')
        
        # Buyurtmalar
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_number TEXT UNIQUE,
                user_id INTEGER,
                products TEXT,
                total_price REAL,
                payment_method TEXT,
                order_status TEXT DEFAULT 'new',
                delivery_address TEXT,
                phone TEXT,
                created_at TEXT
            )
        ''')
        
        self.conn.commit()
    
    # ============= ADD_TEST_DATA METODI KLASS ICHIDA =============
    def add_test_data(self):
        # Kategoriyalar
        self.cursor.execute("SELECT COUNT(*) FROM categories")
        if self.cursor.fetchone()[0] == 0:
            categories = [
                ("📱 Telefonlar", "Eng so'nggi smartfonlar"),
                ("💻 Noutbuklar", "Zamonaviy noutbuklar"),
                ("🎧 Aksessuarlar", "Turli xil aksessuarlar"),
                ("⌚ Smart soatlar", "Aqlli soatlar va fitness trekerlar"),
                ("📷 Kameralar", "Professional va yarim professional kameralar"),
                ("🖨 Printerlar", "Ofis va uy uchun printerlar"),
                ("📺 Televizorlar", "4K, 8K Smart televizorlar"),
                ("🔊 Kolonkalar", "Bluetooth kolonkalar va musiqa tizimlari"),
                ("🎮 O'yinlar", "Video o'yinlar va konsollar"),
                ("⌨ Kompyuterlar", "Shaxsiy kompyuterlar va monitorlar"),
                ("📱 Planshetlar", "iPad va Android planshetlar"),
                ("🔋 Powerbank", "Zaxira quvvat manbalari"),
                ("🎧 Eshitish vositalari", "AirPods, Galaxy Buds va boshqalar"),
                ("📀 Disklar", "SSD, HDD va USB flash memory"),
                ("🖱 Kompyuter aksessuarlari", "Sichqoncha, klaviatura va boshqalar"),
                ("📞 Uy telefonlari", "Simsiz va simli telefonlar"),
                ("💡 Aqlli uy", "Aqlli uy qurilmalari"),
                ("🚗 Avto aksessuarlar", "Avtomobil uchun qurilmalar"),
                ("🏋 Fitness", "Sport va fitness jihozlari"),
                ("📚 Kitoblar", "Elektron kitoblar va aksessuarlar")
            ]
            for cat in categories:
                self.cursor.execute('''
                    INSERT INTO categories (name, description)
                    VALUES (?, ?)
                ''', cat)
            print(f"✅ {len(categories)} ta kategoriya qo'shildi")

        # Mahsulotlar
        self.cursor.execute("SELECT COUNT(*) FROM products")
        if self.cursor.fetchone()[0] == 0:
            products = [
                # Telefonlar (category_id: 1)
                (1, "iPhone 16 Pro Max", "A18 Pro chip, 1TB, Titan korpus", 1999.99, 10),
                (1, "iPhone 16 Pro", "A18 Pro chip, 512GB", 1499.99, 15),
                (1, "iPhone 15 Pro Max", "A17 Pro chip, 512GB", 1399.99, 12),
                (1, "iPhone 15 Pro", "A17 Pro chip, 256GB", 1199.99, 18),
                (1, "iPhone 15 Plus", "A16 chip, 256GB", 999.99, 20),
                (1, "iPhone 15", "A16 chip, 128GB", 899.99, 25),
                (1, "Samsung Galaxy S25 Ultra", "Snapdragon 8 Gen 4, 1TB", 1799.99, 8),
                (1, "Samsung Galaxy S25+", "Snapdragon 8 Gen 4, 512GB", 1299.99, 12),
                (1, "Samsung Galaxy S25", "Snapdragon 8 Gen 4, 256GB", 999.99, 15),
                (1, "Samsung Galaxy Z Fold 6", "7.6'' Dynamic AMOLED, 512GB", 1899.99, 5),
                (1, "Samsung Galaxy Z Flip 6", "6.7'' Foldable, 256GB", 1099.99, 7),
                (1, "Google Pixel 9 Pro", "Tensor G4, 512GB", 1099.99, 10),
                (1, "Google Pixel 9", "Tensor G4, 256GB", 799.99, 15),
                (1, "Xiaomi 14 Ultra", "Leica kamera, 512GB", 899.99, 12),
                (1, "Xiaomi 14 Pro", "Snapdragon 8 Gen 3, 256GB", 699.99, 18),
                (1, "OnePlus 12", "Snapdragon 8 Gen 3, 256GB", 749.99, 14),
                (1, "Nothing Phone (3)", "Glyph Interface, 256GB", 599.99, 10),
                (1, "Sony Xperia 1 VI", "4K OLED, 512GB", 1199.99, 6),
                
                # Noutbuklar (category_id: 2)
                (2, "MacBook Pro 16 M3 Max", "M3 Max chip, 48GB RAM, 1TB SSD", 3499.99, 5),
                (2, "MacBook Pro 14 M3 Pro", "M3 Pro chip, 18GB RAM, 512GB", 1999.99, 8),
                (2, "MacBook Air 15 M3", "M3 chip, 16GB RAM, 512GB", 1499.99, 12),
                (2, "MacBook Air 13 M3", "M3 chip, 8GB RAM, 256GB", 1099.99, 15),
                (2, "ASUS ROG Strix G18", "Core i9, RTX 4090, 32GB RAM", 2999.99, 4),
                (2, "ASUS ROG Zephyrus G16", "Core i7, RTX 4060, 16GB RAM", 1999.99, 6),
                (2, "ASUS TUF Gaming F15", "Core i5, RTX 3050, 8GB RAM", 899.99, 10),
                (2, "Lenovo Legion 7 Pro", "Ryzen 9, RTX 4080, 32GB RAM", 2799.99, 5),
                (2, "Lenovo Legion 5 Pro", "Ryzen 7, RTX 4060, 16GB RAM", 1499.99, 8),
                (2, "HP Victus 16", "Core i5, RTX 3050, 8GB RAM", 799.99, 12),
                (2, "HP Omen 17", "Core i7, RTX 3070, 16GB RAM", 1599.99, 7),
                (2, "Dell XPS 15", "Core i7, RTX 3050, 16GB RAM", 1799.99, 6),
                (2, "Dell XPS 13", "Core i5, Intel Iris, 8GB RAM", 999.99, 9),
                (2, "MSI Stealth 16", "Core i9, RTX 4080, 32GB RAM", 2899.99, 4),
                (2, "MSI GF63 Thin", "Core i5, GTX 1650, 8GB RAM", 699.99, 11),
                (2, "Acer Predator Helios 16", "Core i7, RTX 4070, 16GB RAM", 1899.99, 5),
                (2, "Acer Swift Go 14", "Core i5, Intel Iris, 8GB RAM", 649.99, 14),
                
                # Aksessuarlar (category_id: 3)
                (3, "Apple AirPods Pro (2nd gen)", "Active Noise Cancellation, MagSafe", 249.99, 30),
                (3, "Apple AirPods Max", "Spatial Audio, Active Noise Cancellation", 549.99, 8),
                (3, "Apple AirPods (3rd gen)", "Spatial Audio, Lightning Case", 169.99, 25),
                (3, "Samsung Galaxy Buds3 Pro", "AI-based sound, 24-bit audio", 229.99, 20),
                (3, "Samsung Galaxy Buds3", "12mm driver, 360 Audio", 149.99, 22),
                (3, "Sony WH-1000XM5", "Industry-leading noise cancellation", 399.99, 12),
                (3, "Sony WF-1000XM5", "Wireless earbuds, noise cancellation", 299.99, 15),
                (3, "JBL Charge 5", "Portable Bluetooth speaker", 179.99, 18),
                (3, "JBL Flip 6", "Portable speaker, IP67", 129.99, 20),
                (3, "Logitech MX Master 3S", "Wireless mouse, 8K DPI", 99.99, 25),
                (3, "Logitech MX Keys", "Wireless keyboard", 119.99, 22),
                (3, "Razer DeathAdder V3", "Gaming mouse, 30K DPI", 69.99, 30),
                (3, "Razer BlackWidow V4", "Mechanical gaming keyboard", 189.99, 15),
                
                # Smart soatlar (category_id: 4)
                (4, "Apple Watch Ultra 2", "49mm Titanium, GPS+Cellular", 799.99, 8),
                (4, "Apple Watch Series 10", "46mm Aluminum, GPS", 429.99, 12),
                (4, "Apple Watch SE (2nd gen)", "40mm GPS", 249.99, 15),
                (4, "Samsung Galaxy Watch7 Ultra", "Titanium, LTE", 649.99, 6),
                (4, "Samsung Galaxy Watch7", "44mm Bluetooth", 299.99, 10),
                (4, "Samsung Galaxy Watch7 Classic", "47mm with rotating bezel", 399.99, 8),
                (4, "Garmin Fenix 8", "Sapphire, AMOLED, 51mm", 999.99, 4),
                (4, "Garmin Forerunner 965", "Music, GPS running watch", 599.99, 7),
                (4, "Huawei Watch GT 5 Pro", "Titanium body, 14-day battery", 349.99, 9),
                (4, "Xiaomi Watch S3", "1.43'' AMOLED, 15-day battery", 129.99, 18),
                (4, "Amazfit T-Rex 3", "Ultra-rugged smartwatch", 199.99, 12),
                
                # Kameralar (category_id: 5)
                (5, "Sony A7 IV", "Full-frame mirrorless, 33MP", 2499.99, 5),
                (5, "Sony A6700", "APS-C mirrorless, 26MP", 1499.99, 7),
                (5, "Sony ZV-E10", "Vlogging camera", 699.99, 10),
                (5, "Canon EOS R6 Mark II", "Full-frame mirrorless, 24MP", 2299.99, 4),
                (5, "Canon EOS R8", "Full-frame mirrorless, 24MP", 1499.99, 6),
                (5, "Canon EOS R50", "APS-C mirrorless, 24MP", 649.99, 9),
                (5, "Nikon Z8", "Full-frame mirrorless, 45.7MP", 3499.99, 3),
                (5, "Nikon Z6 III", "Full-frame mirrorless, 24.5MP", 1999.99, 5),
                (5, "Fujifilm X-T5", "APS-C mirrorless, 40MP", 1699.99, 6),
                (5, "Fujifilm X100VI", "Fixed lens compact", 1599.99, 8),
                (5, "GoPro HERO12 Black", "Action camera, 5.3K", 399.99, 15),
                (5, "DJI Osmo Action 4", "Action camera, 4K", 329.99, 12),
                (5, "Insta360 X3", "360° action camera", 429.99, 8),
                
                # Planshetlar (category_id: 11)
                (11, "iPad Pro 13 M4", "M4 chip, 1TB, Nano-texture", 1899.99, 6),
                (11, "iPad Pro 11 M4", "M4 chip, 512GB", 1199.99, 8),
                (11, "iPad Air 13 M2", "M2 chip, 256GB", 799.99, 10),
                (11, "iPad Air 11 M2", "M2 chip, 128GB", 599.99, 12),
                (11, "iPad 10th gen", "A14 chip, 64GB", 349.99, 15),
                (11, "iPad mini 7", "A17 Pro chip, 128GB", 499.99, 9),
                (11, "Samsung Galaxy Tab S10 Ultra", "14.6'' Dynamic AMOLED", 1199.99, 7),
                (11, "Samsung Galaxy Tab S10+", "12.4'' AMOLED", 899.99, 8),
                (11, "Samsung Galaxy Tab S9 FE", "10.9'' LCD", 449.99, 12),
                (11, "Xiaomi Pad 6", "11'' 144Hz display", 329.99, 14),
                (11, "Xiaomi Pad 6 Pro", "11'' 144Hz, Snapdragon 8+", 429.99, 10),
                (11, "Lenovo Tab P12", "12.7'' 3K display", 399.99, 8),
                
                # Televizorlar (category_id: 7)
                (7, "Samsung QN900D 85''", "8K Neo QLED, 85 inch", 14999.99, 2),
                (7, "Samsung S95D 77''", "4K OLED, 77 inch", 4999.99, 3),
                (7, "LG G4 77''", "OLED evo, 77 inch", 4499.99, 3),
                (7, "LG C4 65''", "OLED, 65 inch", 1999.99, 5),
                (7, "Sony A95L 65''", "QD-OLED, 65 inch", 3299.99, 4),
                (7, "Sony X90L 75''", "Full Array LED, 75 inch", 1799.99, 6),
                (7, "TCL QM8 85''", "Mini-LED, 85 inch", 2299.99, 4),
                (7, "Hisense U8N 65''", "Mini-LED, 65 inch", 999.99, 7),
                
                # Powerbank (category_id: 12)
                (12, "Anker Prime 27650mAh", "250W, 2 USB-C, 1 USB-A", 129.99, 20),
                (12, "Anker Nano 10000mAh", "Built-in USB-C", 39.99, 30),
                (12, "Anker 737 24000mAh", "140W power bank", 99.99, 18),
                (12, "Baseus 65W 20000mAh", "2 USB-C, 1 USB-A", 49.99, 25),
                (12, "Xiaomi 50W 20000mAh", "Fast charging", 44.99, 22),
                (12, "Samsung 25W 10000mAh", "Wireless power bank", 39.99, 20),
                (12, "Belkin BoostCharge 20000mAh", "2 devices", 59.99, 15),
                
                # SSD va disklar (category_id: 14)
                (14, "Samsung T9 4TB", "Portable SSD, 2000MB/s", 399.99, 10),
                (14, "Samsung T7 Shield 2TB", "Rugged portable SSD", 149.99, 15),
                (14, "SanDisk Extreme Pro 2TB", "Portable SSD, 2000MB/s", 179.99, 12),
                (14, "WD Black SN850X 2TB", "NVMe SSD", 149.99, 18),
                (14, "Samsung 990 Pro 2TB", "NVMe SSD, PCIe 4.0", 169.99, 14),
                (14, "Crucial MX500 1TB", "2.5'' SATA SSD", 84.99, 20),
                (14, "SanDisk Ultra Fit 256GB", "USB 3.2 flash drive", 29.99, 30),
                (14, "Samsung BAR Plus 128GB", "USB 3.1 flash drive", 19.99, 35),
                
                # Kompyuter aksessuarlari (category_id: 15)
                (15, "Logitech G Pro X Superlight 2", "Gaming mouse, 32K DPI", 159.99, 12),
                (15, "Logitech G502 X Plus", "Wireless gaming mouse", 139.99, 15),
                (15, "Razer Viper V3 Pro", "Wireless gaming mouse", 159.99, 10),
                (15, "Keychron Q1 Pro", "Mechanical keyboard", 199.99, 8),
                (15, "Keychron V1", "Mechanical keyboard", 79.99, 14),
                (15, "Logitech MX Mechanical", "Wireless keyboard", 169.99, 11),
                (15, "Dell U3223QE", "32'' 4K monitor", 899.99, 6),
                (15, "LG 27GP950", "27'' 4K gaming monitor", 699.99, 7),
                (15, "Samsung Odyssey G9", "49'' curved gaming monitor", 1299.99, 4),
                
                # Aqlli uy (category_id: 17)
                (17, "Amazon Echo Dot 5th gen", "Smart speaker with clock", 49.99, 25),
                (17, "Amazon Echo Show 15", "Smart display", 249.99, 8),
                (17, "Google Nest Hub 2nd gen", "Smart display", 99.99, 12),
                (17, "Google Nest Audio", "Smart speaker", 89.99, 15),
                (17, "Apple HomePod 2", "Smart speaker", 299.99, 7),
                (17, "Philips Hue Starter Kit", "4 bulbs + bridge", 199.99, 10),
                (17, "TP-Link Kasa Smart Plug", "Wi-Fi smart plug", 24.99, 30),
                (17, "Ring Video Doorbell 4", "Smart doorbell", 199.99, 8),
                (17, "Arlo Pro 5", "Wireless security camera", 249.99, 6),
                (17, "Ecobee Smart Thermostat", "Smart thermostat", 199.99, 5),
                
                # Fitness (category_id: 19)
                (19, "Peloton Bike+", "Smart exercise bike", 1995.99, 2),
                (19, "Peloton Guide", "Strength training device", 295.99, 4),
                (19, "NordicTrack Commercial 2450", "Treadmill", 2999.99, 2),
                (19, "Bowflex SelectTech 552", "Adjustable dumbbells", 399.99, 8),
                (19, "TRX HOME2 System", "Suspension trainer", 199.99, 12),
                (19, "Fitbit Sense 2", "Advanced health smartwatch", 299.99, 10),
                (19, "Fitbit Charge 6", "Fitness tracker", 159.99, 15),
                (19, "Garmin Venu 3", "Fitness smartwatch", 449.99, 7),
                (19, "Withings Body Scan", "Smart scale", 199.99, 9),
                
                # O'yinlar (category_id: 9)
                (9, "PlayStation 5 Pro", "2TB SSD, DualSense", 699.99, 5),
                (9, "PlayStation 5 Slim", "1TB SSD, Disc", 499.99, 8),
                (9, "Xbox Series X", "1TB SSD, 4K gaming", 499.99, 7),
                (9, "Xbox Series S", "512GB SSD", 299.99, 10),
                (9, "Nintendo Switch OLED", "64GB, White", 349.99, 12),
                (9, "Nintendo Switch Lite", "Handheld only", 199.99, 15),
                (9, "Steam Deck OLED", "1TB, 90Hz OLED", 649.99, 6),
                (9, "ASUS ROG Ally X", "Windows handheld", 799.99, 5),
                (9, "Meta Quest 3", "128GB VR headset", 499.99, 8),
                (9, "PlayStation VR2", "VR headset for PS5", 549.99, 4)
            ]
            
            for prod in products:
                self.cursor.execute('''
                    INSERT INTO products (category_id, name, description, price, stock)
                    VALUES (?, ?, ?, ?, ?)
                ''', prod)
            
            print(f"✅ {len(products)} ta mahsulot qo'shildi")
        
        self.conn.commit()
    
    def add_user(self, user_id: int, username: str, full_name: str):
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        is_admin = 1 if user_id in ADMIN_IDS else 0
        
        self.cursor.execute('''
            INSERT OR IGNORE INTO users (user_id, username, full_name, registered_date, is_admin)
            VALUES (?, ?, ?, ?, ?)
        ''', (user_id, username, full_name, now, is_admin))
        self.conn.commit()
    
    def get_user(self, user_id: int) -> Optional[Dict]:
        self.cursor.execute('SELECT * FROM users WHERE user_id = ?', (user_id,))
        row = self.cursor.fetchone()
        return dict(row) if row else None
    
    def update_user_contact(self, user_id: int, phone: str, address: str = ""):
        self.cursor.execute('''
            UPDATE users SET phone = ?, address = ? WHERE user_id = ?
        ''', (phone, address, user_id))
        self.conn.commit()
    
    def get_categories(self) -> List[Dict]:
        self.cursor.execute('SELECT * FROM categories ORDER BY name')
        return [dict(row) for row in self.cursor.fetchall()]
    
    def get_products(self, category_id: int = None) -> List[Dict]:
        if category_id:
            self.cursor.execute('SELECT * FROM products WHERE category_id = ? AND stock > 0', (category_id,))
        else:
            self.cursor.execute('SELECT * FROM products WHERE stock > 0')
        return [dict(row) for row in self.cursor.fetchall()]
    
    def get_product(self, product_id: int) -> Optional[Dict]:
        self.cursor.execute('SELECT * FROM products WHERE id = ?', (product_id,))
        row = self.cursor.fetchone()
        return dict(row) if row else None
    
    def add_to_cart(self, user_id: int, product_id: int, quantity: int = 1) -> bool:
        product = self.get_product(product_id)
        if not product or product['stock'] < quantity:
            return False
        
        self.cursor.execute('''
            INSERT INTO cart (user_id, product_id, quantity)
            VALUES (?, ?, ?)
            ON CONFLICT(user_id, product_id) DO UPDATE SET
            quantity = quantity + ?
        ''', (user_id, product_id, quantity, quantity))
        self.conn.commit()
        return True
    
    def get_cart(self, user_id: int) -> List[Dict]:
        self.cursor.execute('''
            SELECT c.*, p.name, p.price
            FROM cart c
            JOIN products p ON c.product_id = p.id
            WHERE c.user_id = ?
        ''', (user_id,))
        return [dict(row) for row in self.cursor.fetchall()]
    
    def get_cart_total(self, user_id: int) -> Dict:
        items = self.get_cart(user_id)
        total = sum(item['price'] * item['quantity'] for item in items)
        return {
            'items': items,
            'total': total,
            'items_count': len(items)
        }
    
    def clear_cart(self, user_id: int):
        self.cursor.execute('DELETE FROM cart WHERE user_id = ?', (user_id,))
        self.conn.commit()
    
    def generate_order_number(self) -> str:
        date = datetime.now().strftime("%y%m%d")
        random_part = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
        return f"ORD-{date}-{random_part}"
    
    def create_order(self, user_id: int, payment_method: str, address: str, phone: str) -> Optional[Dict]:
        cart = self.get_cart_total(user_id)
        if cart['items_count'] == 0:
            return None
        
        order_number = self.generate_order_number()
        products_data = []
        
        for item in cart['items']:
            products_data.append({
                'name': item['name'],
                'quantity': item['quantity'],
                'price': item['price']
            })
            
            # Stockni kamaytirish
            self.cursor.execute('''
                UPDATE products SET stock = stock - ?, sold_count = sold_count + ?
                WHERE id = ?
            ''', (item['quantity'], item['quantity'], item['product_id']))
        
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        self.cursor.execute('''
            INSERT INTO orders 
            (order_number, user_id, products, total_price, payment_method, delivery_address, phone, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (order_number, user_id, json.dumps(products_data), cart['total'],
              payment_method, address, phone, now))
        
        order_id = self.cursor.lastrowid
        self.clear_cart(user_id)
        self.conn.commit()
        
        return self.get_order(order_id)
    
    def get_order(self, order_id: int) -> Optional[Dict]:
        self.cursor.execute('SELECT * FROM orders WHERE id = ?', (order_id,))
        row = self.cursor.fetchone()
        if row:
            order = dict(row)
            order['products'] = json.loads(order['products'])
            return order
        return None
    
    def get_user_orders(self, user_id: int, limit: int = 10) -> List[Dict]:
        self.cursor.execute('''
            SELECT * FROM orders 
            WHERE user_id = ? 
            ORDER BY created_at DESC 
            LIMIT ?
        ''', (user_id, limit))
        orders = []
        for row in self.cursor.fetchall():
            order = dict(row)
            order['products'] = json.loads(order['products'])
            orders.append(order)
        return orders
    
    def get_all_orders(self, limit: int = 20) -> List[Dict]:
        self.cursor.execute('''
            SELECT o.*, u.full_name, u.username 
            FROM orders o
            JOIN users u ON o.user_id = u.user_id
            ORDER BY o.created_at DESC
            LIMIT ?
        ''', (limit,))
        orders = []
        for row in self.cursor.fetchall():
            order = dict(row)
            order['products'] = json.loads(order['products'])
            orders.append(order)
        return orders
    
    def add_category(self, name: str, description: str) -> bool:
        try:
            self.cursor.execute('''
                INSERT INTO categories (name, description)
                VALUES (?, ?)
            ''', (name, description))
            self.conn.commit()
            return True
        except:
            return False
    
    def add_product(self, category_id: int, name: str, description: str, price: float, stock: int) -> int:
        self.cursor.execute('''
            INSERT INTO products (category_id, name, description, price, stock)
            VALUES (?, ?, ?, ?, ?)
        ''', (category_id, name, description, price, stock))
        self.conn.commit()
        return self.cursor.lastrowid

db = Database()

# ============================================
# 5. HOLATLAR
# ============================================

class OrderState(StatesGroup):
    waiting_for_phone = State()
    waiting_for_address = State()
    waiting_for_payment = State()

class AdminState(StatesGroup):
    waiting_for_category_name = State()
    waiting_for_category_desc = State()
    waiting_for_product_category = State()
    waiting_for_product_name = State()
    waiting_for_product_desc = State()
    waiting_for_product_price = State()
    waiting_for_product_stock = State()

# ============================================
# 6. KLAVIATURALAR
# ============================================

def main_keyboard(user_id: int) -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    builder.row(
        KeyboardButton(text="🛍 Katalog"),
        KeyboardButton(text="🛒 Savat")
    )
    builder.row(
        KeyboardButton(text="📦 Buyurtmalarim"),
        KeyboardButton(text="👤 Profil")
    )
    builder.row(
        KeyboardButton(text="ℹ️ Yordam"),
        KeyboardButton(text="📞 Aloqa")
    )
    
    user = db.get_user(user_id)
    if user and user['is_admin'] == 1:
        builder.row(KeyboardButton(text="👑 Admin panel"))
    
    return builder.as_markup(resize_keyboard=True)

def admin_keyboard() -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    builder.row(
        KeyboardButton(text="📁 Kategoriyalar"),
        KeyboardButton(text="📦 Mahsulotlar")
    )
    builder.row(
        KeyboardButton(text="➕ Kategoriya qo'shish"),
        KeyboardButton(text="➕ Mahsulot qo'shish")
    )
    builder.row(
        KeyboardButton(text="📋 Buyurtmalar"),
        KeyboardButton(text="📊 Statistika")
    )
    builder.row(
        KeyboardButton(text="🔙 Asosiy menyu")
    )
    return builder.as_markup(resize_keyboard=True)

def back_keyboard() -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    builder.add(KeyboardButton(text="🔙 Orqaga"))
    return builder.as_markup(resize_keyboard=True)

def cancel_keyboard() -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    builder.add(KeyboardButton(text="❌ Bekor qilish"))
    return builder.as_markup(resize_keyboard=True)

# ============================================
# 7. INLINE KLAVIATURALAR
# ============================================

def categories_keyboard(categories: List[Dict]) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for cat in categories:
        builder.row(InlineKeyboardButton(
            text=cat['name'],
            callback_data=f"cat_{cat['id']}"
        ))
    builder.row(InlineKeyboardButton(
        text="🏠 Bosh menyu", 
        callback_data="main_menu"
    ))
    return builder.as_markup()

def products_keyboard(products: List[Dict], category_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for prod in products:
        text = f"{prod['name']} - {prod['price']:,.0f} so'm"
        if prod['stock'] <= 5:
            text += f" ({prod['stock']} dona)"
        builder.row(InlineKeyboardButton(
            text=text,
            callback_data=f"prod_{prod['id']}"
        ))
    builder.row(
        InlineKeyboardButton(text="🔙 Kategoriyalar", callback_data="back_to_cats"),
        InlineKeyboardButton(text="🏠 Bosh menyu", callback_data="main_menu")
    )
    return builder.as_markup()

def product_actions_keyboard(product_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="➖", callback_data=f"qty_minus_{product_id}"),
        InlineKeyboardButton(text="1", callback_data="noop"),
        InlineKeyboardButton(text="➕", callback_data=f"qty_plus_{product_id}")
    )
    builder.row(
        InlineKeyboardButton(text="✅ Savatga qo'shish", callback_data=f"add_{product_id}"),
        InlineKeyboardButton(text="🔙 Orqaga", callback_data=f"cat_back_{product_id}")
    )
    return builder.as_markup()

def cart_keyboard(cart_total: Dict) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="✅ Buyurtma berish", callback_data="checkout"),
        InlineKeyboardButton(text="🗑 Tozalash", callback_data="clear_cart")
    )
    builder.row(
        InlineKeyboardButton(text="🔙 Katalog", callback_data="back_to_cats"),
        InlineKeyboardButton(text="🏠 Bosh menyu", callback_data="main_menu")
    )
    return builder.as_markup()

def payment_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="💳 Click", callback_data="pay_click"),
        InlineKeyboardButton(text="💳 Payme", callback_data="pay_payme")
    )
    builder.row(
        InlineKeyboardButton(text="💵 Naqd", callback_data="pay_cash"),
        InlineKeyboardButton(text="🔙 Orqaga", callback_data="back_to_cart")
    )
    return builder.as_markup()

# ============================================
# 8. START HANDLER
# ============================================

@dp.message(Command("start"))
async def cmd_start(message: Message):
    user_id = message.from_user.id
    username = message.from_user.username or "NoUsername"
    full_name = message.from_user.full_name
    
    db.add_user(user_id, username, full_name)
    
    welcome_text = """
╔══════════════════════════════════╗
║    🛍 PRO MAX SHOP BOT v2.0      ║
║      Professional magazin         ║
╚══════════════════════════════════╝

🌟 *Xush kelibsiz!*

👇 Quyidagi tugmalardan foydalaning
    """
    
    await message.answer(
        welcome_text,
        parse_mode="Markdown",
        reply_markup=main_keyboard(user_id)
    )
    
    print(f"👤 Yangi foydalanuvchi: {full_name} (@{username})")

# ============================================
# 9. KATALOG HANDLERLARI
# ============================================

@dp.message(F.text == "🛍 Katalog")
async def show_catalog(message: Message):
    categories = db.get_categories()
    
    if not categories:
        await message.answer("Hozircha kategoriyalar mavjud emas.")
        return
    
    await message.answer(
        "📁 *Kategoriyalar*",
        parse_mode="Markdown",
        reply_markup=categories_keyboard(categories)
    )

@dp.callback_query(F.data.startswith("cat_") & ~F.data.startswith("cat_back_"))
async def process_category(callback: CallbackQuery):
    category_id = int(callback.data.split("_")[1])
    products = db.get_products(category_id=category_id)
    
    if not products:
        await callback.answer("Bu kategoriyada mahsulot yo'q")
        return
    
    await callback.message.edit_text(
        "📦 *Mahsulotlar*",
        parse_mode="Markdown",
        reply_markup=products_keyboard(products, category_id)
    )
    await callback.answer()

@dp.callback_query(F.data.startswith("prod_"))
async def show_product(callback: CallbackQuery):
    product_id = int(callback.data.split("_")[1])
    product = db.get_product(product_id)
    
    if not product:
        await callback.answer("Mahsulot topilmadi!")
        return
    
    text = f"""
📦 *{product['name']}*

{product['description']}

💰 *Narxi:* {product['price']:,.0f} so'm
📦 Soni: {product['stock']} dona
    """
    
    await callback.message.edit_text(
        text,
        parse_mode="Markdown",
        reply_markup=product_actions_keyboard(product_id)
    )
    await callback.answer()

@dp.callback_query(F.data.startswith("cat_back_"))
async def back_to_category_from_product(callback: CallbackQuery):
    product_id = int(callback.data.split("_")[2])
    product = db.get_product(product_id)
    if product:
        await process_category(
            CallbackQuery(
                id=callback.id,
                from_user=callback.from_user,
                message=callback.message,
                data=f"cat_{product['category_id']}"
            )
        )
    await callback.answer()

# ============================================
# 10. MIQDOR HANDLERLARI
# ============================================

@dp.callback_query(F.data.startswith("qty_plus_"))
async def quantity_plus(callback: CallbackQuery):
    product_id = int(callback.data.split("_")[2])
    
    text = callback.message.text
    match = re.search(r'Soni: (\d+)', text)
    
    if match:
        current = int(match.group(1))
        product = db.get_product(product_id)
        
        if current < product['stock']:
            new_text = text.replace(f"Soni: {current}", f"Soni: {current + 1}")
            
            builder = InlineKeyboardBuilder()
            builder.row(
                InlineKeyboardButton(text="➖", callback_data=f"qty_minus_{product_id}"),
                InlineKeyboardButton(text=str(current + 1), callback_data="noop"),
                InlineKeyboardButton(text="➕", callback_data=f"qty_plus_{product_id}")
            )
            builder.row(
                InlineKeyboardButton(text="✅ Savatga qo'shish", callback_data=f"add_{product_id}"),
                InlineKeyboardButton(text="🔙 Orqaga", callback_data=f"cat_back_{product_id}")
            )
            
            await callback.message.edit_text(
                new_text,
                parse_mode="Markdown",
                reply_markup=builder.as_markup()
            )
    
    await callback.answer()

@dp.callback_query(F.data.startswith("qty_minus_"))
async def quantity_minus(callback: CallbackQuery):
    product_id = int(callback.data.split("_")[2])
    
    text = callback.message.text
    match = re.search(r'Soni: (\d+)', text)
    
    if match:
        current = int(match.group(1))
        if current > 1:
            new_text = text.replace(f"Soni: {current}", f"Soni: {current - 1}")
            
            builder = InlineKeyboardBuilder()
            builder.row(
                InlineKeyboardButton(text="➖", callback_data=f"qty_minus_{product_id}"),
                InlineKeyboardButton(text=str(current - 1), callback_data="noop"),
                InlineKeyboardButton(text="➕", callback_data=f"qty_plus_{product_id}")
            )
            builder.row(
                InlineKeyboardButton(text="✅ Savatga qo'shish", callback_data=f"add_{product_id}"),
                InlineKeyboardButton(text="🔙 Orqaga", callback_data=f"cat_back_{product_id}")
            )
            
            await callback.message.edit_text(
                new_text,
                parse_mode="Markdown",
                reply_markup=builder.as_markup()
            )
    
    await callback.answer()

# ============================================
# 11. SAVAT HANDLERLARI
# ============================================

@dp.callback_query(F.data.startswith("add_"))
async def add_to_cart(callback: CallbackQuery):
    product_id = int(callback.data.split("_")[1])
    user_id = callback.from_user.id
    
    text = callback.message.text
    match = re.search(r'Soni: (\d+)', text)
    quantity = int(match.group(1)) if match else 1
    
    if db.add_to_cart(user_id, product_id, quantity):
        await callback.answer(f"✅ {quantity} dona savatga qo'shildi!")
        print(f"🛒 Savatga qo'shildi: User {user_id} - Product {product_id} x{quantity}")
    else:
        await callback.answer("❌ Yetarli mahsulot yo'q!", show_alert=True)

@dp.message(F.text == "🛒 Savat")
@dp.callback_query(F.data == "show_cart")
async def show_cart(update: Message | CallbackQuery):
    user_id = update.from_user.id
    cart = db.get_cart_total(user_id)
    
    if cart['items_count'] == 0:
        text = "🛒 Savatingiz bo'sh"
        if isinstance(update, CallbackQuery):
            await update.message.edit_text(text)
            await update.answer()
        else:
            await update.answer(text)
        return
    
    text = "🛒 *Savatdagi mahsulotlar:*\n\n"
    
    for item in cart['items']:
        total = item['price'] * item['quantity']
        text += f"• {item['name']}\n"
        text += f"  {item['quantity']} x {item['price']:,.0f} so'm = {total:,.0f} so'm\n\n"
    
    text += f"💰 *Jami: {cart['total']:,.0f} so'm*"
    
    if isinstance(update, CallbackQuery):
        await update.message.edit_text(text, parse_mode="Markdown")
        await update.message.edit_reply_markup(
            reply_markup=cart_keyboard(cart)
        )
        await update.answer()
    else:
        await update.answer(
            text,
            parse_mode="Markdown",
            reply_markup=cart_keyboard(cart)
        )

@dp.callback_query(F.data == "clear_cart")
async def clear_cart(callback: CallbackQuery):
    db.clear_cart(callback.from_user.id)
    await callback.message.edit_text("🗑 Savat tozalandi!")
    await callback.answer()

# ============================================
# 12. BUYURTMA HANDLERLARI
# ============================================

@dp.callback_query(F.data == "checkout")
async def checkout_start(callback: CallbackQuery, state: FSMContext):
    user = db.get_user(callback.from_user.id)
    
    if user and user['phone']:
        await callback.message.answer(
            "📍 Yetkazib berish manzilini kiriting:",
            reply_markup=back_keyboard()
        )
        await state.set_state(OrderState.waiting_for_address)
    else:
        await callback.message.answer(
            "📞 Telefon raqamingizni kiriting:",
            reply_markup=back_keyboard()
        )
        await state.set_state(OrderState.waiting_for_phone)
    
    await callback.answer()

@dp.message(OrderState.waiting_for_phone)
async def process_phone(message: Message, state: FSMContext):
    if message.text == "🔙 Orqaga":
        await state.clear()
        await message.answer(
            "Bosh menyu",
            reply_markup=main_keyboard(message.from_user.id)
        )
        return
    
    await state.update_data(phone=message.text)
    await message.answer(
        "📍 Yetkazib berish manzilini kiriting:",
        reply_markup=back_keyboard()
    )
    await state.set_state(OrderState.waiting_for_address)

@dp.message(OrderState.waiting_for_address)
async def process_address(message: Message, state: FSMContext):
    if message.text == "🔙 Orqaga":
        await state.clear()
        await message.answer(
            "Bosh menyu",
            reply_markup=main_keyboard(message.from_user.id)
        )
        return
    
    data = await state.get_data()
    phone = data.get('phone')
    
    if not phone:
        user = db.get_user(message.from_user.id)
        phone = user['phone'] if user else "Noma'lum"
    
    await state.update_data(address=message.text)
    
    await message.answer(
        "💳 To'lov turini tanlang:",
        reply_markup=payment_keyboard()
    )
    await state.set_state(OrderState.waiting_for_payment)

@dp.callback_query(OrderState.waiting_for_payment)
async def process_payment(callback: CallbackQuery, state: FSMContext):
    payment_method = callback.data.split("_")[1]
    data = await state.get_data()
    
    order = db.create_order(
        user_id=callback.from_user.id,
        payment_method=payment_method,
        address=data['address'],
        phone=data['phone']
    )
    
    if order:
        await callback.message.answer(
            f"""
✅ *Buyurtmangiz qabul qilindi!*

📋 *Ma'lumotlar:*
• Buyurtma raqami: `{order['order_number']}`
• Jami summa: {order['total_price']:,.0f} so'm
• To'lov turi: {payment_method.upper()}

⏳ Holat: Yangi buyurtma
📞 Tez orada admin bog'lanadi
            """,
            parse_mode="Markdown",
            reply_markup=main_keyboard(callback.from_user.id)
        )
        
        # Adminlarga xabar
        for admin_id in ADMIN_IDS:
            try:
                await bot.send_message(
                    admin_id,
                    f"🆕 *Yangi buyurtma!*\n\n"
                    f"📦 #{order['order_number']}\n"
                    f"👤 Foydalanuvchi: {callback.from_user.full_name}\n"
                    f"💰 Summa: {order['total_price']:,.0f} so'm",
                    parse_mode="Markdown"
                )
            except:
                pass
        
        print(f"📦 Yangi buyurtma: {order['order_number']} - {order['total_price']:,.0f} so'm")
    else:
        await callback.message.answer(
            "❌ Xatolik yuz berdi!",
            reply_markup=main_keyboard(callback.from_user.id)
        )
    
    await state.clear()
    await callback.answer()

# ============================================
# 13. BUYURTMALARIM HANDLERI
# ============================================

@dp.message(F.text == "📦 Buyurtmalarim")
async def show_my_orders(message: Message):
    orders = db.get_user_orders(message.from_user.id)
    
    if not orders:
        await message.answer("Siz hali buyurtma bermagansiz.")
        return
    
    text = "📦 *Buyurtmalaringiz:*\n\n"
    
    status_emoji = {
        'new': '🆕',
        'processing': '⚙️',
        'delivered': '✅',
        'cancelled': '❌'
    }
    
    for order in orders[:5]:
        status = status_emoji.get(order['order_status'], '❓')
        text += f"{status} *{order['order_number']}*\n"
        text += f"💰 {order['total_price']:,.0f} so'm\n"
        text += f"📅 {order['created_at'][:10]}\n\n"
    
    await message.answer(text, parse_mode="Markdown")

# ============================================
# 14. PROFIL HANDLERI
# ============================================

@dp.message(F.text == "👤 Profil")
async def show_profile(message: Message):
    user = db.get_user(message.from_user.id)
    
    if not user:
        await message.answer("Profil topilmadi!")
        return
    
    text = f"""
👤 *Profil ma'lumotlari*

🆔 ID: {user['user_id']}
📝 Ism: {user['full_name']}
📞 Telefon: {user['phone'] or '❌ Kiritilmagan'}
📍 Manzil: {user['address'] or '❌ Kiritilmagan'}
📅 Ro'yxatdan o'tgan: {user['registered_date'][:10]}
    """
    
    await message.answer(text, parse_mode="Markdown")

# ============================================
# 15. ADMIN PANEL HANDLERLARI
# ============================================

@dp.message(F.text == "👑 Admin panel")
async def admin_panel(message: Message):
    user = db.get_user(message.from_user.id)
    if not user or user['is_admin'] != 1:
        await message.answer("Bu buyruq faqat adminlar uchun!")
        return
    
    await message.answer(
        "👑 *Admin panel*",
        parse_mode="Markdown",
        reply_markup=admin_keyboard()
    )

@dp.message(F.text == "📁 Kategoriyalar")
async def admin_categories(message: Message):
    user = db.get_user(message.from_user.id)
    if not user or user['is_admin'] != 1:
        return
    
    categories = db.get_categories()
    
    if not categories:
        await message.answer("Kategoriyalar yo'q.")
        return
    
    text = "📁 *Kategoriyalar:*\n\n"
    for cat in categories:
        text += f"• {cat['name']}\n"
        text += f"  ID: {cat['id']}\n"
        text += f"  {cat['description']}\n\n"
    
    await message.answer(text, parse_mode="Markdown")

@dp.message(F.text == "📦 Mahsulotlar")
async def admin_products(message: Message):
    user = db.get_user(message.from_user.id)
    if not user or user['is_admin'] != 1:
        return
    
    products = db.get_products()
    
    if not products:
        await message.answer("Mahsulotlar yo'q.")
        return
    
    text = "📦 *Mahsulotlar:*\n\n"
    for prod in products[:10]:
        text += f"• {prod['name']}\n"
        text += f"  💰 {prod['price']:,.0f} so'm\n"
        text += f"  📦 {prod['stock']} dona\n\n"
    
    await message.answer(text, parse_mode="Markdown")

@dp.message(F.text == "📋 Buyurtmalar")
async def admin_orders(message: Message):
    user = db.get_user(message.from_user.id)
    if not user or user['is_admin'] != 1:
        return
    
    orders = db.get_all_orders()
    
    if not orders:
        await message.answer("Hozircha buyurtmalar yo'q.")
        return
    
    text = "📋 *Oxirgi buyurtmalar:*\n\n"
    
    for order in orders[:10]:
        text += f"• *{order['order_number']}*\n"
        text += f"  👤 {order['full_name']}\n"
        text += f"  💰 {order['total_price']:,.0f} so'm\n"
        text += f"  📊 {order['order_status']}\n\n"
    
    await message.answer(text, parse_mode="Markdown")

@dp.message(F.text == "📊 Statistika")
async def admin_statistics(message: Message):
    user = db.get_user(message.from_user.id)
    if not user or user['is_admin'] != 1:
        return
    
    # Oddiy statistika
    db.cursor.execute("SELECT COUNT(*) FROM users")
    users_count = db.cursor.fetchone()[0]
    
    db.cursor.execute("SELECT COUNT(*) FROM orders")
    orders_count = db.cursor.fetchone()[0]
    
    db.cursor.execute("SELECT SUM(total_price) FROM orders")
    total_revenue = db.cursor.fetchone()[0] or 0
    
    text = f"""
📊 *STATISTIKA*

👥 *Foydalanuvchilar:*
• Jami: {users_count}

📦 *Buyurtmalar:*
• Jami: {orders_count}
• Jami daromad: {total_revenue:,.0f} so'm
    """
    
    await message.answer(text, parse_mode="Markdown")

# ============================================
# 16. KATEGORIYA QO'SHISH
# ============================================

@dp.message(F.text == "➕ Kategoriya qo'shish")
async def add_category_start(message: Message, state: FSMContext):
    user = db.get_user(message.from_user.id)
    if not user or user['is_admin'] != 1:
        return
    
    await message.answer(
        "Kategoriya nomini kiriting:",
        reply_markup=cancel_keyboard()
    )
    await state.set_state(AdminState.waiting_for_category_name)

@dp.message(AdminState.waiting_for_category_name)
async def process_category_name(message: Message, state: FSMContext):
    if message.text == "❌ Bekor qilish":
        await state.clear()
        await message.answer("Bekor qilindi", reply_markup=admin_keyboard())
        return
    
    await state.update_data(name=message.text)
    await message.answer("Kategoriya tavsifini kiriting:")
    await state.set_state(AdminState.waiting_for_category_desc)

@dp.message(AdminState.waiting_for_category_desc)
async def process_category_desc(message: Message, state: FSMContext):
    if message.text == "❌ Bekor qilish":
        await state.clear()
        await message.answer("Bekor qilindi", reply_markup=admin_keyboard())
        return
    
    data = await state.get_data()
    
    if db.add_category(data['name'], message.text):
        await message.answer(
            f"✅ Kategoriya qo'shildi: {data['name']}",
            reply_markup=admin_keyboard()
        )
        print(f"📁 Yangi kategoriya: {data['name']}")
    else:
        await message.answer(
            "❌ Bunday kategoriya allaqachon mavjud!",
            reply_markup=admin_keyboard()
        )
    
    await state.clear()

# ============================================
# 17. MAHSULOT QO'SHISH
# ============================================

@dp.message(F.text == "➕ Mahsulot qo'shish")
async def add_product_start(message: Message, state: FSMContext):
    user = db.get_user(message.from_user.id)
    if not user or user['is_admin'] != 1:
        return
    
    categories = db.get_categories()
    if not categories:
        await message.answer("Avval kategoriya qo'shing!")
        return
    
    text = "Kategoriyani tanlang:\n\n"
    for cat in categories:
        text += f"ID: {cat['id']} - {cat['name']}\n"
    
    await message.answer(
        text + "\nKategoriya ID raqamini kiriting:",
        reply_markup=cancel_keyboard()
    )
    await state.set_state(AdminState.waiting_for_product_category)

@dp.message(AdminState.waiting_for_product_category)
async def process_product_category(message: Message, state: FSMContext):
    if message.text == "❌ Bekor qilish":
        await state.clear()
        await message.answer("Bekor qilindi", reply_markup=admin_keyboard())
        return
    
    try:
        category_id = int(message.text)
        await state.update_data(category_id=category_id)
        await message.answer("Mahsulot nomini kiriting:")
        await state.set_state(AdminState.waiting_for_product_name)
    except:
        await message.answer("Iltimos, to'g'ri ID raqamini kiriting!")

@dp.message(AdminState.waiting_for_product_name)
async def process_product_name(message: Message, state: FSMContext):
    if message.text == "❌ Bekor qilish":
        await state.clear()
        await message.answer("Bekor qilindi", reply_markup=admin_keyboard())
        return
    
    await state.update_data(name=message.text)
    await message.answer("Mahsulot tavsifini kiriting:")
    await state.set_state(AdminState.waiting_for_product_desc)

@dp.message(AdminState.waiting_for_product_desc)
async def process_product_desc(message: Message, state: FSMContext):
    if message.text == "❌ Bekor qilish":
        await state.clear()
        await message.answer("Bekor qilindi", reply_markup=admin_keyboard())
        return
    
    await state.update_data(description=message.text)
    await message.answer("Mahsulot narxini kiriting (so'm):")
    await state.set_state(AdminState.waiting_for_product_price)

@dp.message(AdminState.waiting_for_product_price)
async def process_product_price(message: Message, state: FSMContext):
    if message.text == "❌ Bekor qilish":
        await state.clear()
        await message.answer("Bekor qilindi", reply_markup=admin_keyboard())
        return
    
    try:
        price = float(message.text)
        await state.update_data(price=price)
        await message.answer("Mahsulot sonini kiriting:")
        await state.set_state(AdminState.waiting_for_product_stock)
    except:
        await message.answer("Iltimos, to'g'ri narx kiriting!")

@dp.message(AdminState.waiting_for_product_stock)
async def process_product_stock(message: Message, state: FSMContext):
    if message.text == "❌ Bekor qilish":
        await state.clear()
        await message.answer("Bekor qilindi", reply_markup=admin_keyboard())
        return
    
    try:
        stock = int(message.text)
        data = await state.get_data()
        
        product_id = db.add_product(
            category_id=data['category_id'],
            name=data['name'],
            description=data['description'],
            price=data['price'],
            stock=stock
        )
        
        await message.answer(
            f"✅ Mahsulot qo'shildi!\nID: {product_id}",
            reply_markup=admin_keyboard()
        )
        await state.clear()
        print(f"📦 Yangi mahsulot: {data['name']} - {data['price']:,.0f} so'm")
    except:
        await message.answer("Iltimos, to'g'ri son kiriting!")

# ============================================
# 18. ORQAGA QAYTISH
# ============================================

@dp.message(F.text == "🔙 Asosiy menyu")
async def back_to_main_menu(message: Message):
    await message.answer(
        "Bosh menyu",
        reply_markup=main_keyboard(message.from_user.id)
    )

@dp.callback_query(F.data == "back_to_cats")
async def back_to_categories(callback: CallbackQuery):
    await show_catalog(callback.message)
    await callback.answer()

@dp.callback_query(F.data == "back_to_cart")
async def back_to_cart(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await show_cart(callback)
    await callback.answer()

@dp.callback_query(F.data == "main_menu")
async def back_to_main(callback: CallbackQuery):
    await callback.message.delete()
    await callback.message.answer(
        "Bosh menyu",
        reply_markup=main_keyboard(callback.from_user.id)
    )
    await callback.answer()

# ============================================
# 19. YORDAM VA ALOQA
# ============================================

@dp.message(F.text == "ℹ️ Yordam")
async def help_command(message: Message):
    help_text = """
ℹ️ *Yordam*

📌 *Buyruqlar:*
• 🛍 Katalog - Mahsulotlarni ko'rish
• 🛒 Savat - Savatni ko'rish
• 📦 Buyurtmalarim - Buyurtmalar tarixi
• 👤 Profil - Profil ma'lumotlari

📞 *Admin:* @admin
    """
    await message.answer(help_text, parse_mode="Markdown")

@dp.message(F.text == "📞 Aloqa")
async def contact_command(message: Message):
    contact_text = """
📞 *Aloqa*

📱 Telefon: +998 XX XXX XX XX
📧 Email: info@shop.uz
📍 Manzil: Toshkent sh.

👨‍💻 Admin: @admin
    """
    await message.answer(contact_text, parse_mode="Markdown")

# ============================================
# 20. BOSHQA XABARLAR
# ============================================

@dp.message()
async def handle_unknown(message: Message):
    await message.answer(
        "Tushunarsiz buyruq. Iltimos, tugmalardan foydalaning.",
        reply_markup=main_keyboard(message.from_user.id)
    )

# ============================================
# 21. BOTNI ISHGA TUSHIRISH
# ============================================

async def main():
    print("\n" + "="*60)
    print("║         PRO MAX SHOP BOT v2.0         ║")
    print("="*60)
    print(f"✅ Bot token: {BOT_TOKEN[:15]}...")
    print(f"✅ Admin ID: {ADMIN_IDS}")
    print(f"✅ Ma'lumotlar bazasi: shop.db")
    print("-"*60)
    
    try:
        bot_info = await bot.get_me()
        print(f"✅ Bot: @{bot_info.username}")
    except Exception as e:
        print(f"❌ Botga ulanishda xato: {e}")
        print("⚠️ Internet aloqasini tekshiring!")
        return
    
    print("-"*60)
    print("🟢 Bot ishga tushdi!")
    print(f"🔗 t.me/{bot_info.username}")
    print("="*60 + "\n")
    
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n🔴 Bot to'xtatildi")
    except Exception as e:
        print(f"\n❌ Xatolik: {e}")