import os
from django.conf import settings
from django.core.files.storage import FileSystemStorage
from django.utils.text import get_valid_filename
from django.http import HttpResponse, Http404
import uuid

def save_photo(image_file, upload_folder='my_app/images/'):
    try:
 
        unique_id = uuid.uuid4()  

        extension = os.path.splitext(image_file.name)[1]  
   
        image_name = f"{unique_id}{extension}"  


        image_path = os.path.join(settings.BASE_DIR, upload_folder, image_name)

        os.makedirs(os.path.dirname(image_path), exist_ok=True)
        with open(image_path, 'wb+') as destination:
            for chunk in image_file.chunks():
                destination.write(chunk)

        return os.path.join('/', upload_folder, image_name) 
    except Exception as e:
        print(f"Error saving image: {str(e)}")
        return None
    
def readImage(request, filename):
    try:
        print(f"Requested filename: {filename}")
        file_path = os.path.join(settings.MEDIA_ROOT, filename)
        if os.path.exists(file_path):
            with open(file_path, 'rb') as img:
                return HttpResponse(img.read(), content_type="image/jpeg")
        else:
            raise Http404("Image not found")
    except Exception as e:
        print(f"Error reading image: {str(e)}")
        raise Http404("An error occurred while trying to read the image.")
