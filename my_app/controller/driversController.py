from django.views import View
from django.db import connection
from django.contrib.auth.hashers import make_password
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
import json
from my_app.jwt.middleware import jwtRequired
from my_app.helper.generateUuid import Uuid
from django.contrib.auth.hashers import check_password
from my_app.jwt.secretToken import JWTAuth
from django.http import HttpResponseForbidden, JsonResponse
from my_app.jwt.blacklist_token import BlacklistToken 

@method_decorator(csrf_exempt, name='dispatch')
class DriversController(View):
    @jwtRequired  
    @csrf_exempt
    def addDrivers(request):
       if request.method == 'POST':
           try:
              token = request.token
              
              responseBlackListToken = BlacklistToken.check_and_handle_blacklisted_token(token)
              if responseBlackListToken:
                  return responseBlackListToken
              
              if request.status_user != 'admin':
                  return JsonResponse({'warning': 'maaf kamu tidak memimiki akses karena ini khusus admin'}, status=403)
             
              data = json.loads(request.body.decode('utf-8'))
              uuid = Uuid.setUuid(request)
              nik = data.get('nik')
              fullName = data.get('fullName')
              email = data.get('email')
              password = make_password(data.get('password'))
              phone = data.get('phone')
              birthDate = data.get('birthDate')
              photos = data.get('photos')
           
              with connection.cursor() as cursor:
                  cursor.execute("INSERT INTO drivers (uuid, nik, full_name, email, password, phone, jenis_kelamin, birth_date, photos) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
                                 [str(uuid), nik, fullName, email, password, phone, birthDate, json.dumps(photos)])
              return JsonResponse({'message' : 'Drivers created succesfully'})
           
           except Exception as e:
               response = {
                 'message': 'Error get dirver',
                 'error': str(e)
                }
               return JsonResponse(response, status = 400)
           
    #login
    @csrf_exempt
    def loginDriver(request):
        if request.method == 'POST':
            try:
                data = json.loads(request.body.decode('utf-8'))
            except json.JSONDecodeError:
                return JsonResponse({'message': 'Invalid JSON'}, status=400)
            
            email = data.get('email')
            password = data.get('password')

            if not email or not password:
                return JsonResponse({'message': 'Email dan password harus diisi'}, status=400)
                
            print(f"Email dari request: {email}")

            with connection.cursor() as cursor:
                cursor.execute("SELECT id, email, password, status FROM drivers WHERE email = %s", [email])
                user = cursor.fetchone()

                print(f"driver dari database: {user}")

            if user:
              if check_password(password, user[2]):
                 jwt_auth = JWTAuth()
                 tokens = jwt_auth.encode({'id': user[0], 'status' : user[3]})

                 with connection.cursor() as cursor:
                    cursor.execute("UPDATE drivers SET token = %s WHERE email = %s", [str(tokens), user[1]])

                 return JsonResponse({
                     'message': 'Login berhasil',
                    #  'id' : user[0],
                     'status' : user[3],
                     'token': str(tokens)
                 })
              else:
                return JsonResponse({'message': 'Password salah'}, status=400)
            else:
             return JsonResponse({'message': 'Email salah'}, status=400)
        return JsonResponse({'message': 'Invalid request method'}, status=405)
    
    #getUser
    @jwtRequired
    @csrf_exempt
    def getDrivers(request):
      if request.method == 'GET':
          try:
            token = request.token

            responseBlackListToken = BlacklistToken.check_and_handle_blacklisted_token(token)
            if responseBlackListToken:
              return responseBlackListToken

            if request.status_user != 'admin':
              return JsonResponse({'warning': 'maaf kamu tidak memimiki akses karena ini khusus admin'}, status=403)
    
            with connection.cursor() as cursor:
              cursor.execute("SELECT * FROM drivers")
              columns = [col[0] for col in cursor.description]
              rows = [dict(zip(columns, row)) for row in cursor.fetchall()]     
              data = list(rows)
              count = len(data) 
              
              #hidden field
              fields_to_hide = ['id', 'uuid', 'token', 'password', 'otp']
              for row in data:
                  for field in fields_to_hide:
                         row.pop(field, None) 

            return JsonResponse({'status' : 200, 'count' : count, 'data' : data})
          except Exception as e:
               response = {
                 'message': 'Error get dirver',
                 'error': str(e)
                }
               return JsonResponse(response, status = 400)

    @jwtRequired
    @csrf_exempt
    def getDriversByToken(request):
     
        # idUser = request.user_id
        token = request.token

        with connection.cursor() as cursor:
             cursor.execute("SELECT * FROM drivers WHERE token = %s", [token])
             user = cursor.fetchone()
             if user:
                 columns = [col[0] for col in cursor.description]
                 user_data = dict(zip(columns, user))
                 
                 #  hidden id 
                 for key in ['id', 'token', 'password']:
                   user_data.pop(key, None)

                 return JsonResponse(user_data)
             else:
                return JsonResponse({'error': 401, 'message': 'Not Authorization'}, status=401) 
    
    @jwtRequired
    @csrf_exempt
    def deleteDriversById(request, uuid):
        if request.method == 'DELETE':
           try:
             
              token = request.token

              responseBlackListToken = BlacklistToken.check_and_handle_blacklisted_token(token)
              if responseBlackListToken:
                  return responseBlackListToken
              
              with connection.cursor() as cursor:
                  cursor.execute("DELETE FROM drivers WHERE uuid = %s", [uuid])
                  return JsonResponse({'message' : 'succes delete users', 'status': 200})
              
           except Exception as e:
                response = {
                 'message': 'uuid tidak ada',
                 'error': str(e)
                }
                return JsonResponse(response, status = 400)
           
    #   logout 
    @jwtRequired
    @csrf_exempt  
    def logOutDrivers(request):
        if request.method == 'POST':
            try:
                token = request.token
                userId = request.user_id   
                if not token:
                       return JsonResponse({'error': 'Token is missing'}, status=400)
                   
                print(f"ini adalah id anda : {userId}")   
                with connection.cursor() as cursor:
                        
                    cursor.execute("""
                        SELECT COUNT(*) FROM blacklist_token WHERE id_user = %s
                       """, [userId])
                    count = cursor.fetchone()[0]   
                    if count > 0: 
                         cursor.execute("""
                       UPDATE blacklist_token 
                       SET token = %s
                       WHERE id_user = %s
                      """, [token, userId])
                         message = 'User updated successfully!'
                    else:
                        cursor.execute("""
                       INSERT INTO blacklist_token (id_user, token) 
                       VALUES (%s, %s)
                       """, [userId, token])
                        message = 'User created successfully!'   
                print(message)
    
                with connection.cursor() as cursor:
                    cursor.execute("UPDATE drivers SET token = NULL WHERE id = %s", [userId])
    
                return JsonResponse({'message': 'Logout Successfully', 'status': 200})
            except Exception as e:
                response = {
                    'message': 'Terjadi kesalahan',
                    'error': str(e)
                }
                return JsonResponse(response, status=400)
        else:
            return JsonResponse({'message': 'Metode permintaan tidak valid'}, status=405)
         
