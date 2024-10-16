from django.http import JsonResponse
from django.views import View
from django.db import connection
from django.contrib.auth.hashers import make_password
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.contrib.auth.hashers import check_password
import json
from my_app.helper.generateUuid import Uuid
from my_app.jwt.secretToken import JWTAuth
from my_app.jwt.middleware import jwtRequired
from my_app.jwt.blacklist_token import BlacklistToken
from my_app.helper.uploadPhoto import save_photo

@method_decorator(csrf_exempt, name='dispatch')
class UserController(View):
     #register
     @csrf_exempt
     def register(request):
         if request.method == 'POST':
             try:
                 data = json.loads(request.body.decode('utf-8'))
                 uuid = Uuid.setUuid(request)
                 nik = data.get('nik')
                 office_id = data.get('officeId')
                 name = data.get('name')
                 email = data.get('email')
                 password = make_password(data.get('password')) 
                 phone = data.get('phone')
                 gender =  data.get('gender')
                 role = data.get('role')

                 # Validasi length NIK
                 if nik and len(nik) != 16:
                     return JsonResponse({
                         'status': 400,
                         'message': 'NIK must be 16 digits'
                     }, status=400)
                 

                 # Validasi untuk role 1 dan 2
                 if role in [1, 2] and nik:
                     return JsonResponse({
                         'status': 400,
                         'message': 'You do not need to enter NIK for this role'
                     }, status=400)

                 # Validasi role
                 if role == 3 and not nik:
                    return JsonResponse({
                        'status': 400,
                        'message': 'NIK is required for role Driver'
                        }, status=400)
                  
             
                 with connection.cursor() as cursor:

                    cursor.execute(
                        "SELECT nik, email, phone FROM users WHERE nik = %s OR email = %s OR phone = %s", 
                        [nik, email, phone]
                    )
                    existing_user = cursor.fetchone()
                
                    if existing_user:
                        if existing_user[0] == nik:
                            return JsonResponse({
                                'status': 409,
                                'message': 'NIK already registered'
                            }, status=409)
                
                        if existing_user[1] == email:
                            return JsonResponse({
                                'status': 409,
                                'message': 'Email already registered'
                            }, status=409)
                        
                        if existing_user[2] == phone:
                            return JsonResponse({
                                'status': 409,
                                'message': 'Phone number already registered'
                            }, status=409)
                                                    
                    if nik:
                        cursor.execute(
                            """
                            INSERT INTO users 
                            (uuid, nik, office_id, name, email, password, phone, gender, role)
                            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                            """,
                            [str(uuid), nik, office_id, name, email, password, phone, gender, role]
                        )
                    else:
                        cursor.execute(
                            """
                            INSERT INTO users 
                            (uuid, nik, office_id, name, email, password, phone, gender, role)
                            VALUES (%s, NULL, %s, %s, %s, %s, %s, %s, %s)
                            """,
                            [str(uuid), office_id, name, email, password, phone, gender, role]
                        )
                 return JsonResponse({
                     'status': 200,
                     'message': 'User created successfully!'})
             except Exception as e:
                    response = {
                    'message': 'Error creating user',
                    'error': str(e)
              }
             return JsonResponse(response, status=400)  
         return JsonResponse({
             'status':405,
             'message': 'Invalid request method'},
              status=405)

     @staticmethod
     @csrf_exempt
     def login(request):
         if request.method == 'POST':
             try:
                 data = json.loads(request.body.decode('utf-8'))
             except json.JSONDecodeError:
                 return JsonResponse({'message': 'Invalid JSON'}, status=400)
     
             identifier = data.get('email') or data.get('nik')  
             password = data.get('password')
     
             if not identifier or not password:
                 return JsonResponse({
                     'status':400,
                     'message': 'Email/NIK dan password harus diisi'}, status=400)
     
             print(f"Identifier dari request: {identifier}")
     
             with connection.cursor() as cursor:
                 cursor.execute("""
                     SELECT id, uuid, password, role FROM users 
                     WHERE email = %s OR nik = %s
                 """, [identifier, identifier])
                 user = cursor.fetchone()
     
                 print(f"User dari database: {user}")
     
             if user:
                 if check_password(password, user[2]):
                     jwt_auth = JWTAuth()
                     tokens = jwt_auth.encode({
                         'user_id' : user[0],
                         'uuid': user[1],
                         'role': user[3]
                         })
     
                     with connection.cursor() as cursor:
                         cursor.execute("UPDATE users SET token = %s WHERE uuid = %s", [str(tokens), user[1]])
     
                     return JsonResponse({
                         'status': 200,
                         'message': 'Login berhasil',
                         'role': user[3],
                         'token': str(tokens)
                     })
                 else:
                     return JsonResponse({
                         'status':400,
                         'message': 'Password salah'},
                          status=400)
             else:
                 return JsonResponse({
                     'status':400,
                     'message': 'Email/NIK salah'},
                      status=400)
             
         return JsonResponse({
             'status':405,
             'message': 'Invalid request method'},
              status=405)

     
     #getUser
     @jwtRequired
     @csrf_exempt
     def getUser(request):
        if request.method == 'GET':
            try:    
                token = request.token

                responseBlackListToken = BlacklistToken.check_and_handle_blacklisted_token(token)
                if responseBlackListToken:
                    return responseBlackListToken
                
                if request.role_user != 'admin':
                    return JsonResponse({
                        'status' : 403,
                        'message': 'sorry you dont have access'
                        }, status=403)

                page = int(request.GET.get('page', 1))
                limit = int(request.GET.get('limit')) 
                role = request.GET.get('role')

                offset = (page - 1) * limit

                if page <= 0:
                   return JsonResponse({'status': 404, 'message': 'Page does not exist'}, status=404)
    
                with connection.cursor() as cursor:
                    if role:
                       cursor.execute(f"SELECT * FROM users WHERE role = '{role}' ORDER BY id ASC LIMIT {limit} OFFSET {offset}")
                    else:
                       cursor.execute(f"SELECT * FROM users ORDER BY id ASC LIMIT {limit} OFFSET {offset}")

                    columns = [col[0] for col in cursor.description]
                    rows = [dict(zip(columns, row)) for row in cursor.fetchall()]
                    data = list(rows)
                    count = len(data)
                    
                    #hidden
                    fields_to_hide = ['id', 'token', 'password', 'otp']
                    for row in data:
                        for field in fields_to_hide:
                               row.pop(field, None) 

                        #  # Cek nilai nik, jika NULL hapus dari data
                        # if row.get('nik') is None:
                        #     row.pop('nik', None) 

                    if role:
                        cursor.execute(f"SELECT COUNT(*) FROM users WHERE role = '{role}'")
                    else:
                        cursor.execute("SELECT COUNT(*) FROM users")
                    
                    total_count = cursor.fetchone()[0]

    
                return JsonResponse({
                    'status' : 200,
                    'count' : count,
                    'totalCount' : total_count,
                    'data' : data})
            
            except Exception as e:
                response = {
                    'message': 'Error get user',
                    'error': str(e)
            }
            return JsonResponse(response, status=400)
        
        return JsonResponse({
            'status':405,
            'message': 'Invalid request method'}, status=405)
        
     #getUserByToken
     @jwtRequired
     @csrf_exempt
     def getUserByToken(request):
         if request.method == 'GET':
             try:
                token = request.token

                responseBlackListToken = BlacklistToken.check_and_handle_blacklisted_token(token)
                if responseBlackListToken:
                    return responseBlackListToken

        
                with connection.cursor() as cursor:
                       cursor.execute("SELECT * FROM users WHERE token = %s", [token])
                       user = cursor.fetchone()
                       if user:
                           columns = [col[0] for col in cursor.description]
                           user_data = dict(zip(columns, user))

                           #hidden
                           fields_to_hide = ['id', 'uuid', 'token', 'password']
                           for field in fields_to_hide:
                               user_data.pop(field, None)

                           return JsonResponse(user_data)
                       else:
                           return JsonResponse({'error': 401, 'message': 'Not Authorization'}, status=401) 
             except Exception as e :
                response = {
                       'message': 'Error creating user',
                       'error': str(e)
                      }
                return JsonResponse(response, status=400)
         return JsonResponse({
             'status':405,
             'message': 'Invalid request method'}, status=405)
  
     @jwtRequired
     @csrf_exempt  
     def updateProfile(request):
         if request.method == 'POST':
             
             token = request.token
             responseBlackListToken = BlacklistToken.check_and_handle_blacklisted_token(token)
             if responseBlackListToken:
                    return responseBlackListToken
             
             try:
                 uuidUser = request.uuid 

                 name = request.POST.get('name')
                 print("Name from form-data:", request.POST.get('name'))
                 print("Photo from form-data:", request.FILES.get('photo'))

                 if not name:
                     return JsonResponse({'error': 'Name cannot be empty'}, status=400)
     
                 photo_file = request.FILES.get('photo')
     
                 if photo_file:
                     photo_to_save = save_photo(photo_file)
                     if photo_to_save is None:
                         return JsonResponse({'error': 'Failed to save photo'}, status=400)
                 else:
                     photo_to_save = None
     
                 with connection.cursor() as cursor:
                     if photo_to_save:
                         cursor.execute("UPDATE users SET name = %s, photo = %s WHERE uuid = %s",
                                        (name, photo_to_save, uuidUser))
                     else:
                         cursor.execute("UPDATE users SET name = %s WHERE uuid = %s", (name, uuidUser))
     
                     updated_rows = cursor.rowcount
     
                     # Jika berhasil memperbarui profil
                     if updated_rows > 0:
                         return JsonResponse({'message': 'Profile updated successfully', 'status': 200})
                     else:
                         return JsonResponse({'error': 'User not found or no changes made'}, status=404)
     
             except Exception as e:
                 response = {
                     'message': 'Error updating profile',
                     'error': str(e)
                 }
                 return JsonResponse(response, status=400)
     
         return JsonResponse({'error': 'Invalid request method'}, status=405)


     @jwtRequired
     @csrf_exempt  
     def updateUserByUuid(request, uuid):
         if request.method == 'POST':
             
             token = request.token
             responseBlackListToken = BlacklistToken.check_and_handle_blacklisted_token(token)
             if responseBlackListToken:
                    return responseBlackListToken

             try:
                 nik = request.POST.get('nik', None)
                 name = request.POST.get('name')
                 email = request.POST.get('email')
                 phone = request.POST.get('phone')
                 gender = request.POST.get('gender')
                 photo_file = request.FILES.get('photo')
                 birth_date = request.POST.get('birth_date')
                 
                 # Mengolah dan menyimpan file foto jika ada
                 photo_to_save = save_photo(photo_file)
                 
                 with connection.cursor() as cursor:
                     if photo_to_save:
                          cursor.execute(
                              """UPDATE users 
                                 SET nik = %s, name = %s, email = %s, phone = %s, gender = %s, 
                                     birth_date = %s, photo = %s 
                                 WHERE  uuid = %s """,
                                     (nik, name, email, phone, gender, birth_date, photo_to_save, uuid)
                    )
                     else:
                         cursor.execute(
                            """ UPDATE users 
                             SET nik = %s, name = %s, email = %s, phone = %s, gender = %s, 
                                 birth_date = %s 
                             WHERE uuid = %s """,
                          (nik, name, email, phone, gender, birth_date, uuid)
                      )
       
                     updated_rows = cursor.rowcount
     
                     # Jika berhasil memperbarui profil
                     if updated_rows > 0:
                         return JsonResponse({'message': 'User updated successfully', 'status': 200})
                     else:
                         return JsonResponse({'error': 'User not found or no changes made'}, status=404)
     
             except Exception as e:
                 response = {
                     'message': 'Error updating User',
                     'error': str(e)
                 }
                 return JsonResponse(response, status=400)
     
         return JsonResponse({'error': 'Invalid request method'}, status=405)

     # get user by uuid
     @jwtRequired
     @csrf_exempt 
     def getUserByUuid(request, uuid):
         if request.method == 'GET':
             token = request.token
 
             responseBlackListToken = BlacklistToken.check_and_handle_blacklisted_token(token)
             if responseBlackListToken:
                 return responseBlackListToken
     
             try:   
                 with connection.cursor() as cursor:
                     cursor.execute("SELECT * FROM users WHERE uuid = %s", [uuid])
                     user = cursor.fetchone()
     
                     if user:
                         columns = [col[0] for col in cursor.description]
                         user_data = dict(zip(columns, user))
                    
                         #hidden
                         fields_to_hide = ['id', 'uuid', 'token', 'password']
                         for field in fields_to_hide:
                             user_data.pop(field, None)
                         
                         return JsonResponse(user_data, status=200)
     
                     else:

                         return JsonResponse({
                             'status': 404,
                             'message': f'User with UUID {uuid} not found'
                         }, status=404)
     
             except Exception as e:
                 return JsonResponse({
                     'message': 'Error bad request',
                     'error': str(e)
                 }, status=400)
     
         return JsonResponse({'message': 'Invalid request method'}, status=405)


     # get user by role
     @jwtRequired
     @csrf_exempt
     def getSearchUserRoleOrName(request):
         if request.method == 'GET':
             try:    
                 token = request.token
     
                 responseBlackListToken = BlacklistToken.check_and_handle_blacklisted_token(token)
                 if responseBlackListToken:
                     return responseBlackListToken
                 
                 if request.role_user != 'admin':
                     return JsonResponse({
                         'status' : 403,
                         'message': 'Sorry, you don\'t have access'
                     }, status=403)
     
                 # Get search parameters
                 role = request.GET.get('role')
                 name = request.GET.get('name')
     
                 with connection.cursor() as cursor:
                     query = "SELECT * FROM users WHERE 1=1"
                     params = []
     
                     if role:
                         query += " AND role = %s"
                         params.append(role)
                     
                     if name:
                         query += " AND name LIKE %s"
                         params.append(f"%{name}%")
     
                     query += " ORDER BY id ASC" 
     
                     cursor.execute(query, params)
                     columns = [col[0] for col in cursor.description]
                     rows = [dict(zip(columns, row)) for row in cursor.fetchall()]
                     data = list(rows)
                     count = len(data)
                     
                     # Hide sensitive fields
                     fields_to_hide = ['id', 'token', 'password', 'otp']
                     for row in data:
                         for field in fields_to_hide:
                             row.pop(field, None)
     
                     # Count total records with the same filters
                     count_query = "SELECT COUNT(*) FROM users WHERE 1=1"
                     count_params = []


                     # result count role and name
                     if role:
                         count_query += " AND role = %s"
                         count_params.append(role)
     
                     if name:
                         count_query += " AND name LIKE %s"
                         count_params.append(f"%{name}%")
     
                     cursor.execute(count_query, count_params)
                     total_count = cursor.fetchone()[0]
     
                 return JsonResponse({
                     'status': 200,
                     'count': count,
                     'totalCount': total_count,
                     'data': data
                 }, status=200)
             
             except Exception as e:
                 response = {
                     'message': 'Error getting user',
                     'error': str(e)
                 }
                 return JsonResponse(response, status=400)
         
         return JsonResponse({
             'status': 405,
             'message': 'Invalid request method'}, status=405)
     
     
     # delete user
     @jwtRequired
     @csrf_exempt 
     def deleteUserByUuid(request, uuid):
          if request.method == 'DELETE':
              token = request.token
               
              responseBlackListToken = BlacklistToken.check_and_handle_blacklisted_token(token)
              if responseBlackListToken:
                  return responseBlackListToken
               
              try:   
                  with connection.cursor() as cursor:
                      cursor.execute("DELETE FROM users WHERE uuid = %s", [uuid])
                      return JsonResponse({'message' : 'succes delete users', 'status': 200})
              except Exception as e:
                  response = {
                   'message': 'id tidak ada',
                   'error': str(e)
                  }
                  return JsonResponse(response, status=400)
              
    #  logout users
     @jwtRequired
     @csrf_exempt  
     def logOutUser(request):
         if request.method == 'POST':
             try:
                 token = request.token
                 userId = request.user_id

                 if not token:
                        return JsonResponse({'error': 'Token is missing'}, status=400)
                    
                 print(f"ini adalah id anda : {userId}")

                 with connection.cursor() as cursor:
                         
                     cursor.execute("""
                         SELECT COUNT(*) FROM blacklist_token WHERE user_id = %s
                        """, [userId])
                     count = cursor.fetchone()[0]

                     if count > 0: 
                          cursor.execute("""
                        UPDATE blacklist_token 
                        SET token = %s
                        WHERE user_id = %s
                       """, [token, userId])
                          message = 'User updated successfully!'
                     else:
                         cursor.execute("""
                        INSERT INTO blacklist_token (user_id, token) 
                        VALUES (%s, %s)
                        """, [userId, token])
                         message = 'User created successfully!'

                 print(message)
     
                 with connection.cursor() as cursor:
                     cursor.execute("UPDATE users SET token = NULL WHERE id = %s", [userId])
     
                 return JsonResponse({'message': 'Logout Successfully', 'status': 200})
             except Exception as e:
                 response = {
                     'message': 'Terjadi kesalahan',
                     'error': str(e)
                 }
                 return JsonResponse(response, status=400)
         else:
             return JsonResponse({'message': 'Metode permintaan tidak valid'}, status=405)
         
