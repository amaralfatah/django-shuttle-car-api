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
                trips_id = data.get('trips_id')
                vehicles_rider_id = data.get('vehicles_rider_id')
    
                with connection.cursor() as cursor:
                    cursor.execute('INSERT INTO destination_rider (uuid, trips_id, vehicles_rider_id) VALUES (%s, %s, %s)',
                                   [str(uuid), trips_id, vehicles_rider_id])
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

                responseBlackListToken = BlacklistToken.check_and_handle_blacklisted_token(token)
                if responseBlackListToken:
                    return responseBlackListToken
                
                page = int(request.GET.get('page', 1))
                limit = int(request.GET.get('limit')) 

                offset = (page - 1) * limit

                if page <= 0:
                   return JsonResponse({'status': 404, 'message': 'Page does not exist'}, status=404)
    
                with connection.cursor() as cursor:
                    cursor.execute(f"SELECT * FROM destination_rider ORDER BY id ASC LIMIT {limit} OFFSET {offset}")
                    columns = [col[0] for col in cursor.description]
                    rows = [dict(zip(columns, row)) for row in cursor.fetchall()]
                    data = list(rows)
                    count = len(data)

                    cursor.execute("SELECT COUNT(*) FROM destination_rider")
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
                    'message': 'Error getData destinationRider',
                    'error': str(e)
              }
            return JsonResponse(response, status=400)
        
        return JsonResponse({
            'message': 'Invalid request method', 
            'response' : 405}
            , status=405)
    