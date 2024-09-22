from django.shortcuts import redirect
from django.core.mail import send_mail
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
from django.views import View
from django.template.loader import render_to_string
from django.shortcuts import render
from django.http import JsonResponse

class SendEmail(View):
    def sendEmail(email, message):
      #   if request.method == 'POST':
           subject = 'Perubahan password ya!!'
           fromEmail = 'develov.adm@gmail.com' 
           toEmail = [email] 

           htmlMessage = render_to_string('templateForgotPassword.html', {})

           try:
              send_mail(subject, message, fromEmail, toEmail, html_message=htmlMessage)
              return JsonResponse({'message': 'send message email successfully!'})
  
           except Exception as e:
              response = {
                'message': 'Error creating send email',
                'error': str(e)
              }
              return JsonResponse(response, status=400)  
           

    

