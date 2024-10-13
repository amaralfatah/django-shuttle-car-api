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
                users_uuid = data.get('users_uuid')
                vehicles_uuid = data.get('vehicles_uuid')
    
                if not users_uuid or not vehicles_uuid:
                    return JsonResponse({
                        'status': 400,
                        'message': 'user_uuid and vehicle_uuid are required.'
                    }, status=400)
    
                # Insert data into vehicles_rider table
                with connection.cursor() as cursor:
                    cursor.execute('''
                        INSERT INTO vehicles_rider (uuid, users_uuid, vehicles_uuid)
                        VALUES (%s, %s, %s)
                    ''', [str(uuid), users_uuid, vehicles_uuid])
    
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
                            v.uuid AS vehicle_uuid,  
                            v.name AS vehicle_name, 
                            v.type AS vehicle_type, 
                            v.plate AS vehicle_plate, 
                            v.capacity AS vehicle_capacity, 
                            v.latitude AS vehicle_latitude, 
                            v.longitude AS vehicle_longitude, 
                            v.last_seen AS vehicle_last_seen, 
                            v.status AS vehicle_status, 
                            u.uuid AS user_uuid, 
                            u.name AS user_name, 
                            u.email AS user_email, 
                            u.phone AS user_phone, 
                            u.gender AS user_gender, 
                            u.photo AS user_photo, 
                            u.role AS role_user
                        FROM vehicles_rider vr
                        JOIN vehicles v ON vr.vehicles_uuid = v.uuid
                        JOIN users u ON vr.users_uuid = u.uuid
                        ORDER BY vr.uuid ASC
                        LIMIT %s OFFSET %s
                    ''', [limit, offset])
    
                    # Ambil hasil query
                    rows = cursor.fetchall()
    
                    if not rows:
                        return JsonResponse({'status': 404, 'message': 'No data found'}, status=404)
                    count = len(rows)
    
                    # Struktur JSON untuk semua data
                    data_list = []
                    for row in rows:
                        data_list.append({
                            "uuid": row[0],  # vehicle_rider_uuid
                            "vehicles": {
                                "uuid": row[1],
                                "name": row[2],
                                "type": row[3],
                                "plate": row[4],
                                "capacity": row[5],
                                "latitude": str(row[6]),
                                "longitude": str(row[7]),
                                "last_seen": row[8],
                                "status": row[9],
                            },
                            "users": {
                                "uuid": row[10],
                                "name": row[11],
                                "email": row[12],
                                "phone": row[13],
                                "gender": row[14],
                                "photo": row[15],
                                "role": row[16],
                            }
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
    def getVehicleRiderByUserUuid(request):
        if request.method == 'GET':
            try:
                token = request.token
                uuidUser = request.uuid 
                print(f"ini uuid user anda ${uuidUser}")
    
                responseBlackListToken = BlacklistToken.check_and_handle_blacklisted_token(token)
                if responseBlackListToken:
                    return responseBlackListToken
                
                if request.role_user == 'user':
                    return JsonResponse({
                        'status' : 403,
                        'message': 'sorry you dont have access'
                        }, status=403)
    
                page = int(request.GET.get('page', 1))
                limit = int(request.GET.get('limit', 10))  # Set default limit to 10
                offset = (page - 1) * limit
    
                if page <= 0:
                    return JsonResponse({'status': 404, 'message': 'Page does not exist'}, status=404)
    
                with connection.cursor() as cursor:
                    # Kueri untuk mendapatkan data berdasarkan uuid_user
                    cursor.execute('''
                        SELECT 
                            vr.uuid AS vehicle_rider_uuid,
                            v.uuid AS vehicle_uuid,  
                            v.name AS vehicle_name, 
                            v.type AS vehicle_type, 
                            v.plate AS vehicle_plate, 
                            v.capacity AS vehicle_capacity, 
                            v.latitude AS vehicle_latitude, 
                            v.longitude AS vehicle_longitude, 
                            v.last_seen AS vehicle_last_seen, 
                            v.status AS vehicle_status, 
                            u.uuid AS user_uuid, 
                            u.name AS user_name, 
                            u.email AS user_email, 
                            u.phone AS user_phone, 
                            u.gender AS user_gender, 
                            u.photo AS user_photo, 
                            u.role AS role_user
                        FROM vehicles_rider vr
                        JOIN vehicles v ON vr.vehicles_uuid = v.uuid
                        JOIN users u ON vr.users_uuid = u.uuid
                        WHERE u.uuid = %s 
                        ORDER BY vr.uuid ASC
                        LIMIT %s OFFSET %s
                    ''', [uuidUser, limit, offset])
    
                    rows = cursor.fetchall()
    
                    if not rows:
                        return JsonResponse({'status': 404, 'message': 'No data found'}, status=404)
    
                    data_list = []
                    for row in rows:
                        data_list.append({
                            "uuid": row[0],  
                            "vehicles": {
                                "uuid": row[1],
                                "name": row[2],
                                "type": row[3],
                                "plate": row[4],
                                "capacity": row[5],
                                "latitude": str(row[6]),
                                "longitude": str(row[7]),
                                "last_seen": row[8],
                                "status": row[9],
                            },
                            "users": {
                                "uuid": row[10],
                                "name": row[11],
                                "email": row[12],
                                "phone": row[13],
                                "gender": row[14],
                                "photo": row[15],
                                "role": row[16],
                            }
                        })
    
                    # Hitung total data
                    cursor.execute('SELECT COUNT(*) FROM vehicles_rider WHERE users_uuid = %s', [uuidUser])
                    total_count = cursor.fetchone()[0]
    
                return JsonResponse({
                    'status': 200,
                    'message': 'succes',
                    'count': len(data_list),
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
    
                # Memperbaiki cara mengambil user_data
                vehicle_data = data.get('vehicles', {})
                user_data = data.get('users', {})    
    
                # Ambil UUID dari objek yang benar
                vehicle_uuid = vehicle_data.get('uuid')
                user_uuid = user_data.get('uuid')    
    
                # Validasi UUID
                if not vehicle_uuid or not user_uuid:
                    return JsonResponse({
                        'status': 400,
                        'message': 'Vehicle UUID and User UUID are required.'
                    }, status=400)    
    
                with connection.cursor() as cursor:
                    cursor.execute('''
                        UPDATE vehicles
                        SET name = %s, type = %s, plate = %s, capacity = %s, latitude = %s, longitude = %s, last_seen = %s, status = %s
                        WHERE uuid = %s
                    ''', [
                        vehicle_data.get('name'),
                        vehicle_data.get('type'),
                        vehicle_data.get('plate'),
                        vehicle_data.get('capacity'),
                        vehicle_data.get('latitude'),
                        vehicle_data.get('longitude'),
                        vehicle_data.get('last_seen'),
                        vehicle_data.get('status'),
                        vehicle_uuid
                    ])    
    
                    cursor.execute('''
                        UPDATE users
                        SET role = %s
                        WHERE uuid = %s
                    ''', [
                        user_data.get('role'),
                        user_uuid
                    ])    
    
                    cursor.execute('''
                        UPDATE vehicles_rider
                        SET vehicles_uuid = %s, users_uuid = %s
                        WHERE uuid = %s    
                    ''', [vehicle_uuid, user_uuid, uuid])    
    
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