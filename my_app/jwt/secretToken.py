import environ
import jwt
import os
import jwt
import time
import uuid
from django.conf import settings
from dotenv import load_dotenv

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

env = environ.Env()
env_file = os.path.join(BASE_DIR, '.env')
if os.path.exists(env_file):
    environ.Env.read_env(env_file)

class JWTAuth:
    def __init__(self):
        # Mengambil secret dari environment variable
        self.secret = env('JWT_SECRET')

    def encode(self, payload, exp_duration=3600):
        # Tambahkan klaim `iat` dan `jti` untuk keunikan token
        payload.update({
            'iat': time.time(),            # Issued at time (waktu saat token dibuat)
            'jti': str(uuid.uuid4()),      # JWT ID yang unik setiap kali token dibuat
            'exp': time.time() + exp_duration  # Expiry time (1 jam, default 3600 detik)
        })
        return jwt.encode(payload, self.secret, algorithm='HS256')

    def decode(self, token):
        try:
            # Dekode token JWT dan kembalikan payload
            return jwt.decode(token, self.secret, algorithms=['HS256'])
        except jwt.ExpiredSignatureError:
            raise Exception('Token has expired')
        except jwt.InvalidTokenError:
            raise Exception('Invalid token')