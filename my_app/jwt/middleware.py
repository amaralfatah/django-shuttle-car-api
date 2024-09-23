from functools import wraps
from my_app.jwt.secretToken import JWTAuth
from django.http import JsonResponse
from django.db import connection
from functools import wraps
from my_app.jwt.secretToken import JWTAuth
from django.http import JsonResponse

def jwtRequired(fn):
    @wraps(fn)
    def wrapper(request, *args, **kwargs):
        token = request.headers.get('Authorization')
        if not token:
            return JsonResponse({'response': 'Authorization header missing'}, status=401)

        token = token.split(' ')
        if len(token) != 2 or token[0].lower() != 'bearer':
            return JsonResponse({'response': 'Invalid token format'}, status=401)

        try:
            decoded = JWTAuth().decode(token[1])

            request.user_id = decoded['id']
            request.status_user = decoded['status']
            request.token = token[1] 

            print(f"User ID: {decoded['id']}, Status: {decoded['status']}")
           
        except Exception as e:
            return JsonResponse({'response': 'Not authorized'}, status=401)

        return fn(request, *args, **kwargs)

    return wrapper