# =========================================================
# MARKETPULSE - SESSION STARTER
# Run this ONE cell first, every single time you open/reconnect
# this Colab notebook. It restores everything a fresh runtime wipes:
# Drive connection, working directory, installed packages, and API key.
# =========================================================

# 1. Mount Google Drive (where your data/ and chroma_db/ live permanently)
from google.colab import drive
drive.mount('/content/drive')

# 2. Move into your permanent project folder
import os
os.chdir('/content/drive/MyDrive/marketpulse')

# 3. Reinstall all packages (fresh runtimes don't keep these)
!pip install -q yfinance requests pandas python-dotenv beautifulsoup4 lxml sentence-transformers chromadb groq

# 4. Set your Groq API key (fresh runtimes don't keep this either)
# Replace with your real key from console.groq.com
os.environ['GROQ_API_KEY'] = 'PASTE_YOUR_GROQ_KEY_HERE'

# 5. Sanity check - confirms everything is actually in place
print("\n" + "="*50)
print("SESSION READY")
print("="*50)
print(f"Working directory: {os.getcwd()}")
print(f"Files here: {os.listdir()}")

import chromadb
client = chromadb.PersistentClient(path="chroma_db")
collection = client.get_or_create_collection(name="marketpulse")
print(f"Vector store chunks: {collection.count()}")

if collection.count() == 0:
    print("\nWARNING: 0 chunks found. Something is wrong - check the path above.")
else:
    print("\nAll good. You can now run any of your scripts (agentic_router.py, etc.)")
