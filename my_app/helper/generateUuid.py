import uuid

class Uuid():
    def setUuid(request):
        random_uuid = uuid.uuid4()
        return random_uuid

