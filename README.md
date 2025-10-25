# 🔐 RSA Network Simulation & Cracking Tools

Comprehensive educational project for understanding RSA encryption through interactive network simulation and cryptographic attack demonstrations.

## 🎯 Project Goals

This repository implements a **complete RSA encryption network simulation** designed to:

- **Visualize RSA encryption** in a network environment with multiple participants
- **Demonstrate data flow** and show exactly what data is transferred (encrypted vs plaintext)
- **Understand RSA mechanics** through hands-on interaction with key generation, encryption, and decryption
- **Simulate cryptographic attacks** to understand RSA vulnerabilities and security implications
- **Educational tool** for learning cryptography concepts through practical examples

### Key Learning Objectives:
- How RSA public/private key pairs work : (Mathematical principles)[https://en.wikipedia.org/wiki/RSA_cryptosystem]
- What data looks like when encrypted vs unencrypted
- How messages flow through a network with encryption
- Common RSA attack vectors and their effectiveness
- The importance of key size and proper implementation

## 🚀 Quick Start

### Prerequisites
- Virtual environment manager: [pixi](https://pixi.sh/)

### Installation
```bash 
# Install dependencies
pixi install 

# Launch the interactive visualization
pixi run visualization
```

## 📊 Interactive Visualization Guide

The main interface provides a comprehensive RSA network simulation with the following sections:

### 1. 👥 People Management
- **Add People**: Create participants in the network (Alice, Bob, Eve, etc.)
- **Person Cards**: Each person shows:
  - Key generation status (🔑 generated or ❌ not generated)
  - Public key components (n, e) - truncated for readability
  - Private key (d) - visible for educational purposes

![Streamlit persons](screenshots/person.png "People Management")

### 2. 🌐 Network Visualization
- **Network Metrics**: Shows total participants, listeners, and interceptors
- **Data Flow Tracking**: Real-time log of all network activity
- **Encryption Indicators**: 
  - 🔒 for encrypted data (shows cipher blocks)
  - 📝 for plain text messages
  - Visual distinction between encrypted and unencrypted data

![Streamlit Network](screenshots/network.png "Network")

### 3. 💬 Message Flow & History
- **Unified View**: Combines inbox and message history for each person
- **Real-time Decryption**: Click to decrypt messages and see the process
- **Message Tracing**: Complete flow from encryption to decryption
- **Timeline**: Shows when messages were sent and processed

![Streamlit messages](screenshots/messages.png "Messages")
![Streamlit](screenshots/eve.png "Eve")
Note : here Eve isn't able to decrypt the message because she has not the right key

### 4. 📤 Message Sending
- **Encrypted Communication**: Send messages between any two people
- **Key Validation**: Ensures both sender and recipient have keys
- **Visual Feedback**: Shows encryption process and success confirmation

### 5. 🛠️ RSA Cracking Tools 
- **Key Analysis**: Examine key strength and supposed time to crack the key
- **Attack Simulation**: Test various RSA attack methods:
  - Brute Force (Small Keys)
  - Pollard's Rho Algorithm
  - And other to come ! 

![Streamlit](screenshots/cracking.png "Cracking")



## 🔮 Next Goals & Roadmap

Phase 1 — Interceptors & RSA 
* Improve interception tools and traffic analysis
* Demo side-channel (timing) and MITM attacks
* Implement Fermat, Pollard’s Rho, Wiener, and common-modulus attacks
* Add timing-based RSA side-channel tests

Phase 2 — Features, Tests, Education purposes
* Compare key sizes (512–4096 bits) and padding (OAEP, PKCS#1 v1.5)
* Add RSA+AES hybrid, signatures, and performance metrics
* Interactive tutorials, attack success statistics, and security guidance
* Export network states and results

Bonus 
* Extend encryption alphabet to UTF-8 (currently ~ASCII)


