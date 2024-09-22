from django.http import JsonResponse
from django.views import View

class Response(View):
    @staticmethod
    def status(request):
        data = {
            'status' : 200,
            'response': 'Rest Api Shuttle Car Is Running'
          
        }
        return JsonResponse(data)