from django.urls import path
from shuttle_car.consumer import TripConsumer

#  routing khusus websocket 
websocket_urlpatterns = [
    path('ws/tripByUuid/<uuid:uuid>',TripConsumer.as_asgi())
]