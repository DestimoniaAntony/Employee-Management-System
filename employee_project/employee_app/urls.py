from django.urls import path
from django.conf.urls.static import static
from django.conf import settings
from employee_app import views

app_name = 'employee_app'

urlpatterns = [
    # Home page
    path('', views.index, name='index'),
    
    # Authentication (Universal for both admin and employees)
    path('login', views.user_login, name='user_login'),
    path('logout', views.user_logout, name='user_logout'),
    path('change-password/', views.change_password, name='change_password'),
    path('profile/', views.profile, name='profile'),
    path('profile-wizard/', views.profile_wizard, name='profile_wizard'),
    
    # Employee specific
    path('employee-dashboard/', views.employee_dashboard, name='employee_dashboard'),
    
    # AJAX endpoints
    path('api/login/', views.ajax_login, name='ajax_login'),
    path('api/logout/', views.ajax_logout, name='ajax_logout'),
]

if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
