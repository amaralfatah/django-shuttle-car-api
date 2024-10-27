from django.http import JsonResponse
from django.views import View
from django.db import connection
from django.views.decorators.csrf import csrf_exempt
import json
from datetime import datetime
from my_app.jwt.middleware import jwtRequired
from my_app.helper.generateUuid import Uuid
from my_app.jwt.blacklist_token import BlacklistToken 
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync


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

    @staticmethod
    @csrf_exempt
    def getTrips(request):
        if request.method == 'GET':
            try:

                page = int(request.GET.get('page', 1))
                limit = int(request.GET.get('limit', 10))
                offset = (page - 1) * limit
    
                if page <= 0:
                    return JsonResponse({'status': 404, 'message': 'Page not found'}, status=404)
    
                trips = []  
                current_trip = None 
    
                with connection.cursor() as cursor:
                    cursor.execute(f"""
                        SELECT 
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
                        
                            dr.uuid AS destination_rider_vehicle_uuid,
                            vr.uuid AS vehicles_rider_uuid  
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
    
                    for row in rows:
                        row = dict(zip(columns, row))
    

                        if current_trip is None or row['trip_uuid'] != current_trip['uuid']:
   
                            if current_trip:
                                trips.append(current_trip)
    
                       
                            current_trip = {
                                'uuid': row['trip_uuid'],
                                'date': row['date'],
                                'origin_name': row['origin_name'],
                                'origin_lat': row['origin_lat'],
                                'origin_long': row['origin_long'],
                                'dest_name': row['dest_name'],
                                'dest_lat': row['dest_lat'],
                                'dest_long': row['dest_long'],
                                'status': row['trip_status'],
                                'destination_rider': [],
                                'pickup_points': []
                            }
    
                        if row['destination_rider_vehicle_uuid']:
                            # Mengecek apakah destination_rider_uuid sudah ada di current_trip['destination_rider']
                            if not any(vehicle['destination_rider_uuid'] == row['destination_rider_vehicle_uuid'] for vehicle in current_trip['destination_rider']):
                                current_trip['destination_rider'].append({
                                    'destination_rider_uuid': row['destination_rider_vehicle_uuid'], 
                                    'vehicles_rider': {  
                                        'vehicle_rider_uuid': row['vehicles_rider_uuid'],
                                        'vehicles': {
                                            'uuid': row['vehicle_uuid'],
                                            'name': row['vehicle_name'],
                                            'type': row['vehicle_type'],
                                            'plate': row['vehicle_plate'],
                                            'latitude': row['vehicle_latitude'],
                                            'longitude': row['vehicle_longitude'],
                                            'last_seen': row['vehicle_last_seen'],
                                            'status': row['vehicle_status'],
                                            'driver': {
                                                'uuid': row['driver_uuid'],
                                                'nik': row['driver_nik'],
                                                'name': row['driver_name'],
                                                'email': row['driver_email'],
                                                'birth_date': row['driver_birth_date'],
                                                'role': row['driver_role'],
                                                'photo': row['driver_photo'],
                                            }
                                        }
                                    }
                                })

                        # Menangani pickup_points
                        if row['pickup_uuid']:
                            if not any(pickup['uuid'] == row['pickup_uuid'] for pickup in current_trip['pickup_points']):
                                current_trip['pickup_points'].append({
                                    'uuid': row['pickup_uuid'],
                                    'name_location': row['pickup_name'],
                                    'latitude': row['pickup_latitude'],
                                    'longitude': row['pickup_longitude'],
                                })
    
         
                    if current_trip:
                        trips.append(current_trip)
    

                    if not trips:
                        return JsonResponse({'status': 404, 'message': 'Trip not found'}, status=404)
    
                    cursor.execute("SELECT COUNT(*) FROM trips")
                    total_count = cursor.fetchone()[0]
    

                return JsonResponse({
                    'status': 200,
                    'count': len(trips),
                    'totalCount': total_count,
                    'response': trips
                })
    
            except Exception as e:
                return JsonResponse({
                    'message': 'Error fetching trips',
                    'error': str(e)
                }, status=400)
    
        # Jika metode request bukan GET
        return JsonResponse({'status': 405, 'message': 'Invalid request method'}, status=405)

    @staticmethod
    @csrf_exempt
    def getTripByUuid(request, uuid):
        if request.method == 'GET':
            try:
                # Mengambil UUID dari parameter URL
                if not uuid:
                    return JsonResponse({'status': 400, 'message': 'UUID is required'}, status=400)
    
                trips = []
                current_trip = None
    
                with connection.cursor() as cursor:
                    cursor.execute(f"""
                        SELECT 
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
                        
                            dr.uuid AS destination_rider_vehicle_uuid,
                            vr.uuid AS vehicles_rider_uuid  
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
                            t.uuid = '{uuid}'
                    """)
    
                    columns = [col[0] for col in cursor.description]
                    rows = cursor.fetchall()
    
                    for row in rows:
                        row = dict(zip(columns, row))
    
                        if current_trip is None or row['trip_uuid'] != current_trip['uuid']:
                            if current_trip:
                                trips.append(current_trip)
    
                            current_trip = {
                                'uuid': row['trip_uuid'],
                                'date': row['date'],
                                'origin_name': row['origin_name'],
                                'origin_lat': row['origin_lat'],
                                'origin_long': row['origin_long'],
                                'dest_name': row['dest_name'],
                                'dest_lat': row['dest_lat'],
                                'dest_long': row['dest_long'],
                                'status': row['trip_status'],
                                'destination_rider': [],
                                'pickup_points': []
                            }
    
                        if row['destination_rider_vehicle_uuid']:
                            if not any(vehicle['destination_rider_uuid'] == row['destination_rider_vehicle_uuid'] for vehicle in current_trip['destination_rider']):
                                current_trip['destination_rider'].append({
                                    'destination_rider_uuid': row['destination_rider_vehicle_uuid'], 
                                    'vehicles_rider': {  
                                        'vehicle_rider_uuid': row['vehicles_rider_uuid'],
                                        'vehicles': {
                                            'uuid': row['vehicle_uuid'],
                                            'name': row['vehicle_name'],
                                            'type': row['vehicle_type'],
                                            'plate': row['vehicle_plate'],
                                            'latitude': row['vehicle_latitude'],
                                            'longitude': row['vehicle_longitude'],
                                            'last_seen': row['vehicle_last_seen'],
                                            'status': row['vehicle_status'],
                                            'driver': {
                                                'uuid': row['driver_uuid'],
                                                'nik': row['driver_nik'],
                                                'name': row['driver_name'],
                                                'email': row['driver_email'],
                                                'birth_date': row['driver_birth_date'],
                                                'role': row['driver_role'],
                                                'photo': row['driver_photo'],
                                            }
                                        }
                                    }
                                })
    
                        # Menangani pickup_points
                        if row['pickup_uuid']:
                            if not any(pickup['uuid'] == row['pickup_uuid'] for pickup in current_trip['pickup_points']):
                                current_trip['pickup_points'].append({
                                    'uuid': row['pickup_uuid'],
                                    'name_location': row['pickup_name'],
                                    'latitude': row['pickup_latitude'],
                                    'longitude': row['pickup_longitude'],
                                })
    
                    if current_trip:
                        trips.append(current_trip)
    
                    if not trips:
                        return JsonResponse({'status': 404, 'message': 'Trip not found'}, status=404)
                    
                channel_layer = get_channel_layer()
                async_to_sync(channel_layer.group_send)(
                    f'trip_{uuid}', 
                    {
                        'type': 'receive_trip_get_update',  
                        'data': {  
                            'status': 200,
                            'count': len(trips),
                            'response': trips
                             }
                         }
                     )

    
                return JsonResponse({
                    'status': 200,
                    'count': len(trips),
                    'response': trips
                })
    
            except Exception as e:
                return JsonResponse({
                    'message': 'Error fetching trips',
                    'error': str(e)
                }, status=400)
    
        # Jika metode request bukan GET
        return JsonResponse({'status': 405, 'message': 'Invalid request method'}, status=405)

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