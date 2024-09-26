from django.urls import path
from .res.response import Response
from .controller.userController import UserController
from .controller.driversController import DriversController
from .controller.tripsController import TripsController
from .controller.vehiclesController import VehiclesController
from .controller.officeController import OfficeController
from .helper.sendEmail import SendEmail
from .controller.forgotPassword import ForgotPassword
from .helper.uploadPhoto import readImage

urlpatterns = [
    path('api/status', Response.status, name='status'),

    # forgot password user
    path('api/chekEmail', ForgotPassword.chekEmail, name='chekEmail'),
    path('api/changePassword', ForgotPassword.updatePasswordByOTP, name='changePassword'),

    #users
    path('api/register', UserController.register, name='register'),
    path('api/login', UserController.login, name='login'),
    path('api/users', UserController.getUser, name='get_users'),
    path('api/users/profile', UserController.getUserByToken, name='get_users_by_token'),
    path('api/users/updateProfile', UserController.updateProfile, name='update_profile'),
    path('api/users/logout', UserController.logOutUser, name='logout_user'),
    path('api/users/<str:uuid>', UserController.getUserByUuid, name='byUuid'),
    path('api/users/updateUser/<str:uuid>', UserController.updateUserByUuid, name='byUuid'),

    # admin
    path('api/admin/users/<str:uuid>', UserController.deleteUserByUuid, name='delete_users'),
    path('api/admin/drivers/<str:uuid>', DriversController.deleteDriversById, name='deleteDrivers'),

    # ticket bus {admin}
    # path('api/admin/ticket', TicketBusController.addTicketBus, name='addticketBus'),
    # path('api/admin/ticket', OfficeController.addOffice, name='addOffice'),
   
    #drivers
    path('api/drivers/register', DriversController.addDrivers, name='registerDrivers'),
    path('api/drivers/login', DriversController.loginDriver, name='loginDrivers'),
    path('api/drivers/profile', DriversController.getDriversByToken, name='getProfileDrivers'),
    path('api/drivers', DriversController.getDrivers, name='getDrivers'),
    path('api/drivers/logout', DriversController.logOutDrivers, name='logout'),
    
    #trips
    path('api/trips/add', TripsController.addTrips, name='addTrips'),
    path('api/trips', TripsController.getTrips, name='getTrips'),
    path('api/trips/<str:uuid>', TripsController.deleteTripsByUuid, name='deleteTrips'),

    #vehicles
    path('api/vehicles/add', VehiclesController.addVehicles, name='addVehicles'),
    path('api/vehicles', VehiclesController.getVehicles, name='getVehicles'),
    path('api/vehicles/update/<str:uuid>', VehiclesController.updateVehiclesByUuid, name='updateVehicles'),
    path('api/vehicles/<str:uuid>', VehiclesController.deleteVehiclesByUuid, name='deleteVehicles'),
    
    #office
    path('api/office/add', OfficeController.addOffice, name='addOffice'),
    path('api/office', OfficeController.getOffice, name='getOffice'),
    path('api/office/<str:uuid>', OfficeController.updateOffice, name='updateOffice'),
    path('api/office/<str:uuid>', OfficeController.deleteOffice, name='deleteOffice'),

    # send email
    path('api/sendEmail', SendEmail.sendEmail, name='sendEmail'),

    # helper
    path('api/my_app/images/<str:filename>', readImage, name='readImage'),
]