from django.views import View
from django.db import connection
from django.contrib.auth.hashers import make_password
from django.views.decorators.csrf import csrf_exempt
import json
from django.contrib.auth.hashers import check_password
from django.http import HttpResponseForbidden, JsonResponse
from my_app.helper.randString import Randstring
from my_app.helper.sendEmail import SendEmail
from django.contrib.auth.hashers import make_password

class ForgotPassword(View):
    @csrf_exempt
    def chekEmail(request):
        if request.method == 'POST':
            try:
                data = json.loads(request.body.decode('utf-8'))
                email = data.get('email')

                otp = Randstring.randomNumberOtp()

                print(f'ini adalah otp anda', otp)

                with connection.cursor() as cursor:
                    cursor.execute("SELECT email FROM users WHERE email = %s" , [email])
                    user = cursor.fetchone()

                    if user:

                       with connection.cursor() as cursor:
                           cursor.execute("UPDATE users SET otp = %s WHERE email = %s", [otp, user[0]])

                           SendEmail.sendEmail(email=email, message=str(otp))

                       return JsonResponse({'status': 200,  'message': 'Email successfully verified', 'OTP': otp}, status=200)
                    
                    return JsonResponse({'status': 404,'message': 'Email not found'}, status=404)


            except Exception as e:
                response = {
                    'status':400,
                    'message': 'Error adding office',
                    'error': str(e)
                }
                return JsonResponse(response, status=400)
        else:
            return JsonResponse({
                'status':405,
                'message': 'Invalid request method'}, status=405)
        

    # update password by otp
    @csrf_exempt
    def updatePasswordByOTP(request):
        if request.method == 'PUT':
            try:
                data = json.loads(request.body.decode('utf-8'))
                password = make_password(data.get('password')) 
                otp = data.get('otp')

                with connection.cursor() as cursor:
                     cursor.execute("UPDATE users SET password = %s WHERE otp = %s", [password, otp])
                
                return JsonResponse({'message': 'update password successfully!'})
            
            except Exception as e:
                    response = {
                    'message': 'Error update password',
                    'error': str(e)
              }
            return JsonResponse(response, status=400) 
        return JsonResponse({
            'status':405,
            'message': 'Invalid request method'}, status=405) 


         
