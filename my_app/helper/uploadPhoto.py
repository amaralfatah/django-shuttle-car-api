import os
from django.conf import settings

def save_photo(image_file, upload_folder='my_app/images/'):
    try:
        image_name = image_file.name
        image_path = os.path.join(settings.BASE_DIR, upload_folder, image_name)

        os.makedirs(os.path.dirname(image_path), exist_ok=True)

        with open(image_path, 'wb+') as destination:
            for chunk in image_file.chunks():
                destination.write(chunk)

        return image_name
    except Exception as e:
        print(f"Error saving image: {str(e)}")
        return None