from django.http import JsonResponse
from django.views import View
from django.db import connection
from django.views.decorators.csrf import csrf_exempt
import json
from django.utils.decorators import method_decorator
from datetime import datetime
from my_app.jwt.middleware import jwtRequired
from my_app.helper.generateUuid import Uuid
from my_app.jwt.blacklist_token import BlacklistToken 


@method_decorator(csrf_exempt, name='dispatch')
class VehicleRiderController(View):
    @jwtRequired
    @csrf_exempt
    def addVehicleRider(request):
        if request.method == 'POST':
            try:
                token = request.token
    
                responseBlackListToken = BlacklistToken.check_and_handle_blacklisted_token(token)
                if responseBlackListToken:
                    return responseBlackListToken
    
                data = json.loads(request.body.decode('utf-8'))
                uuid = Uuid.setUuid(request)
                users_id = data.get('users_id')
                vehicles_id = data.get('vehicles_id')
    
                if not users_id or not vehicles_id:
                    return JsonResponse({
                        'status': 400,
                        'message': 'user_id and vehicle_id are required.'
                    }, status=400)
    
                # Insert data into vehicles_rider table
                with connection.cursor() as cursor:
                    cursor.execute('''
                        INSERT INTO vehicles_rider (uuid, users_id, vehicles_id)
                        VALUES (%s, %s, %s)
                    ''', [str(uuid), users_id, vehicles_id])
    
                # Return success response
                return JsonResponse({
                    'status': 200,
                    'message': 'Vehicle rider created successfully'
                })
    
            except Exception as e:
                return JsonResponse({
                    'message': 'Error creating vehicle rider',
                    'error': str(e)
                }, status=400)
    
        # Handle invalid request methods
        return JsonResponse({'message': 'Invalid request method'}, status=405)

    

    @jwtRequired
    @csrf_exempt
    def getVehicleRider(request):
        if request.method == 'GET':
            try:
                token = request.token
    
                responseBlackListToken = BlacklistToken.check_and_handle_blacklisted_token(token)
                if responseBlackListToken:
                    return responseBlackListToken
    
                page = int(request.GET.get('page', 1))
                limit = int(request.GET.get('limit', 10))  # Set default limit to 10
                offset = (page - 1) * limit
    
                if page <= 0:
                    return JsonResponse({'status': 404, 'message': 'Page does not exist'}, status=404)
    
                with connection.cursor() as cursor:
                    # Query untuk mendapatkan data dari vehicles_rider, vehicles, dan users
                    cursor.execute('''
                        SELECT 
                            vr.uuid AS vehicle_rider_uuid,
                            v.name AS vehicle_name, v.type AS vehicle_type, v.plate AS vehicle_plate, 
                            v.capacity AS vehicle_capacity, v.latitude AS vehicle_latitude, 
                            v.longitude AS vehicle_longitude, v.last_seen AS vehicle_last_seen, 
                            v.status AS vehicle_status, 
                            u.uuid AS user_uuid, u.name AS user_name, u.email AS user_email, 
                            u.phone AS user_phone, u.gender AS user_gender
                        FROM vehicles_rider vr
                        JOIN vehicles v ON vr.vehicles_id = v.id
                        JOIN users u ON vr.users_id = u.id
                        ORDER BY vr.id ASC
                        LIMIT %s OFFSET %s
                    ''', [limit, offset])
    
                    # Ambil hasil query
                    rows = cursor.fetchall()
    
                    if not rows:
                        return JsonResponse({
                            'status': 404,
                            'message': 'No data found'
                        }, status=404)
                    count = len(rows)
    
                    # Struktur JSON untuk semua data
                    data_list = []
                    for row in rows:
                        data_list.append({
                            "uuid": row[0],  # vehicle_rider_uuid
                            "vehicles": {
                                "name": row[1],  # vehicle_name
                                "type": row[2],  # vehicle_type
                                "plate": row[3],  # vehicle_plate
                                "capacity": row[4],  # vehicle_capacity
                                "latitude": str(row[5]),  # vehicle_latitude
                                "longitude": str(row[6]),  # vehicle_longitude
                                "last_seen": row[7],  # vehicle_last_seen
                                "status": row[8],
                            "users": {
                                "uuid": row[9],  # user_uuid
                                "name": row[10],  # user_name
                                "email": row[11],  # user_email
                                "phone": row[12],  # user_phone
                                "gender": row[13]  # user_gender
                            } # vehicle_status
                            },
                          
                        })
    
                    # Hitung total data
                    cursor.execute('SELECT COUNT(*) FROM vehicles_rider')
                    total_count = cursor.fetchone()[0]
    
                return JsonResponse({
                    'status': 200,
                    'count': count,
                    'totalCount': total_count,
                    'data': data_list
                })
    
            except Exception as e:
                return JsonResponse({
                    'message': 'Error fetching vehicle and user data',
                    'error': str(e)
                }, status=400)
    
        return JsonResponse({
            'message': 'Invalid request method',
            'status': 405
        }, status=405)

    @jwtRequired
    @csrf_exempt
    def updateVehiclesRiderByUuid(request, uuid):
        if request.method == 'PUT':
            try:
                token = request.token
    
                responseBlackListToken = BlacklistToken.check_and_handle_blacklisted_token(token)
                if responseBlackListToken:
                    return responseBlackListToken
    
                data = json.loads(request.body.decode('utf-8'))
                users_id = data.get('users_id')
                vehicles_id = data.get('vehicles_id')
    
                if users_id is None or vehicles_id is None:
                    return JsonResponse({
                        'status': 400,
                        'message': 'users_id and vehicles_id are required.'
                    }, status=400)
    
                with connection.cursor() as cursor:
                    cursor.execute('''
                        UPDATE vehicles_rider
                        SET users_id = %s, vehicles_id = %s
                        WHERE uuid = %s
                    ''', [users_id, vehicles_id, uuid])
    
                    if cursor.rowcount == 0:
                        return JsonResponse({
                            'status': 404,
                            'message': 'Vehicle rider not found.'
                        }, status=404)
    
                return JsonResponse({
                    'status': 200,
                    'message': 'Vehicle rider updated successfully'
                })
    
            except Exception as e:
                response = {
                    'message': 'Error updating vehicle rider',
                    'error': str(e)
                }
                return JsonResponse(response, status=400)
    
        return JsonResponse({'message': 'Invalid request method'}, status=405)


    #delete vehicles
    @jwtRequired
    @csrf_exempt
    def deleteVehiclesRiderByUuid(request, uuid):
        if request.method == 'DELETE':
           try:
              
              token = request.token  
              responseBlackListToken = BlacklistToken.check_and_handle_blacklisted_token(token)
              if responseBlackListToken:
                  return responseBlackListToken
              
              with connection.cursor() as cursor:
                  cursor.execute("DELETE FROM vehicles_rider WHERE uuid = %s", [uuid])
                  return JsonResponse({
                      'status' : 200,
                      'message' : 'succes delete vehicles_rider',
                    })
           except Exception as e:
                response = {
                 'message': 'id tidak ada',
                 'error': str(e)
                }
                return JsonResponse(response, status = 400)