"""
Multithreaded TCP Server with Packet Framing and Checksum Verification.
Listens on 127.0.0.1:9999 and processes incoming framed packets concurrently.
"""
import socket
import threading
import sys
from packet import decode_packet, encode_packet, HEADER_SIZE

HOST = "127.0.0.1"
PORT = 9999


def handle_client(conn: socket.socket, addr: tuple[str, int]) -> None:
    print(f"[+] Connection accepted from {addr[0]}:{addr[1]}")
    try:
        while True:
            # Step 1: Read fixed header
            header_bytes = b""
            while len(header_bytes) < HEADER_SIZE:
                chunk = conn.recv(HEADER_SIZE - len(header_bytes))
                if not chunk:
                    break
                header_bytes += chunk

            if not header_bytes:
                break

            if len(header_bytes) < HEADER_SIZE:
                print(f"[!] {addr} sent incomplete header. Closing.")
                break

            # Parse expected length from header
            import struct
            _, length, _ = struct.unpack(">4sII", header_bytes)

            # Step 2: Read exact payload length
            payload_bytes = b""
            while len(payload_bytes) < length:
                chunk = conn.recv(length - len(payload_bytes))
                if not chunk:
                    break
                payload_bytes += chunk

            full_packet = header_bytes + payload_bytes
            payload, is_valid, msg = decode_packet(full_packet)

            if is_valid:
                text = payload.decode("utf-8", errors="replace")
                print(f"[OK] {addr} -> Received ({len(payload)} bytes): {text}")
                response = encode_packet(b"ACK: Packet verified successfully.")
                conn.sendall(response)
            else:
                print(f"[ERROR] {addr} -> Checksum/Header validation failed: {msg}")
                response = encode_packet(f"NACK: {msg}".encode("utf-8"))
                conn.sendall(response)

    except ConnectionResetError:
        print(f"[-] Client {addr} disconnected abruptly.")
    except Exception as e:
        print(f"[!] Error handling client {addr}: {e}")
    finally:
        conn.close()
        print(f"[-] Closed connection from {addr[0]}:{addr[1]}")


def start_server(host: str = HOST, port: int = PORT) -> None:
    server_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_sock.bind((host, port))
    server_sock.listen(10)
    print(f"============================================================")
    print(f"[*] TCP/IP Server running on {host}:{port}")
    print(f"[*] Multithreaded client handling ready. Press Ctrl+C to exit.")
    print(f"============================================================")

    try:
        while True:
            conn, addr = server_sock.accept()
            t = threading.Thread(target=handle_client, args=(conn, addr), daemon=True)
            t.start()
    except KeyboardInterrupt:
        print("\n[*] Shutting down server.")
    finally:
        server_sock.close()


if __name__ == "__main__":
    start_server()
