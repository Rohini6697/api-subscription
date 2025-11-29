from django.urls import path
from .views import CreateOrderAPI, VerifyPaymentAPI
from . import views
from django.urls import path
urlpatterns = [
    path('create-order/', CreateOrderAPI.as_view()),
    path('verify-payment/', VerifyPaymentAPI.as_view()),
    path("plan/create/", views.create_plan),
    path("plan/list/", views.list_plans),
    path("plan/delete/<int:plan_id>/", views.delete_plan),
]
