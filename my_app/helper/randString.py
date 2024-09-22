import secrets
import pyotp

unique_strings = set()
unique_numbers = set()

class Randstring():
    def randomStringTicket(request, length=7):
       while True:
           random_string = ''.join([str(secrets.randbelow(10)) for _ in range(length)])
           if random_string not in unique_strings:
               unique_strings.add(random_string)
               return random_string
           
    def randomNumberOtp():
        secret_key = pyotp.random_base32()

        totp = pyotp.TOTP(secret_key)
        otp = totp.now()

        return otp