"""
Custom binary packet framing and validation module.
Packet Format (Big-Endian):
    Magic Header  : 4 bytes (ASCII 'ABMS' for Abdullah Bin Masaud System)
    Payload Length: 4 bytes unsigned int (>I)
    CRC32 Checksum: 4 bytes unsigned int (>I)
    Payload       : N bytes UTF-8 / binary data
"""
import struct
import binascii

MAGIC = b"ABMS"
HEADER_FORMAT = ">4sII"
HEADER_SIZE = struct.calcsize(HEADER_FORMAT)


def encode_packet(payload: bytes, corrupt_checksum: bool = False) -> bytes:
    """Encodes a payload with magic header, length prefix, and CRC32 checksum."""
    length = len(payload)
    checksum = binascii.crc32(payload) & 0xFFFFFFFF
    if corrupt_checksum:
        checksum ^= 0xFFFFFFFF  # Invert bits to simulate bit-flip / transmission error

    header = struct.pack(HEADER_FORMAT, MAGIC, length, checksum)
    return header + payload


def decode_packet(raw_bytes: bytes) -> tuple[bytes, bool, str]:
    """
    Decodes a raw packet buffer.
    Returns: (payload, is_valid, error_message)
    """
    if len(raw_bytes) < HEADER_SIZE:
        return b"", False, f"Packet too short ({len(raw_bytes)} bytes, expected at least {HEADER_SIZE})"

    magic, length, expected_checksum = struct.unpack(HEADER_FORMAT, raw_bytes[:HEADER_SIZE])
    if magic != MAGIC:
        return b"", False, f"Magic mismatch: expected {MAGIC!r}, got {magic!r}"

    payload = raw_bytes[HEADER_SIZE:HEADER_SIZE + length]
    if len(payload) != length:
        return b"", False, f"Truncated payload: expected {length} bytes, got {len(payload)}"

    computed_checksum = binascii.crc32(payload) & 0xFFFFFFFF
    if computed_checksum != expected_checksum:
        return payload, False, f"CRC32 mismatch: expected 0x{expected_checksum:08X}, computed 0x{computed_checksum:08X}"

    return payload, True, "OK"
