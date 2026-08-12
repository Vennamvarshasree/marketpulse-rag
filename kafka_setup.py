# =========================================================
# MarketPulse - Day 5, Part A: Kafka Setup
# Installs Java + Kafka, starts Zookeeper and the Kafka broker as background
# processes inside this Colab session, then creates our topic.
#
# Run this ONCE per session, AFTER your 00_session_starter.py cell.
# =========================================================

import os
os.chdir('/content/drive/MyDrive/marketpulse')

# 1. Install Java (Kafka needs it) - quiet install
print("Installing Java...")
os.system("apt-get install -y openjdk-17-jdk-headless -qq > /dev/null 2>&1")

# 2. Download Kafka (only if not already downloaded to Drive - saves time next session)
KAFKA_VERSION = "3.7.0"
SCALA_VERSION = "2.13"
KAFKA_DIR = f"kafka_{SCALA_VERSION}-{KAFKA_VERSION}"

if not os.path.exists(KAFKA_DIR):
    print("Downloading Kafka (this happens once, ~100MB)...")
    os.system(
        f"wget -q https://downloads.apache.org/kafka/{KAFKA_VERSION}/kafka_{SCALA_VERSION}-{KAFKA_VERSION}.tgz"
    )
    os.system(f"tar -xzf kafka_{SCALA_VERSION}-{KAFKA_VERSION}.tgz")
    print("Kafka downloaded and extracted.")
else:
    print("Kafka already present, skipping download.")

# 3. Start Zookeeper (Kafka's coordination service) in the background
print("Starting Zookeeper...")
os.system(
    f"{KAFKA_DIR}/bin/zookeeper-server-start.sh -daemon "
    f"{KAFKA_DIR}/config/zookeeper.properties"
)

import time
time.sleep(10)  # give Zookeeper time to start

# 4. Start the Kafka broker in the background
print("Starting Kafka broker...")
os.system(
    f"{KAFKA_DIR}/bin/kafka-server-start.sh -daemon "
    f"{KAFKA_DIR}/config/server.properties"
)

time.sleep(10)  # give Kafka time to start

# 5. Create our topic
print("Creating topic 'price-ticks'...")
os.system(
    f"{KAFKA_DIR}/bin/kafka-topics.sh --create --if-not-exists "
    f"--topic price-ticks --bootstrap-server localhost:9092 "
    f"--partitions 1 --replication-factor 1"
)

# 6. Verify it worked
print("\nVerifying setup...")
result = os.popen(f"{KAFKA_DIR}/bin/kafka-topics.sh --list --bootstrap-server localhost:9092").read()
print(f"Topics found: {result.strip()}")

if "price-ticks" in result:
    print("\nKafka is running and 'price-ticks' topic is ready.")
else:
    print("\nSomething didn't start correctly - check the output above for errors.")
