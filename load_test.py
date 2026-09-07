"""
Concurrent Load Testing for Multithreaded TCP Server.
Spawns 10 client threads, each sending 5 packets, logging ACKs and NACKs.
"""
import socket
import threading
import time
from packet import encode_packet, decode_packet, HEADER_SIZE

HOST = "127.0.0.1"
PORT = 9999
NUM_THREADS = 10
MESSAGES_PER_THREAD = 5

results = {"ack": 0, "nack": 0, "error": 0}
lock = threading.Lock()


def worker(client_id: int) -> None:
    for i in range(MESSAGES_PER_THREAD):
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(5.0)
            sock.connect((HOST, PORT))

            # Introduce intentional corruption on 1 out of 5 packets to verify detection
            corrupt = (i % 5 == 3)
            msg = f"Worker-{client_id} Msg-{i}".encode("utf-8")
            packet = encode_packet(msg, corrupt_checksum=corrupt)
            sock.sendall(packet)

            header = b""
            while len(header) < HEADER_SIZE:
                chunk = sock.recv(HEADER_SIZE - len(header))
                if not chunk:
                    break
                header += chunk

            import struct
            _, length, _ = struct.unpack(">4sII", header)
            body = b""
            while len(body) < length:
                chunk = sock.recv(length - len(body))
                if not chunk:
                    break
                body += chunk

            payload, valid, _ = decode_packet(header + body)
            resp_text = payload.decode("utf-8", errors="replace")

            with lock:
                if "ACK" in resp_text:
                    results["ack"] += 1
                else:
                    results["nack"] += 1

            sock.close()
        except Exception as e:
            with lock:
                results["error"] += 1
        time.sleep(0.02)


if __name__ == "__main__":
    print(f"[*] Starting Load Test: {NUM_THREADS} threads x {MESSAGES_PER_THREAD} messages = {NUM_THREADS * MESSAGES_PER_THREAD} total...")
    start_time = time.time()
    threads = []
    for tid in range(NUM_THREADS):
        t = threading.Thread(target=worker, args=(tid,))
        threads.append(t)
        t.start()

    for t in threads:
        t.join()

    elapsed = time.time() - start_time
    total = results["ack"] + results["nack"] + results["error"]
    print("\n" + "=" * 50)
    print("LOAD TEST SUMMARY RESULTS")
    print("=" * 50)
    print(f"Total Packets Sent : {total}")
    print(f"ACKs Received      : {results['ack']} (verified integrity)")
    print(f"NACKs Received     : {results['nack']} (detected simulated corruption)")
    print(f"Errors/Timeouts    : {results['error']}")
    print(f"Elapsed Time       : {elapsed:.2f} seconds")
    print(f"Throughput         : {total / elapsed:.1f} packets/sec")
    print("=" * 50)
