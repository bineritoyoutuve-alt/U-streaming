import bcrypt

password = "1234"
hash_generado = bcrypt.hashpw(password.encode(), bcrypt.gensalt())

print(hash_generado)