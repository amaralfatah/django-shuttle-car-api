from django.http import JsonResponse
from django.views import View
from django.db import connection
from django.views.decorators.csrf import csrf_exempt
import json
from datetime import datetime
from my_app.jwt.middleware import jwtRequired
from my_app.helper.generateUuid import Uuid
from my_app.jwt.blacklist_token import BlacklistToken 

class TripsController(View):
    @jwtRequired
    # @staticmethod
    @csrf_exempt
    def addTrips(request):
        if request.method == 'POST':
            try:
                token = request.token

                responseBlackListToken = BlacklistToken.check_and_handle_blacklisted_token(token)
                if responseBlackListToken:
                   return responseBlackListToken
                
                data = json.loads(request.body.decode('utf-8'))
                uuid = Uuid.setUuid(request)
                vehicle_id = data.get('vehicle_id')
                user_id = data.get('user_id')
                date = datetime.now().isoformat()
                origin_name = data.get('originName')
                origin_lat = data.get('originLat')
                origin_long = data.get('originLong')
                dest_name = data.get('destName')
                dest_lat = data.get('destLat')
                dest_long = data.get('destLong')
                status = data.get('status')
        
                with connection.cursor() as cursor:
                        cursor.execute('INSERT INTO trips (uuid, vehicle_id, user_id, date, origin_name, origin_lat, origin_long, dest_name, dest_lat, dest_long, status) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)',
                                       [str(uuid), vehicle_id, user_id, date, origin_name, origin_lat, origin_long, dest_name, dest_lat, dest_long, status])
                    
                return JsonResponse({'message': 'Trip added successfully'}, status=201)
            except Exception as e:
                        response = {
                    'message': 'Error creating trip',
                    'error': str(e)
            }
            return JsonResponse(response, status=400)
        return JsonResponse({
            'status':405,
            'message': 'Invalid request method'}, status=405)

    @jwtRequired
    @staticmethod
    @csrf_exempt
    def getTrips(request):
        if request.method == 'GET':
            try:
                token = request.token
                
                responseBlackListToken = BlacklistToken.check_and_handle_blacklisted_token(token)
                if responseBlackListToken:
                    return responseBlackListToken
                  
                page = int(request.GET.get('page', 1))
                limit = int(request.GET.get('limit', 10))  # Default limit jika tidak disediakan
    
                # Perhitungan offset
                offset = (page - 1) * limit
    
                if page <= 0:
                   return JsonResponse({'status': 404, 'message': 'Page tidak ada'}, status=404)
    
                with connection.cursor() as cursor:
                    cursor.execute(f"""
                        SELECT 
                            vehicles.uuid AS vehicle_uuid,
                            vehicles.name, 
                            vehicles.type, 
                            vehicles.plate, 
                            vehicles.latitude, 
                            vehicles.longitude, 
                            vehicles.last_seen, 
                            vehicles.status,
                            users.uuid AS drivers_uuid, 
                            users.nik, 
                            users.name AS user_name, 
                            users.email, 
                            users.birth_date, 
                            users.role,
                            users.photo, 
                            trips.id AS trip_id,
                            trips.uuid AS trip_uuid,
                            trips.date, 
                            trips.origin_name, 
                            trips.origin_lat, 
                            trips.origin_long, 
                            trips.dest_name, 
                            trips.dest_lat, 
                            trips.dest_long,
                            pickup_point.id AS pickup_id,
                            pickup_point.uuid AS pickup_uuid,
                            pickup_point.name_location AS pickup_name,
                            pickup_point.latitude AS pickup_latitude,
                            pickup_point.longitude AS pickup_longitude
                        FROM 
                            trips
                        INNER JOIN 
                            vehicles ON trips.vehicle_id = vehicles.id
                        INNER JOIN 
                            users ON trips.user_id = users.id
                        LEFT JOIN 
                            pickup_point ON trips.id = pickup_point.trips_id 
                        ORDER BY 
                            trips.id ASC, pickup_point.id ASC 
                        LIMIT {limit} OFFSET {offset}
                    """)
    
                    columns = [col[0] for col in cursor.description]
                    rows = [dict(zip(columns, row)) for row in cursor.fetchall()]
    
                    trips = {}
                    for row in rows:
                        trip_id = row['trip_id']
                        if trip_id not in trips:
                            trips[trip_id] = {
                                'date': row['date'],
                                'origin_name': row['origin_name'],
                                'origin_lat': row['origin_lat'],
                                'origin_long': row['origin_long'],
                                'dest_name': row['dest_name'],
                                'dest_lat': row['dest_lat'],
                                'dest_long': row['dest_long'],
                                'vehicles': {
                                    'uuid': row['vehicle_uuid'],
                                    'name': row['name'],
                                    'type': row['type'],
                                    'plate': row['plate'],
                                    'latitude': row['latitude'],
                                    'longitude': row['longitude'],
                                    'last_seen': row['last_seen'],
                                    'status': row['status'],
                                },
                                'driver': {
                                    'uuid': row['drivers_uuid'],
                                    'nik': row['nik'],
                                    'name': row['user_name'],
                                    'email': row['email'],
                                    'birth_date': row['birth_date'],
                                    'role': row['role'],
                                    'photo': row['photo'],
                                },
                                'pickup_points': []
                            }
    
                        if row['pickup_id']:
                            trips[trip_id]['pickup_points'].append({
                                'uuid': row['pickup_uuid'],
                                'name_location': row['pickup_name'],
                                'latitude': row['pickup_latitude'],
                                'longitude': row['pickup_longitude'],
                            })

    
                    # Mendapatkan total count untuk pagination
                    cursor.execute("SELECT COUNT(*) FROM trips")
                    total_count = cursor.fetchone()[0]
    
                return JsonResponse({
                    'status': 200,
                    'count': len(trips),
                    'totalCount': total_count,
                    'response': list(trips.values()) 
                })
            except Exception as e:
                response = {
                    'message': 'Error fetching trips',
                    'error': str(e)
                }
                return JsonResponse(response, status=400)
    
        return JsonResponse({
            'status': 405,
            'message': 'Invalid request method'
        }, status=405)
    


    #delete trips
    @jwtRequired
    # @staticmethod
    @csrf_exempt
    def deleteTripsByUuid(request, uuid):
        if request.method == 'DELETE':
           
           token = request.token
              
           responseBlackListToken = BlacklistToken.check_and_handle_blacklisted_token(token)
           if responseBlackListToken:
               return responseBlackListToken
            
           try:
              with connection.cursor() as cursor:
                  cursor.execute("DELETE FROM trips WHERE uuid = %s", [uuid])
                  return JsonResponse({'message' : 'succes delete trip', 'status': 200})
           except Exception as e:
                response = {
                 'status':400,
                 'message': 'uuid tidak ada',
                 'error': str(e)
                }
                return JsonResponse(response, status = 400)
           

    #delete vehicles
    @jwtRequired
    @csrf_exempt
    def deletePickUpPointByUuid(request, uuid):
        if request.method == 'DELETE':
           try:
              
              token = request.token  
              responseBlackListToken = BlacklistToken.check_and_handle_blacklisted_token(token)
              if responseBlackListToken:
                  return responseBlackListToken
              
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