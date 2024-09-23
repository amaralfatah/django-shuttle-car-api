from django.http import JsonResponse
from django.db import connection

class BlacklistToken:
    def check_and_handle_blacklisted_token(token):
        with connection.cursor() as cursor:
            cursor.execute("SELECT COUNT(*) FROM blacklist_token WHERE token = %s", [token])
            is_blacklisted = cursor.fetchone()[0] > 0
        
        if is_blacklisted:
            return JsonResponse({'error': 401, 'message': 'Not Authorization'}, status=401)
        
        return None