# tamper.py (AI Generated )
with open("message.txt.aes.enc", "rb") as f:
    data = f.read()

# flip one byte in the ciphertext area (after the 64 byte hash)
data_list = bytearray(data)
data_list[70] = data_list[70] ^ 0xFF  # flip bits on byte 70

with open("message.txt.aes.enc", "wb") as f:
    f.write(data_list)
