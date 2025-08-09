# salon_beauty/urls.py

from django.urls import path
from . import views

urlpatterns = [
    path('', views.home_view, name='home'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.user_dashboard_view, name='user_dashboard'),
    path('store-signup/', views.store_signup_view, name='store_signup'),
    path('customer-registration/<int:store_id>/', views.customer_registration_view, name='customer_registration'),
    path('add_service/', views.add_service, name='add_service'),
    path('create-sale/<int:customer_id>/', views.create_sale, name='create_sale'),
    # เพิ่ม URL สำหรับประวัติลูกค้า
    path('customer-history/<int:customer_id>/', views.customer_history_view, name='customer_history'),
]
