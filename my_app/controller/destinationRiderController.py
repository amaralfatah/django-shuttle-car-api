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
class DestinationRiderController(View):
    @jwtRequired
    @csrf_exempt
    def addDestinationRider(request):
        if request.method == 'POST':
            try:
                token = request.token
    
                responseBlackListToken = BlacklistToken.check_and_handle_blacklisted_token(token)
                if responseBlackListToken:
                    return responseBlackListToken
                
                data = json.loads(request.body.decode('utf-8'))
                uuid = Uuid.setUuid(request)
                trips_uuid = data.get('trips_uuid')
                vehicles_rider_uuid = data.get('vehicles_rider_uuid')
    
                with connection.cursor() as cursor:
                    cursor.execute('INSERT INTO destination_rider (uuid, trips_uuid, vehicles_rider_uuid) VALUES (%s, %s, %s)',
                                   [str(uuid), trips_uuid, vehicles_rider_uuid])
                    return JsonResponse({
                        'status': 200,
                        'message': 'Destination rider created successfully'
                    })
    
            except Exception as e:
                response = {
                    'message': 'Error creating destination rider',
                    'error': str(e)
                }
                return JsonResponse(response, status=400)
        
        return JsonResponse({'message': 'Invalid request method'}, status=405)


    @jwtRequired
    @csrf_exempt
    def getDestinationRider(request):
        if request.method == 'GET':
            try:
                token = request.token
    
                # Check if the token is blacklisted
                responseBlackListToken = BlacklistToken.check_and_handle_blacklisted_token(token)
                if responseBlackListToken:
                    return responseBlackListToken
                
                page = int(request.GET.get('page', 1))
                limit = int(request.GET.get('limit', 10))  # Default limit to 10 if not provided
    
                offset = (page - 1) * limit
    
                if page <= 0:
                    return JsonResponse({
                        'status': 404,
                        'message': 'Page does not exist'
                        }, status=404)
    
                with connection.cursor() as cursor:
                    query = """
                        SELECT dr.uuid AS destination_uuid, dr.trips_uuid, dr.vehicles_rider_uuid,
                               t.uuid AS trip_uuid, t.origin_name, t.dest_name, t.date, t.status AS trip_status,
                               vr.uuid AS vehicles_rider_uuid, vr.users_uuid, vr.vehicles_uuid,
                               v.name AS vehicle_name, v.type AS vehicle_type, v.plate AS vehicle_plate, v.capacity,
                               v.latitude AS vehicle_latitude, v.longitude AS vehicle_longitude, v.last_seen, v.status AS vehicle_status,
                               u.uuid AS user_uuid, u.name AS user_name, u.email AS user_email, u.phone AS user_phone, u.gender AS user_gender, u.photo AS user_photo, u.role AS user_role
                        FROM destination_rider dr
                        LEFT JOIN trips t ON dr.trips_uuid = t.uuid
                        LEFT JOIN vehicles_rider vr ON dr.vehicles_rider_uuid = vr.uuid
                        LEFT JOIN vehicles v ON vr.vehicles_uuid = v.uuid
                        LEFT JOIN users u ON vr.users_uuid = u.uuid
                        ORDER BY dr.uuid ASC
                        LIMIT %s OFFSET %s
                    """
                    cursor.execute(query, [limit, offset])
                    columns = [col[0] for col in cursor.description]
                    rows = cursor.fetchall()
    
                    data = []
                    for row in rows:
                        row_dict = dict(zip(columns, row))
                        # Structure the response for vehicles_rider and trips
                        data.append({
                            "uuid": row_dict["destination_uuid"],
                            "trips": {
                                "uuid": row_dict["trip_uuid"],
                                "origin_name": row_dict["origin_name"],
                                "dest_name": row_dict["dest_name"],
                                "date": row_dict["date"],
                                "status": row_dict["trip_status"]
                            } if row_dict["trip_uuid"] else None,
                            "vehicles_rider": {
                                "vehicles": {
                                    "uuid": row_dict["vehicles_rider_uuid"],
                                    "name": row_dict["vehicle_name"],
                                    "type": row_dict["vehicle_type"],
                                    "plate": row_dict["vehicle_plate"],
                                    "capacity": row_dict["capacity"],
                                    "latitude": row_dict["vehicle_latitude"],
                                    "longitude": row_dict["vehicle_longitude"],
                                    "last_seen": row_dict["last_seen"],
                                    "status": row_dict["vehicle_status"]
                                },
                                "users": {
                                    "uuid": row_dict["user_uuid"],
                                    "name": row_dict["user_name"],
                                    "email": row_dict["user_email"],
                                    "phone": row_dict["user_phone"],
                                    "gender": row_dict["user_gender"],
                                    "photo": row_dict["user_photo"],
                                    "role": row_dict["user_role"],

                                }
                            } if row_dict["vehicles_rider_uuid"] else None
                        })
    
                    # Get the total count of destination_rider records
                    cursor.execute("SELECT COUNT(*) FROM destination_rider")
                    total_count = cursor.fetchone()[0]
    
                return JsonResponse({
                    'status': 200,
                    'count': len(data),
                    'totalCount': total_count,
                    'data': data
                })
    
            except Exception as e:
                response = {
                    'message': 'Error getting destinationRider data',
                    'error': str(e)
                }
                return JsonResponse(response, status=400)
    
        return JsonResponse({
            'message': 'Invalid request method', 
            'status': 405
        }, status=405)


    #update    
    @jwtRequired
    @csrf_exempt
    def updateDestinationRiderByUuid(request, uuid):
        if request.method == 'PUT':
            try:
                token = request.token
    
                responseBlackListToken = BlacklistToken.check_and_handle_blacklisted_token(token)
                if responseBlackListToken:
                    return responseBlackListToken
    
                data = json.loads(request.body.decode('utf-8'))
                trips_uuid = data.get('trips_uuid')
                vehicles_rider_uuid = data.get('vehicles_rider_uuid')
    
                if trips_uuid is None or vehicles_rider_uuid is None:
                    return JsonResponse({
                        'status': 400,
                        'message': 'trips_uuid and vehicles_rider_uuid are required.'
                    }, status=400)
    
                with connection.cursor() as cursor:
                    cursor.execute('''
                        UPDATE destination_rider
                        SET trips_uuid = %s, vehicles_rider_uuid = %s
                        WHERE uuid = %s
                    ''', [trips_uuid, vehicles_rider_uuid, uuid])
    
                    if cursor.rowcount == 0:
                        return JsonResponse({
                            'status': 404,
                            'message': 'DestinationRider not found.'
                        }, status=404)
    
                return JsonResponse({
                    'status': 200,
                    'message': 'DestinationRider updated successfully'
                })
    
            except Exception as e:
                response = {
                    'message': 'Error updating DestinationRider',
                    'error': str(e)
                }
                return JsonResponse(response, status=400)
    
        return JsonResponse({'message': 'Invalid request method'}, status=405)



    # delete user
    @jwtRequired
    @csrf_exempt 
    def deleteDestinationRiderByUuid(request, uuid):
         if request.method == 'DELETE':
             token = request.token
              
             responseBlackListToken = BlacklistToken.check_and_handle_blacklisted_token(token)
             if responseBlackListToken:
                 return responseBlackListToken
              
             try:   
                 with connection.cursor() as cursor:
                     cursor.execute("DELETE FROM destination_rider WHERE uuid = %s", [uuid])
                     return JsonResponse({'message' : 'succes delete destinationRider', 'status': 200})
             except Exception as e:
                 response = {
                  'message': 'uuid tidak ada',
                  'error': str(e)
                 }
                 return JsonResponse(response, status=400)
    