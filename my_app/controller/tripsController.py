from django.http import JsonResponse
from django.views import View
from django.db import connection
from django.views.decorators.csrf import csrf_exempt
import json
from datetime import datetime
from my_app.jwt.middleware import jwtRequired
from my_app.helper.generateUuid import Uuid

class TripsController(View):
    # @jwtRequired
    @staticmethod
    @csrf_exempt
    def addTrips(request):
        if request.method == 'POST':
            try:
                data = json.loads(request.body.decode('utf-8'))
                uuid = Uuid.setUuid(request)
                vehicle_id = data.get('vehicleId')
                driver_id = data.get('driverId')
                date = datetime.now().isoformat()
                origin_name = data.get('originName')
                origin_lat = data.get('originLat')
                origin_long = data.get('originLong')
                dest_name = data.get('destName')
                dest_lat = data.get('destLat')
                dest_long = data.get('destLong')
                status = data.get('status')
        
                with connection.cursor() as cursor:
                        cursor.execute('INSERT INTO trips (uuid, vehicle_id, driver_id, date, origin_name, origin_lat, origin_long, dest_name, dest_lat, dest_long, status) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)',
                                       [str(uuid), vehicle_id, driver_id, date, origin_name, origin_lat, origin_long, dest_name, dest_lat, dest_long, status])
                    
                return JsonResponse({'message': 'Trip added successfully'}, status=201)
            except Exception as e:
                        response = {
                    'message': 'Error creating trip',
                    'error': str(e)
            }
            return JsonResponse(response, status=400)
        return JsonResponse({'message': 'Invalid request method'}, status=405)

    #get trips
    # @jwtRequired
    @staticmethod
    @csrf_exempt
    def getTrips(request):
      if request.method == 'GET':
            try:
                with connection.cursor() as cursor:
                 cursor.execute("""
                        SELECT 
                          vehicles.name, vehicles.type, vehicles.plate, vehicles.latitude, vehicles.latitude, vehicles.longitude, vehicles.last_seen, vehicles.status,
                          drivers.nik, drivers.full_name, drivers.email, drivers.password, drivers.birth_date, drivers.photos, drivers.token,
                          date, origin_name, origin_lat, origin_long, dest_name, dest_lat, dest_long 
                         FROM 
                             trips
                         INNER JOIN 
                             vehicles ON trips.vehicle_id = vehicles.id
                         INNER JOIN 
                             drivers ON trips.driver_id = drivers.id
                                """)
                 columns = [col[0] for col in cursor.description]
                 rows = [dict(zip(columns, row)) for row in cursor.fetchall()]      
             
                 count = len(rows)
                 trips = []
                 for row in rows:
                      trip = {
                          'vehicles': {
                          'uuid': row['uuid'],
                          'name': row['name'],
                          'type': row['type'],
                          'plate': row['plate'],
                          'latitude': row['latitude'],
                          'longitude': row['longitude'],
                          'last_seen': row['last_seen'],
                          'status': row['status'],
                                     },
                          'drivers': {
                          'nik': row['nik'],
                          'full_name': row['full_name'],
                          'email': row['email'],
                          'password': row['password'],
                          'birth_date': row['date'],
                          'photos': row['photos'],
                          'token': row['token'],
                                     },
                          'date': row['date'],
                          'origin_name': row['origin_name'],
                          'origin_lat': row['origin_lat'],
                          'origin_long': row['origin_long'],
                          'dest_name': row['dest_name'],
                          'dest_lat': row['dest_lat'],
                          'dest_long': row['dest_long'],
                      }
                      
                      trips.append(trip)
                      return JsonResponse({
                            'status' : 200,
                            'count' : count, 
                            'response' : trips
                            })
            except Exception as e :
                response = {
                    'message': 'Error creating trip',
                    'error': str(e)
            }
            return JsonResponse(response, status=400)
        
      return JsonResponse({'message': 'Invalid request method'}, status=405)
    
    #delete trips
    # @jwtRequired
    @staticmethod
    @csrf_exempt
    def deleteTripsByUuid(request, uuid):
        if request.method == 'DELETE':
           try:
              with connection.cursor() as cursor:
                  cursor.execute("DELETE FROM trips WHERE uuid = %s", [uuid])
                  return JsonResponse({'message' : 'succes delete trip', 'status': 200})
           except Exception as e:
                response = {
                 'message': 'id tidak ada',
                 'error': str(e)
                }
                return JsonResponse(response, status = 400)