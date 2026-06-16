import hashlib
import os
import argparse
from pathlib import Path
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives import padding
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

def caesar(text, shift): #implementing the caesar cipher logic
	encrypted = ""
	for letter in text:
		if ( letter.isalpha() ): #only works on alphabets
			ascii = ord(letter) #the ascii value of the character
			if ( letter.islower() ):
				serial = (ascii - ord('a') + shift) % 26 #protects from going over the max ascii for characters
				final = serial + ord('a')
			else:
				serial = (ascii - ord('A') + shift) % 26 #seperately for upper and lowe case so that the final output has the same case
				final = serial + ord('A')
			letter = chr(final) #converting back from ascii
		encrypted = encrypted + letter
	return encrypted

def score(text): #using the frequency table of for English and scores the various decryptions on the basis of their similarity to the English language
	freq_table = {'E' : 12.02, 'T' : 9.10, 'A' : 8.12, 'O' : 7.68, 'I': 7.31, 'N' : 6.95, 'S' : 6.28, 'R' : 6.02, 'H' : 5.92, 'D': 4.32, 'L' : 3.98, 'U' : 2.88, 'C' : 2.71, 'M' : 2.61, 'F' : 2.30, 'Y' : 2.11, 'W' : 2.09, 'G' : 2.03, 'P' : 1.82, 'B' : 1.49, 'V' : 1.11, 'K' : 0.69, 'X' : 0.17, 'Q' : 0.11, 'J' : 0.10, 'Z' : 0.07}
	cipher_freq = {'a' : 0, 'b' : 0, 'c' : 0, 'd' : 0, 'e' : 0, 'f' : 0, 'g' : 0, 'h' : 0, 'i' : 0, 'j' : 0, 'k' : 0, 'l' : 0, 'm' : 0, 'n' : 0, 'o' : 0, 'p' : 0, 'q' : 0, 'r' : 0, 's' : 0, 't' : 0, 'u' : 0, 'v' : 0, 'w' : 0, 'x' : 0, 'y' : 0, 'z' : 0}
	alphabets = ['a', 'b', 'c', 'd', 'e', 'f', 'g', 'h', 'i', 'j', 'k', 'l', 'm', 'n', 'o', 'p', 'q', 'r', 's', 't', 'u', 'v', 'w', 'x', 'y', 'z']
	i = 0
	while( i < len(text) ): #we iterate to the complete decrypted text
		if text[i].isalpha():
			cipher_freq[text[i].lower()] = cipher_freq[text[i].lower()] + 1; #if an alphabet is found, we increment it's total occurences in the dictionary
		i = i + 1
	i = 0
	while( i < 26 ):
		cipher_freq[alphabets[i]] = cipher_freq[alphabets[i]] / len(text) #converting the total occurences of each letter into their frequency in the text
		i = i + 1
	i = 0
	score = 0
	while( i < 26):
		score = (cipher_freq[alphabets[i]]*freq_table[alphabets[i].upper()]) + score #the overall score of the text is calculated by summing the product of freq of letters in both dictonaries
		i = i + 1
	return score

def computeHash(text): #computes the hash for the encrypted text using the built in sha256 method in the hashlib, we are generating hash to check for file tampering
	if isinstance(text, str): #checking if the text is string
		text = text.encode("utf-8") #sha256 takes value in bytes only
	hashed_value = hashlib.sha256(text).hexdigest() #we use hexidigest instead of digest so that the output is a little human readable
	return hashed_value

def deriveKey(password, salt): #deriving the 256 bit key for AES encryption
	kdf = PBKDF2HMAC(algorithm = hashes.SHA256(), length = 32, salt = salt, iterations = 480000) #generates a key using the sha256 algorithm, of length 256 bit, with the provided salt and the input is processed 480000 times
	key = kdf.derive(password.encode("utf-8"))
	return key

def aESEncrypt(plaintext, password):
	salt = os.urandom(16) #random 16 bytes to make each password unique
	iv = os.urandom(16) #the incident vector to initiate the CBC
	key = deriveKey(password, salt) #we derive the key
	padder = padding.PKCS7(128).padder() #we pad the text so that it is in exactly 16 byte blocks
	padded_data = padder.update(plaintext) + padder.finalize()
	cipher = Cipher(algorithms.AES(key), modes.CBC(iv) ) #we set the cipher function to use AES  algorithm and CBC mode
	encryptor = cipher.encryptor()
	ciphertext = encryptor.update(padded_data) + encryptor.finalize()
	output = salt + iv + ciphertext
	return output

