

from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv
import ssl
import os

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI")
DB_NAME = os.getenv("DB_NAME", "gre_adaptive")

client: AsyncIOMotorClient = None


async def connect_db():
    global client
    # Fix for SSL handshake error on older Python/OpenSSL versions
    ssl_context = ssl.create_default_context()
    ssl_context.check_hostname = False
    ssl_context.verify_mode = ssl.CERT_NONE

    client = AsyncIOMotorClient(
        MONGO_URI,
        tls=True,
        tlsAllowInvalidCertificates=True,
        serverSelectionTimeoutMS=30000
    )
    print("✅ Connected to MongoDB Atlas")


async def close_db():
    global client
    if client:
        client.close()
        print("🔌 Disconnected from MongoDB")


def get_db():
    return client[DB_NAME]
