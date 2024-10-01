from django.http import JsonResponse
from django.views import View
from django.db import connection
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
import json
from my_app.jwt.middleware import jwtRequired
from my_app.helper.generateUuid import Uuid
from my_app.jwt.blacklist_token import BlacklistToken


@method_decorator(csrf_exempt, name='dispatch')
class PickUpPointController(View):
    @csrf_exempt
    @jwtRequired
    def addPickupPoint(request):
        if request.method == 'POST':
            try:
                token = request.token
    
                # Cek token blacklist
                responseBlackListToken = BlacklistToken.check_and_handle_blacklisted_token(token)
                if responseBlackListToken:
                    return responseBlackListToken

                if request.role_user != 'admin':
                    return JsonResponse({
                        'status' : 403,
                        'message': 'sorry you dont have access'
                        }, status=403)
                
                data = json.loads(request.body.decode('utf-8'))
                uuid = Uuid.setUuid(request)
                name_location = data.get('name_location')
                latitude = data.get('latitude')
                longitude = data.get('longitude')
                trips_uuid = data.get('trips_uuid')
                
                # Validasi input
                if not name_location or not latitude or not longitude:
                    return JsonResponse({
                        'status': 400,
                        'message': 'name_location, latitude, and longitude are required fields'
                    }, status=400)
                
                # Menyimpan data ke database
                with connection.cursor() as cursor:
                    cursor.execute(
                        'INSERT INTO pickup_point (trips_uuid, uuid, name_location, latitude, longitude) VALUES (%s, %s, %s, %s, %s)',
                        [trips_uuid, str(uuid), name_location, latitude, longitude]
                    )
                    return JsonResponse({
                        'status': 200,
                        'message': 'Pickup point created successfully'
                    })
                
            except Exception as e:
                return JsonResponse({
                    'status': 400,
                    'message': 'Error creating pickup point',
                    'error': str(e)
                }, status=400)
        
        return JsonResponse({
            'status': 405,
            'message': 'Invalid request method'},
            status=405)
        
    
    @jwtRequired
    @staticmethod
    @csrf_exempt
    def getPickUpPoint(request):
        if request.method == 'GET':
            try:
                token = request.token
    
                if BlacklistToken.check_and_handle_blacklisted_token(token):
                    return BlacklistToken.check_and_handle_blacklisted_token(token)
    
                page = max(int(request.GET.get('page', 1)), 1)
                limit = int(request.GET.get('limit', 10))
                search_query = request.GET.get('search', '')
    
                offset = (page - 1) * limit
                search_condition = "WHERE name_location LIKE %s" if search_query else ""
                search_value = f"%{search_query}%" if search_query else None
    
                with connection.cursor() as cursor:
                    # Query untuk menghitung jumlah total hasil yang cocok
                    cursor.execute(f"""
                        SELECT COUNT(*) FROM pickup_point 
                        {search_condition}
                    """, [search_value] if search_query else [])
                    total_count = cursor.fetchone()[0]
    
                    # Jika tidak ada hasil yang cocok, kembalikan response kosong
                    if total_count == 0:
                        return JsonResponse({
                            'status': 200,
                            'count': 0,
                            # 'page': page,
                            # 'limit': limit,
                            'totalCount': 0,
                            'data': []
                        })
    
                    # Query untuk mendapatkan hasil dengan paginasi
                    cursor.execute(f"""
                        SELECT * FROM pickup_point 
                        {search_condition}
                        ORDER BY id ASC 
                        LIMIT %s OFFSET %s
                    """, [search_value, limit, offset] if search_query else [limit, offset])
    
                    rows = [dict(zip([col[0] for col in cursor.description], row)) for row in cursor.fetchall()]
                    for row in rows:
                        row.pop('id', None)  # Sembunyikan field 'id'
    
                return JsonResponse({
                    'status': 200,
                    'count': len(rows),
                    # 'page': page,
                    # 'limit': limit,
                    'totalCount': total_count,
                    'data': rows
                })
    
            except Exception as e:
                return JsonResponse({'message': 'Error getData pickUpPoint', 'error': str(e)}, status=400)
    
        return JsonResponse({'message': 'Invalid request method', 'response': 405}, status=405)

    

    @jwtRequired
    @csrf_exempt
    def updatePickupPointByUuid(request, uuid):
        if request.method == 'PUT':
            try:
                token = request.token
    
                # Check if token is blacklisted
                responseBlackListToken = BlacklistToken.check_and_handle_blacklisted_token(token)
                if responseBlackListToken:
                    return responseBlackListToken
    
                data = json.loads(request.body.decode('utf-8'))
    
                # Get updated values from the request data
                trips_uuid = data.get('trips_uuid')
                name_location = data.get('name_location')
                latitude = data.get('latitude')
                longitude = data.get('longitude')
    
                with connection.cursor() as cursor:
                    cursor.execute('''
                        UPDATE pickup_point
                        SET trips_uuid = %s, name_location = %s, latitude = %s, longitude = %s
                        WHERE uuid = %s
                    ''', [trips_uuid, name_location, latitude, longitude, uuid])
    
                    return JsonResponse({
                        'status': 200,
                        'message': 'Pickup point updated successfully'
                    })


            except Exception as e:
                response = {
                    'message': 'Error updating pickup point',
                    'error': str(e)
                }
                return JsonResponse(response, status=400)
    
        return JsonResponse({'message': 'Invalid request method'}, status=405)
    

    #delete pickupPoint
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
                  cursor.execute("DELETE FROM pickup_point WHERE uuid = %s", [uuid])
                  return JsonResponse({
                      'status' : 200,
                      'message' : 'succes delete pickUpPoint',
                    })
           except Exception as e:
                response = {
                 'message': 'uuid not found',
                 'error': str(e)
                }
                return JsonResponse(response, status = 400)
    