def aESDecrypt(output, password):
	salt = output[:16] #first we slice up the text into the salt, iv and ciphertext
	iv = output[16:32]
	ciphertext = output[32:]
	key = deriveKey(password, salt) #we derive the encryption key
	cipher = Cipher(algorithms.AES(key), modes.CBC(iv)) #we use the same function used during encryption
	decryptor = cipher.decryptor()
	padded_plaintext = decryptor.update(ciphertext) + decryptor.finalize() #this decrypts the ciphertext but has the extra padding bytes at the end
	unpadder = padding.PKCS7(128).unpadder() #we use unpadder to get rid of those extra bytes
	plaintext_encoded = unpadder.update(padded_plaintext) + unpadder.finalize()
	return plaintext_encoded.decode("utf-8") #reconvert into str from bytes to get the final decrypted output

parser = argparse.ArgumentParser() #we set the cli object
parser.add_argument("command", help = "encrypt or decrypt")
parser.add_argument("filepath", help = "input file")
parser.add_argument("--shift", help = "shift amount", type=int, default=1)
parser.add_argument("--verify", help = "do you want to check if the encrypted text has been modified or not?", action = "store_true")
parser.add_argument("--password", help = "password encryption using AES encryption", action = "store_true") #"store_true" stores true if the arg was entered or false if not
args = parser.parse_args() #the cli inputs entered by the user are stored in this object
command = args.command
shift = args.shift
filePath = Path(args.filepath)
text = ""


scores = []
i=0

if ( command.lower() == "encrypt" ):
	if args.password: #if the user typed password, then this means that we have to encrypt the text using AES encryption
		with open(filePath, "rb") as f: #since we need the data in bytes, we open it in the suitable format
			text = f.read()
		password = input("Set a password: ")
		outputFile = Path(args.filepath).name #gives us the basename of the file
		outputFile = outputFile + ".aes.enc" #setting the file extension
		with open(outputFile, "wb") as f: #we store the files in bytes as well
			f.write(computeHash(text).encode("utf-8")) #first line is the hash then the ciphertext (along with salt and iv)
			f.write(aESEncrypt(text, password))
	else: #we need to use caesar cipher to encrypt the text
		with open(filePath, "r") as f:
			text = f.read()
		outputFile = Path(args.filepath).name
		outputFile = outputFile + ".caesar.enc"
		with open(outputFile, "w") as f:
			if args.verify: #if the user wants to enable a tamper check on the file
				f.write(computeHash(text))
				f.write("\n")
				f.write(caesar(text, shift))
			else:
				f.write("\n")
				f.write(caesar(text, shift))
elif ( command.lower() == "decrypt" ):
	if args.password: #we need to decrypt the aes encryption
		with open(filePath, "rb") as f:
			text = f.read()
		og_hash = text[:64] #we slice up the text into the extra hash and ciphertext
		encrypted = text[64:]
		password = input("Enter the password for decryption: ") #the password the user set
		outputFile = Path(args.filepath).name + ".aes.dec"
		with open(outputFile, "w") as f:
			try:
				f.write(aESDecrypt(encrypted, password))
				if args.verify:
					f.write("\n")
					tampered = True
					if (computeHash(aESDecrypt(encrypted, password)).encode("utf-8") == og_hash): #the hash function will give the exact same output only if the input is exactly the same
						tampered = False
					if tampered:
						f.write("🚨🚨🚨 The encoded file has been tampered 🚨🚨🚨")
					else:
						f.write("✅✅✅ The encoded file has not been edited ✅✅✅")
			except ValueError:
				print("🚨🚨🚨 Decryption failed - file has been tampered with or wrong password 🚨🚨🚨")

	else: #we need to decrypt a caesar cipher text
		with open(filePath, "r") as f:
			text = f.read()
		lines = text.split("\n", 1)
		og_hash = lines[0]
		encrypted = lines[1]
		while( i <  26): #we try all the possible shifts
			decrypted = caesar(encrypted, -i)
			scores.append((score(decrypted), i,  decrypted))
			i = i + 1
		scores.sort(reverse = True) #we sort the scores in descending order
		outputFile = Path(args.filepath).name
		outputFile = outputFile + ".caesar.dec"
		with open(outputFile, "w") as f:
			i = 0
			hash = []
			while( i < 3):
				f.write(f" {i + 1}) {scores[i][2]}")
				hash.append(hashlib.sha256(scores[i][2].encode("utf-8")).hexdigest())
				f.write("\n")
				f.write("\n")
				i = i + 1
			if args.verify:
				tampered = True
				i = 0
				while( i < 3 ):
					if( hash[i] == og_hash ):
						tampered = False
						break
					else:
						i = i + 1
				if tampered:
					f.write("🚨🚨🚨 The encoded file has been tampered 🚨🚨🚨")
				else:
					f.write("✅✅✅ The encoded file has not been edited ✅✅✅")


