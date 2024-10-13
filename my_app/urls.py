from django.urls import path
from .res.response import Response
from .controller.userController import UserController
from .controller.tripsController import TripsController
from .controller.vehiclesController import VehiclesController
from .controller.officeController import OfficeController
from .controller.pickUpPointController import PickUpPointController
from .controller.destinationRiderController import DestinationRiderController
from .controller.vehicleRiderController import VehicleRiderController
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
    path('api/searchUsers', UserController.getSearchUserRoleOrName, name='byRole'),
    path('api/users/updateUser/<str:uuid>', UserController.updateUserByUuid, name='byUuid'),

    # admin
    path('api/admin/users/<str:uuid>', UserController.deleteUserByUuid, name='delete_users'),

    # ticket bus {admin}
    # path('api/admin/ticket', TicketBusController.addTicketBus, name='addticketBus'),
    # path('api/admin/ticket', OfficeController.addOffice, name='addOffice'),
   
    #trips
    path('api/trips/add', TripsController.addTrips, name='addTrips'),
    path('api/trips', TripsController.getTrips, name='getTrips'),
    path('api/tripsByUuid/<str:uuid>', TripsController.getTripByUuid, name='getTripsByUuid'),
    path('api/trips/delete/<str:uuid>', TripsController.deleteTripsByUuid, name='deleteTrips'),

    #vehicles
    path('api/vehicles/add', VehiclesController.addVehicles, name='addVehicles'),
    path('api/vehicles', VehiclesController.getVehicles, name='getVehicles'),
    path('api/vehicles/update/<str:uuid>', VehiclesController.updateVehiclesByUuid, name='updateVehicles'),
    path('api/vehicles/delete/<str:uuid>', VehiclesController.deleteVehiclesByUuid, name='deleteVehicles'),
    path('api/searchVehicles', VehiclesController.getSearchVehiclesByName, name='getSearchVehicles'),
    
    #office
    path('api/office/add', OfficeController.addOffice, name='addOffice'),
    path('api/office', OfficeController.getOffice, name='getOffice'),
    path('api/office/update/<str:uuid>', OfficeController.updateOffice, name='updateOffice'),
    path('api/office/delete/<str:uuid>', OfficeController.deleteOffice, name='deleteOffice'),

    # pickUpPoint
    path('api/pickUpPoint/add', PickUpPointController.addPickupPoint, name='addPickUpPoint'),
    path('api/pickUpPoint', PickUpPointController.getPickUpPoint, name='getPickUpPoint'),
    path('api/pickUpPoint/update/<str:uuid>', PickUpPointController.updatePickupPointByUuid, name='updatePickUpPoint'),
    path('api/pickUpPoint/delete/<str:uuid>', PickUpPointController.deletePickUpPointByUuid, name='deletePickUpPoint'),

    # vehicleRider
    path('api/vehiclesRider/add', VehicleRiderController.addVehicleRider, name='addVehicleRider'),
    path('api/vehiclesRider', VehicleRiderController.getVehicleRider, name='getVehicleRider'),
    path('api/vehiclesRiderByUuidUser', VehicleRiderController.getVehicleRiderByUserUuid, name='getVehicleRiderByUuidUser'),
    path('api/vehiclesRider/update/<str:uuid>', VehicleRiderController.updateVehiclesRiderByUuid, name='updateVehicleRider'),
    path('api/vehiclesRider/delete/<str:uuid>', VehicleRiderController.deleteVehiclesRiderByUuid, name='deleteVehicleRider'),

    # destinationRider 
    path('api/destinationRider/add', DestinationRiderController.addDestinationRider, name='addDestinationRider'),
    path('api/destinationRider', DestinationRiderController.getDestinationRider, name='getDestinationRider'),
    path('api/destinationRider/update/<str:uuid>', DestinationRiderController.updateDestinationRiderByUuid, name='updateDestinationRider'),
    path('api/destinationRider/delete/<str:uuid>', DestinationRiderController.deleteDestinationRiderByUuid, name='deleteDestinationRider'),

    
    # send email
    path('api/sendEmail', SendEmail.sendEmail, name='sendEmail'),

    # helper
    path('api/my_app/images/<str:filename>', readImage, name='readImage'),
]
