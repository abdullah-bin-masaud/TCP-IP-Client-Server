"""
TCP Client sending custom-framed packets with optional checksum corruption.
Usage:
    python client.py "Hello Server"
    python client.py "Corrupted packet test" --corrupt
"""
import socket
import argparse
from packet import encode_packet, decode_packet, HEADER_SIZE

HOST = "127.0.0.1"
PORT = 9999


def send_message(message: str, corrupt: bool = False, host: str = HOST, port: int = PORT) -> None:
    payload = message.encode("utf-8")
    packet_data = encode_packet(payload, corrupt_checksum=corrupt)

    print(f"[*] Connecting to {host}:{port}...")
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.connect((host, port))

    try:
        print(f"[*] Sending {len(payload)} bytes (Corrupt={corrupt})...")
        sock.sendall(packet_data)

        # Receive header
        header = b""
        while len(header) < HEADER_SIZE:
            chunk = sock.recv(HEADER_SIZE - len(header))
            if not chunk:
                break
            header += chunk

        import struct
        _, length, _ = struct.unpack(">4sII", header)

        payload_bytes = b""
        while len(payload_bytes) < length:
            chunk = sock.recv(length - len(payload_bytes))
            if not chunk:
                break
            payload_bytes += chunk

        resp_payload, valid, err = decode_packet(header + payload_bytes)
        print(f"[Server Response] (Valid={valid}): {resp_payload.decode('utf-8', errors='replace')}")

    finally:
        sock.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="TCP/IP Client with Packet Framing")
    parser.add_argument("message", nargs="?", default="Telemetry packet ping test", help="Message text to send")
    parser.add_argument("--corrupt", action="store_true", help="Deliberately corrupt CRC32 to test error detection")
    args = parser.parse_args()

    send_message(args.message, corrupt=args.corrupt)
