# from django.http import JsonResponse
# from django.views import View
# from django.db import connection
# from django.utils.decorators import method_decorator
# from django.views.decorators.csrf import csrf_exempt
# import json
# from django.http import HttpResponseForbidden, JsonResponse

# class PessengerController(View):
#     @staticmethod
#     @csrf_exempt
#     def addPessenger(request):
#         if request.method == 'POST':
#             try:
#                data = json.loads(request.body.decode('utf-8'))
               
#             except Exception as e:
#                  response = {
#                  'message': 'Error get dirver',
#                  'error': str(e)
#                  }
#                  return JsonResponse(response, status = 400)
