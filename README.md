# TCP/IP Client-Server Network Communication System

A low-level, multithreaded networking application demonstrating reliable packet transmission, custom framing, and CRC32 error detection over TCP/IP sockets.

## Architecture

```
+-------------------------------------------------------------+
|                      Packet Format                          |
+-------------------+-------------------+---------------------+
| Magic (4 bytes)   | Length (4 bytes)  | CRC32 (4 bytes)     |
| ASCII 'ABMS'      | Big-Endian uint32 | IEEE 802.3 Checksum |
+-------------------+-------------------+---------------------+
|                      Payload Data                           |
|                      (N bytes)                              |
+-------------------------------------------------------------+
```

## Features
- **Custom Framing:** Fixed 12-byte header prevents TCP stream fragmentation/sticky packet issues.
- **Integrity Validation:** 32-bit CRC checksum computed and verified on every transmission.
- **Multithreaded Server:** Handles concurrent connections seamlessly using thread-per-client model.
- **Error Injection Testing:** Client supports simulated bit corruption (`--corrupt`) to verify rejection logic.
- **Automated Load Testing:** Multi-threaded stress test simulating 10 concurrent clients.

## Quickstart

### Prerequisites
Only Python 3.8+ is required (uses Python standard library exclusively).

### 1. Start the Server
```bash
python server.py
```

### 2. Run a Client
```bash
# Valid transmission (server returns ACK)
python client.py "Sensors nominal"

# Corrupted transmission test (server detects and returns NACK)
python client.py "Transmission test" --corrupt
```

### 3. Run Concurrent Load Test
```bash
python load_test.py
```
