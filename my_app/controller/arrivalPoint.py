# menambahkan status point
from django.http import JsonResponse
from django.views import View
from django.db import connection
from django.views.decorators.csrf import csrf_exempt
import json
from my_app.helper.generateUuid import Uuid
from my_app.jwt.middleware import jwtRequired

# 