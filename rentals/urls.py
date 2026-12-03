
from django.urls import path
from django.contrib.auth import views as auth_views
from . import views
from rentals import views
urlpatterns = [
    path('register/', views.register, name='register'),

    path(
        'accounts/login/',
        auth_views.LoginView.as_view(
            template_name='rentals/login.html'
        ),
        name='login'
    ),

    path('dashboard/', views.dashboard, name='dashboard'),

path('', views.home, name='home'),

path('properties/add/', views.add_property, name='add_property'),
path('properties/', views.property_list, name='property_list'),

path('properties/<int:property_id>/add-house/',views.add_house,name='add_house'),

path('tenants/add/', views.add_tenant, name='add_tenant'),
path('tenants/', views.tenant_list, name='tenant_list'),

path('invoices/create/', views.create_invoice, name='create_invoice'),
path('invoices/', views.invoice_list, name='invoice_list'),

path('pay-rent/<int:invoice_id>/',views.pay_rent, name='pay_rent'),

path('logout/', auth_views.LogoutView.as_view(), name='logout'),

path('payment-history/', views.payment_history, name='payment_history'),



]
