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
    @staticmethod
    @csrf_exempt
    def addVehicles(request):
        if request.method == 'POST':
            try:

                token = request.token

                responseBlackListToken = BlacklistToken.check_and_handle_blacklisted_token(token)
                if responseBlackListToken:
                    return responseBlackListToken
                
                data = json.loads(request.body.decode('utf-8'))
                uuid = Uuid.setUuid(request)
                name = data.get('name')
                type = data.get('type')
                plate = data.get('plate')
                latitude = data.get('latitude')
                longitude = data.get('longitude')
                last_seen = datetime.now().isoformat()
                status = data.get('status')
                
                with connection.cursor() as cursor:
                    cursor.execute('INSERT INTO vehicles (uuid, name, type, plate, latitude, longitude, last_seen, status) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)',
                                   [str(uuid), name, type, plate, latitude, longitude, last_seen, status])
                    return JsonResponse({'message' : 'Vehicles created succesfully'})
                
            except Exception as e:
                 response = {
                'message': 'Error creating vehicle',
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
                                
                with connection.cursor() as cursor:
                    cursor.execute('SELECT * FROM vehicles')
                    columns = [col[0] for col in cursor.description]
                    rows = [dict(zip(columns, row)) for row in cursor.fetchall()]   
                    data = rows  
                    count = len(data) 
                return JsonResponse({'message' : 'Berhasil', 'response' : 200, 'count': count, 'data' : data}, status=200)
            except Exception as e:
               response = {
                    'message': 'Error creating vehicle',
                    'error': str(e)
              }
            return JsonResponse(response, status=400)
        
        return JsonResponse({'message': 'Invalid request method'}, status=405)
    
    #delete vehicles
    @jwtRequired
    @staticmethod
    @csrf_exempt
    def deleteVehiclesByUuid(request, uuid):
        if request.method == 'DELETE':
           try:
              
              token = request.token  
              responseBlackListToken = BlacklistToken.check_and_handle_blacklisted_token(token)
              if responseBlackListToken:
                  return responseBlackListToken
              
              with connection.cursor() as cursor:
                  cursor.execute("DELETE FROM vehicles WHERE uuid = %s", [uuid])
                  return JsonResponse({'message' : 'succes delete trip', 'status': 200})
           except Exception as e:
                response = {
                 'message': 'id tidak ada',
                 'error': str(e)
                }
                return JsonResponse(response, status = 400)