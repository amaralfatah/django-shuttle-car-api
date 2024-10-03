from django.http import JsonResponse
from django.views import View
from django.db import connection
from django.views.decorators.csrf import csrf_exempt
import json
from my_app.helper.generateUuid import Uuid
from my_app.jwt.middleware import jwtRequired
from my_app.jwt.blacklist_token import BlacklistToken

class OfficeController(View):
    @jwtRequired
    @staticmethod
    @csrf_exempt
    def addOffice(request):
        if request.method == 'POST':
            try:
                token = request.token

                responseBlackListToken = BlacklistToken.check_and_handle_blacklisted_token(token)
                if responseBlackListToken:
                    return responseBlackListToken
                
                if request.status_user != 'admin':
                    return JsonResponse({
                            "status": 403,
                            "message": "maaf kamu tidak memiliki akses"
                        }, status=403)

                data = json.loads(request.body.decode('utf-8'))
                uuid = Uuid.setUuid(request)
                name = data.get('name')
                latitude = data.get('latitude')
                longitude = data.get('longitude')

                with connection.cursor() as cursor:
                    cursor.execute("INSERT INTO offices (uuid, name, latitude, longitude) VALUES (%s, %s, %s, %s)",
                                   [str(uuid), name, latitude, longitude])

                return JsonResponse({'message': 'Office created successfully'})

            except Exception as e:
                response = {
                    'status':400,
                    'message': 'Error adding office',
                    'error': str(e)
                }
                return JsonResponse(response, status=400)

        else:
            return JsonResponse({
                'status':405,
                'message': 'Invalid request method'}, status=405)
         
    @jwtRequired       
    @staticmethod
    @csrf_exempt      
    def getOffice(request):
        if request.method == 'GET':
            try:

                token = request.token

                responseBlackListToken = BlacklistToken.check_and_handle_blacklisted_token(token)
                if responseBlackListToken:
                    return responseBlackListToken
                
                if request.role_user != 'admin':
                        return JsonResponse({
                            "status": 403,
                            "message": "maaf kamu tidak memiliki akses"
                        }, status=403)
                
                page = int(request.GET.get('page', 1))
                limit = int(request.GET.get('limit')) 

                offset = (page - 1) * limit

                if page <= 0:
                   return JsonResponse({'status': 404, 'message': 'Page does not exist'}, status=404)
    
                with connection.cursor() as cursor:
                    cursor.execute(f"SELECT * FROM offices ORDER BY id ASC LIMIT {limit} OFFSET {offset}")
                    columns = [col[0] for col in cursor.description]
                    rows = [dict(zip(columns, row)) for row in cursor.fetchall()]
                    data = list(rows)
                    count = len(data)

                    cursor.execute("SELECT COUNT(*) FROM offices")
                    total_count = cursor.fetchone()[0]

                    #hidden
                    fields_to_hide = ['id']
                    for row in data:
                        for field in fields_to_hide:
                               row.pop(field, None) 
                    return JsonResponse(list(rows), safe=False)
            
                return JsonResponse({
                     'status' : 200,
                     'count' : count,
                     'totalCount' : total_count,
                     'data' : data})
            
            except Exception as e:
               response = {
                 'status':400,
                 'message': 'Error get office',
                 'error': str(e)
                }
               return JsonResponse(response, status = 400)   
            
    @jwtRequired
    @staticmethod
    @csrf_exempt
    def updateOffice(request,uuid):
        if request.method == 'PUT':
            try:
                token = request.token

                responseBlackListToken = BlacklistToken.check_and_handle_blacklisted_token(token)
                if responseBlackListToken:
                    return responseBlackListToken
                
                if request.status_user != 'admin':
                     return JsonResponse({
                         "status": 403,
                         "message": "maaf kamu tidak memiliki akses"
                     }, status=403)
                
                data = json.loads(request.body.decode('utf-8'))
                name = data.get('name')
                latitude = data.get('latitude')
                longitude = data.get('longitude')

                with connection.cursor() as cursor:
                    cursor.execute("UPDATE offices SET name = %s, latitude = %s, longitude = %s WHERE uuid = %s",
                                   [name, latitude, longitude, uuid])

                return JsonResponse({'message': 'Office created successfully!'})
            except Exception as e:
                response = {
                    'message': 'Error updating office',
                    'error': str(e)
                }
                return JsonResponse(response, status=400)
        else:
            return JsonResponse({'message': 'Invalid request method'}, status=405)
   
    @jwtRequired  
    @staticmethod
    @csrf_exempt
    def deleteOffice(request, uuid):
        if request.method == 'DELETE':
            try:
             
             token = request.token

             responseBlackListToken = BlacklistToken.check_and_handle_blacklisted_token(token)
             if responseBlackListToken:
                 return responseBlackListToken
             
             if request.status_user != 'admin':
                    return JsonResponse({
                        "status": 403,
                        "message": "maaf kamu tidak memiliki akses"
                    }, status=403)

             with connection.cursor() as cursor:
                cursor.execute("DELETE FROM offices WHERE uuid = %s", [uuid])
                return JsonResponse({'message' : 'succes delete office', 'status': 200})
            except Exception as e:
                response = {
                       'status':400,
                       'message': 'uuid tidak ada',
                       'error': str(e)
                      }
                return JsonResponse(response, status=400)