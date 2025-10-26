import os

# Telegram bot token
BOT_TOKEN = os.getenv("BOT_TOKEN", "7960625409:AAESV9ZOf6h6CzPQj2c9lz5ildYuU412X1o")

# Asosiy admin (sen)
MASTER_ADMIN_ID = int(os.getenv("MASTER_ADMIN_ID", "7903688837"))

# Sheriging admin sifatida
SECOND_ADMIN_ID = int(os.getenv("SECOND_ADMIN_ID", "8017321821"))

# Kanal linki (yangiliklar uchun)
CHANNEL_LINK = os.getenv("CHANNEL_LINK", "https://t.me/ferruzbek_011")

# To‘lov kartasi
CARD_NUMBER = os.getenv("CARD_NUMBER", "9860176619790718")

# Fayl nomlari
DATA_FILE = os.getenv("DATA_FILE", "data.json")
PAYMENTS_DIR = os.getenv("PAYMENTS_DIR", "payments")
