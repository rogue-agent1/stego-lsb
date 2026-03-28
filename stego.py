#!/usr/bin/env python3
"""LSB steganography — hide text in PPM images."""
import sys, struct

def read_ppm(path):
    with open(path, 'rb') as f:
        assert f.readline().strip() == b'P6'
        line = f.readline()
        while line.startswith(b'#'): line = f.readline()
        w, h = map(int, line.split())
        assert f.readline().strip() == b'255'
        data = bytearray(f.read())
    return w, h, data

def write_ppm(path, w, h, data):
    with open(path, 'wb') as f:
        f.write(f'P6\n{w} {h}\n255\n'.encode())
        f.write(bytes(data))

def encode(img_path, message, out_path):
    w, h, data = read_ppm(img_path)
    msg_bits = ''.join(f'{ord(c):08b}' for c in message) + '00000000'  # null terminator
    if len(msg_bits) > len(data):
        print(f"Message too long! Max {len(data)//8-1} chars"); return
    for i, bit in enumerate(msg_bits):
        data[i] = (data[i] & 0xFE) | int(bit)
    write_ppm(out_path, w, h, data)
    print(f"Hidden {len(message)} chars in {out_path}")

def decode(img_path):
    w, h, data = read_ppm(img_path)
    bits = ''.join(str(b & 1) for b in data)
    chars = []
    for i in range(0, len(bits), 8):
        byte = int(bits[i:i+8], 2)
        if byte == 0: break
        chars.append(chr(byte))
    return ''.join(chars)

if __name__ == '__main__':
    if len(sys.argv) < 3: print("Usage: stego.py encode <img.ppm> <message> <out.ppm>\n       stego.py decode <img.ppm>"); sys.exit(1)
    if sys.argv[1] == 'encode':
        encode(sys.argv[2], sys.argv[3], sys.argv[4] if len(sys.argv)>4 else 'stego_out.ppm')
    elif sys.argv[1] == 'decode':
        print(decode(sys.argv[2]))
