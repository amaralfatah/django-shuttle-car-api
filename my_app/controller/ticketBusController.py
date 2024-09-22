
# from django.http import JsonResponse
# from django.views import View
# from django.db import connection
# from django.views.decorators.csrf import csrf_exempt
# from django.utils.decorators import method_decorator
# import json

# @method_decorator(csrf_exempt, name='dispatch')
# class  TicketBusController(View):
    # def addTicketBus(request):
    #     if request.method == 'POST':
    #         try:
    #            data = json.loads(request.body.decode('utf-8'))
    #            idVehicles = data.get('idVehicles')
    #            codeTicket = RandstringTicket.randomStringTicket
    #            route = data.get('route')
    #            price = data.get('price')

    #            with connection.cursor() as cursor:
    #                cursor.execute("INSERT INTO ticket_bus (id_vehicles, code_ticket, route, price) VALUES (%s, %s, %s, %s)",
    #                               [idVehicles, codeTicket, route, price])
    #                return JsonResponse({'message' : 'ticket bus created succesfully'})
               
    #         except Exception as e:
    #            response = {
    #              'message': 'Error get dirver',
    #              'error': str(e)
    #             }
    #            return JsonResponse(response, status = 400)



