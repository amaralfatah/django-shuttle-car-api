from channels.generic.websocket import AsyncWebsocketConsumer
import json
from typing import Dict, Any

class TripConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.uuid = self.scope['url_route']['kwargs']['uuid']
        self.group_name = f'trip_{self.uuid}'

        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()
        print(f"Connected to trip with UUID: {self.uuid}")

    async def receive_trip_get_update(self, event: Dict[str, Any]):
        try:
            data = event['data']
            message_log_response = {
                "status": "Trip update received",
                "trip_uuid": self.uuid,
                "trip_data": data
            }
            await self.send(text_data=json.dumps(message_log_response))
            print(f"Sent trip update to client: {message_log_response}")
        except KeyError as e:
            error_message = {"error": f"KeyError: {e}"}
            await self.send(text_data=json.dumps(error_message))
            print(f"KeyError occurred: {e}")
        except Exception as e:
            error_message = {"error": f"Unexpected error: {e}"}
            await self.send(text_data=json.dumps(error_message))
            print(f"An unexpected error occurred: {e}")

    async def disconnect(self, close_code: int):
        await self.channel_layer.group_discard(self.group_name, self.channel_name)
        print(f"Disconnected from trip with UUID: {self.uuid}")
