def encrypt_char(char, shift1, shift2):
    if char.islower():
        pos = ord(char) - ord('a')
        if pos <= 12:
            tag = '0'
            new_pos = (pos + shift1 * shift2) % 26
        else:  
            tag = '1'
            new_pos = (pos - (shift1 + shift2)) % 26
        return tag, chr(new_pos + ord('a'))

    elif char.isupper():
        pos = ord(char) - ord('A')
        if pos <= 12: 
            tag = '0'
            new_pos = (pos - shift1) % 26
        else:
            tag = '1'
            new_pos = (pos + shift2 ** 2) % 26
        return tag, chr(new_pos + ord('A'))

    else:
        return None, char


def decrypt_char(tag, char, shift1, shift2):
    if char.islower():
        pos = ord(char) - ord('a')
        if tag == '0':
            return chr((pos - shift1 * shift2) % 26 + ord('a'))
        else: 
            return chr((pos + shift1 + shift2) % 26 + ord('a'))

    elif char.isupper():
        pos = ord(char) - ord('A')
        if tag == '0':  
            return chr((pos + shift1) % 26 + ord('A'))
        else:           
            return chr((pos - shift2 ** 2) % 26 + ord('A'))

    else:
        return char


def encrypt(shift1, shift2):
    with open("raw_text.txt", "r") as f:
        content = f.read()

    result = []
    for char in content:
        tag, enc = encrypt_char(char, shift1, shift2)
        if tag is None:
            result.append(enc)          
        else:
            result.append(tag + enc)   

    with open("encrypted_text.txt", "w") as f:
        f.write("".join(result))

    print("Encryption complete. Output written to encrypted_text.txt")


def decrypt(shift1, shift2):
    with open("encrypted_text.txt", "r") as f:
        content = f.read()

    result = []
    i = 0
    while i < len(content):
        ch = content[i]
        if ch in '01' and i + 1 < len(content) and content[i + 1].isalpha():
            tag = ch
            enc_char = content[i + 1]
            result.append(decrypt_char(tag, enc_char, shift1, shift2))
            i += 2
        else:
            result.append(ch)   # non-letter character
            i += 1

    with open("decrypted_text.txt", "w") as f:
        f.write("".join(result))

    print("Decryption complete. Output written to decrypted_text.txt")


def verify():
    with open("raw_text.txt", "r") as f:
        original = f.read()
    with open("decrypted_text.txt", "r") as f:
        decrypted = f.read()

    if original == decrypted:
        print("Verification SUCCESSFUL")
    else:
        print("Verification FAILED")
        for i, (a, b) in enumerate(zip(original, decrypted)):
            if a != b:
                print(f"  First mismatch at position {i}: original='{a}' decrypted='{b}'")
                break


# ── Main ─────────────────────────────────────────────────────
if __name__ == "__main__":
    shift1 = int(input("Enter shift1: "))
    shift2 = int(input("Enter shift2: "))

    encrypt(shift1, shift2)
    decrypt(shift1, shift2)
    verify()