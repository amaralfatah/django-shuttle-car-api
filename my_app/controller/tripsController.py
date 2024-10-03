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
                date = datetime.now().isoformat()
                origin_name = data.get('originName')
                origin_lat = data.get('originLat')
                origin_long = data.get('originLong')
                dest_name = data.get('destName')
                dest_lat = data.get('destLat')
                dest_long = data.get('destLong')
                status = data.get('status')
        
                with connection.cursor() as cursor:
                        cursor.execute('INSERT INTO trips (uuid, date, origin_name, origin_lat, origin_long, dest_name, dest_lat, dest_long, status) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)',
                                       [str(uuid), date, origin_name, origin_lat, origin_long, dest_name, dest_lat, dest_long, status])
                    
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
                limit = int(request.GET.get('limit', 10))
        
                offset = (page - 1) * limit
        
                if page <= 0:
                    return JsonResponse({'status': 404, 'message': 'Page not found'}, status=404)
        
                with connection.cursor() as cursor:
                    cursor.execute(f"""
                        SELECT 
                            t.id AS trip_id,
                            t.uuid AS trip_uuid,
                            t.date, 
                            t.origin_name, 
                            t.origin_lat, 
                            t.origin_long, 
                            t.dest_name, 
                            t.dest_lat, 
                            t.dest_long,
                            t.status AS trip_status,
                            
                            v.uuid AS vehicle_uuid,
                            v.name AS vehicle_name, 
                            v.type AS vehicle_type, 
                            v.plate AS vehicle_plate, 
                            v.latitude AS vehicle_latitude, 
                            v.longitude AS vehicle_longitude, 
                            v.last_seen AS vehicle_last_seen, 
                            v.status AS vehicle_status,
                        
                            u.uuid AS driver_uuid, 
                            u.nik AS driver_nik, 
                            u.name AS driver_name, 
                            u.email AS driver_email, 
                            u.birth_date AS driver_birth_date, 
                            u.role AS driver_role,
                            u.photo AS driver_photo, 
                        
                            pp.id AS pickup_id,
                            pp.uuid AS pickup_uuid,
                            pp.name_location AS pickup_name,
                            pp.latitude AS pickup_latitude,
                            pp.longitude AS pickup_longitude,
                        
                            dr.vehicles_rider_uuid AS destination_rider_vehicle_uuid
                        FROM 
                            (SELECT * FROM trips ORDER BY id ASC LIMIT {limit} OFFSET {offset}) t
                        LEFT JOIN 
                            destination_rider dr ON t.uuid = dr.trips_uuid
                        LEFT JOIN 
                            vehicles_rider vr ON dr.vehicles_rider_uuid = vr.uuid
                        LEFT JOIN 
                            vehicles v ON vr.vehicles_uuid = v.uuid
                        LEFT JOIN 
                            users u ON vr.users_uuid = u.uuid
                        LEFT JOIN 
                            pickup_point pp ON t.uuid = pp.trips_uuid
                        ORDER BY 
                            t.uuid ASC, pp.uuid ASC  
                    """)
        
                    columns = [col[0] for col in cursor.description]
                    rows = cursor.fetchall()
        
                    trips = {}
                    for row in rows:
                        trip_id = row[0]  # trip_id
                        if trip_id not in trips:
                            trips[trip_id] = {
                                'uuid': row[1],
                                'date': row[2],
                                'origin_name': row[3],
                                'origin_lat': row[4],
                                'origin_long': row[5],
                                'dest_name': row[6],
                                'dest_lat': row[7],
                                'dest_long': row[8],
                                'status': row[9],
                                'destination_rider': [],
                                'pickup_points': []
                            }
        
                        # Destination Rider details
                        if row[10]:  # vehicle_uuid
                            # Cek jika kendaraan sudah ada di destination_rider
                            if not any(vehicle['vehicles']['uuid'] == row[10] for vehicle in trips[trip_id]['destination_rider']):
                                trips[trip_id]['destination_rider'].append({
                                    'vehicles': {
                                        'uuid': row[10],
                                        'name': row[11],
                                        'type': row[12],
                                        'plate': row[13],
                                        'latitude': row[14],
                                        'longitude': row[15],
                                        'last_seen': row[16],
                                        'status': row[17],
                                        'driver': {
                                            'uuid': row[18],
                                            'nik': row[19],
                                            'name': row[20],
                                            'email': row[21],
                                            'birth_date': row[22],
                                            'role': row[23],
                                            'photo': row[24],
                                        }
                                    }
                                })
                            
                        # Pickup Points
                        if row[25]:  # pickup_id
                            trips[trip_id]['pickup_points'].append({
                                'uuid': row[26],
                                'name_location': row[27],
                                'latitude': row[28],
                                'longitude': row[29],
                            })
        
                    # Get total count of trips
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
    

    @jwtRequired
    @staticmethod
    @csrf_exempt
    def getTripByUuid(request, uuid):
        if request.method == 'GET':
            try:
                token = request.token
                
                responseBlackListToken = BlacklistToken.check_and_handle_blacklisted_token(token)
                if responseBlackListToken:
                    return responseBlackListToken
                
                with connection.cursor() as cursor:
                    cursor.execute(f"""
                        SELECT 
                            t.id AS trip_id,
                            t.uuid AS trip_uuid,
                            t.date, 
                            t.origin_name, 
                            t.origin_lat, 
                            t.origin_long, 
                            t.dest_name, 
                            t.dest_lat, 
                            t.dest_long,
                            t.status AS trip_status,
                            
                            v.uuid AS vehicle_uuid,
                            v.name AS vehicle_name, 
                            v.type AS vehicle_type, 
                            v.plate AS vehicle_plate, 
                            v.latitude AS vehicle_latitude, 
                            v.longitude AS vehicle_longitude, 
                            v.last_seen AS vehicle_last_seen, 
                            v.status AS vehicle_status,
                        
                            u.uuid AS driver_uuid, 
                            u.nik AS driver_nik, 
                            u.name AS driver_name, 
                            u.email AS driver_email, 
                            u.birth_date AS driver_birth_date, 
                            u.role AS driver_role,
                            u.photo AS driver_photo, 
                        
                            pp.id AS pickup_id,
                            pp.uuid AS pickup_uuid,
                            pp.name_location AS pickup_name,
                            pp.latitude AS pickup_latitude,
                            pp.longitude AS pickup_longitude,
                        
                            dr.vehicles_rider_uuid AS destination_rider_vehicle_uuid
                        FROM 
                            trips t
                        LEFT JOIN 
                            destination_rider dr ON t.uuid = dr.trips_uuid
                        LEFT JOIN 
                            vehicles_rider vr ON dr.vehicles_rider_uuid = vr.uuid
                        LEFT JOIN 
                            vehicles v ON vr.vehicles_uuid = v.uuid
                        LEFT JOIN 
                            users u ON vr.users_uuid = u.uuid
                        LEFT JOIN 
                            pickup_point pp ON t.uuid = pp.trips_uuid
                        WHERE 
                            t.uuid = %s
                        ORDER BY 
                            t.uuid ASC, pp.uuid ASC  
                    """, [uuid])
        
                    columns = [col[0] for col in cursor.description]
                    rows = cursor.fetchall()
        
                    trip = {}
                    for row in rows:
                        uuid = row[0]  # trips uuid
                        if not trip:
                            trip = {
                                'uuid': row[1],
                                'date': row[2],
                                'origin_name': row[3],
                                'origin_lat': row[4],
                                'origin_long': row[5],
                                'dest_name': row[6],
                                'dest_lat': row[7],
                                'dest_long': row[8],
                                'status': row[9],
                                'destination_rider': [],
                                'pickup_points': []
                            }
        
                        # Destination Rider details
                        if row[10]:  # vehicle_uuid
                            trip['destination_rider'].append({
                                'vehicles': {
                                    'uuid': row[10],
                                    'name': row[11],
                                    'type': row[12],
                                    'plate': row[13],
                                    'latitude': row[14],
                                    'longitude': row[15],
                                    'last_seen': row[16],
                                    'status': row[17],
                                    'driver': {
                                        'uuid': row[18],
                                        'nik': row[19],
                                        'name': row[20],
                                        'email': row[21],
                                        'birth_date': row[22],
                                        'role': row[23],
                                        'photo': row[24],
                                    }
                                }
                            })
                            
                        # Pickup Points
                        if row[25]:  # pickup_id
                            trip['pickup_points'].append({
                                'uuid': row[26],
                                'name_location': row[27],
                                'latitude': row[28],
                                'longitude': row[29],
                            })
        
                    return JsonResponse({
                        'status': 200,
                        'count': 1,
                        'response': trip
                    })
            except Exception as e:
                response = {
                    'message': 'Error fetching trip',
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