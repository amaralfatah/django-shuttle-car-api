from django.http import JsonResponse
from django.views import View
from django.db import connection
from django.views.decorators.csrf import csrf_exempt
from datetime import datetime
import json
from my_app.jwt.middleware import jwtRequired
from my_app.helper.generateUuid import Uuid
from my_app.jwt.blacklist_token import BlacklistToken

class VehiclesController(View):
    @jwtRequired
    @csrf_exempt
    def addVehicles(request):
        if request.method == 'POST':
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
                
                data = json.loads(request.body.decode('utf-8'))
                uuid = Uuid.setUuid(request)
                name = data.get('name')
                type = data.get('type')
                plate = data.get('plate')
                capacity = data.get('capacity')
                latitude = data.get('latitude')
                longitude = data.get('longitude')
                last_seen = datetime.now().isoformat()
                # status = data.get('status')
                
                with connection.cursor() as cursor:
                    cursor.execute('INSERT INTO vehicles (uuid, name, type, plate, capacity, latitude, longitude, last_seen, status) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)',
                                   [str(uuid), name, type, plate, capacity, latitude, longitude, last_seen, 1])
                    return JsonResponse({
                        'status' : 200,
                        'message' : 'Vehicles created succesfully'
                        })
                
            except Exception as e:
                 response = {
                'message': 'Error creating vehicle',
                'error': str(e)
             }
            return JsonResponse(response, status=400)
        
        return JsonResponse({'message': 'Invalid request method'}, status=405)

    @jwtRequired
    @csrf_exempt
    def updateVehiclesByUuid(request, uuid):
        if request.method == 'PUT':
            try:
                token = request.token
    
                # Check if token is blacklisted
                responseBlackListToken = BlacklistToken.check_and_handle_blacklisted_token(token)
                if responseBlackListToken:
                    return responseBlackListToken
                
    
                data = json.loads(request.body.decode('utf-8'))
    
                # Get updated values from the request data
                name = data.get('name')
                type = data.get('type')
                plate = data.get('plate')
                capacity = data.get('capacity')
                latitude = data.get('latitude')
                longitude = data.get('longitude')
                last_seen = datetime.now().isoformat()
                status = data.get('status')
    

                with connection.cursor() as cursor:
                    cursor.execute('''
                        UPDATE vehicles
                        SET name = %s, type = %s, plate = %s, capacity = %s, latitude = %s, longitude = %s, last_seen = %s, status = %s
                        WHERE uuid = %s
                    ''', [name, type, plate, capacity, latitude, longitude, last_seen, status, uuid])
    
                    return JsonResponse({
                        'status' : 200,
                        'message': 'Vehicle updated successfully'
                          })
    
            except Exception as e:
                response = {
                    'message': 'Error update vehicle',
                    'error': str(e)
                }
                return JsonResponse(response, status=400)
    
        return JsonResponse({'message': 'Invalid request method'}, status=405)
    

    @jwtRequired
    @staticmethod
    @csrf_exempt
    def getVehicles(request):
        if request.method == 'GET':
            try:
                token = request.token

                responseBlackListToken = BlacklistToken.check_and_handle_blacklisted_token(token)
                if responseBlackListToken:
                    return responseBlackListToken

                if request.role_user != 'admin':
                    return JsonResponse({
                        "status": 403,
                        "message": "Sorry, you do not have access"
                    }, status=403)
                
                page = int(request.GET.get('page', 1))
                limit = int(request.GET.get('limit')) 

                offset = (page - 1) * limit

                if page <= 0:
                   return JsonResponse({'status': 404, 'message': 'Page does not exist'}, status=404)
    
                with connection.cursor() as cursor:
                    cursor.execute(f"SELECT * FROM vehicles ORDER BY id ASC LIMIT {limit} OFFSET {offset}")
                    columns = [col[0] for col in cursor.description]
                    rows = [dict(zip(columns, row)) for row in cursor.fetchall()]
                    data = list(rows)
                    count = len(data)

                    cursor.execute("SELECT COUNT(*) FROM vehicles")
                    total_count = cursor.fetchone()[0]

                    #hidden
                    fields_to_hide = ['id']
                    for row in data:
                        for field in fields_to_hide:
                               row.pop(field, None) 

                return JsonResponse({
                    'status' : 200,
                    'count' : count,
                    'totalCount' : total_count,
                    'data' : data})
            
            except Exception as e:
               response = {
                    'message': 'Error getData vehicle',
                    'error': str(e)
              }
            return JsonResponse(response, status=400)
        
        return JsonResponse({
            'message': 'Invalid request method', 
            'response' : 405}
            , status=405)
    
    @jwtRequired
    @staticmethod
    @csrf_exempt
    def getSearchVehiclesByName(request):
        if request.method == 'GET':
            try:
                token = request.token
    

                responseBlackListToken = BlacklistToken.check_and_handle_blacklisted_token(token)
                if responseBlackListToken:
                    return responseBlackListToken

                if request.role_user != 'admin':
                    return JsonResponse({
                        "status": 403,
                        "message": "Sorry, you do not have access"
                    }, status=403)
                
                name = request.GET.get('name') 
                
                with connection.cursor() as cursor:
                    query = "SELECT * FROM vehicles WHERE 1=1"  
                    params = []
    
                    if name:
                        query += " AND name LIKE %s"
                        params.append(f"%{name}%")
    

                    cursor.execute(query, params)
                    columns = [col[0] for col in cursor.description]
                    rows = [dict(zip(columns, row)) for row in cursor.fetchall()]
                    data = list(rows)
                    count = len(data)
    
                    # Get total count of vehicles (with same filter if applied)
                    count_query = "SELECT COUNT(*) FROM vehicles WHERE 1=1"
                    count_params = []
    
                    if name:
                        count_query += " AND name LIKE %s"
                        count_params.append(f"%{name}%")
    
                    cursor.execute(count_query, count_params)
                    total_count = cursor.fetchone()[0]
    
                    # Hide sensitive fields if any
                    fields_to_hide = ['id']
                    for row in data:
                        for field in fields_to_hide:
                            row.pop(field, None)
    
                return JsonResponse({
                    'status': 200,
                    'count': count,
                    'totalCount': total_count,
                    'data': data
                }, status=200)
    
            except Exception as e:
                response = {
                    'message': 'Error getting vehicle data',
                    'error': str(e)
                }
                return JsonResponse(response, status=400)
    
        return JsonResponse({
            'message': 'Invalid request method',
            'status': 405
        }, status=405)

    
    
    #delete vehicles
    @jwtRequired
    @csrf_exempt
    def deleteVehiclesByUuid(request, uuid):
        if request.method == 'DELETE':
           try:
              
              token = request.token  
              responseBlackListToken = BlacklistToken.check_and_handle_blacklisted_token(token)
              if responseBlackListToken:
                  return responseBlackListToken
              
              if request.role_user != 'admin':
                  return JsonResponse({
                      "status": 403,
                      "message": "Sorry, you do not have access"
                  }, status=403)
              
              with connection.cursor() as cursor:
                  cursor.execute("DELETE FROM vehicles WHERE uuid = %s", [uuid])
                  return JsonResponse({
                      'status' : 200,
                      'message' : 'succes delete vehicle',
                    })
           except Exception as e:
                response = {
                 'message': 'id tidak ada',
                 'error': str(e)
                }
                return JsonResponse(response, status = 400)