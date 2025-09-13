from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenRefreshView, TokenVerifyView
from . import views
from .jwt_views import CustomTokenObtainPairView, jwt_logout_view, jwt_user_profile

# Create a router for API endpoints
router = DefaultRouter()

urlpatterns = [
    # JWT Authentication endpoints
    path('auth/jwt/login/', CustomTokenObtainPairView.as_view(), name='jwt_login'),
    path('auth/jwt/refresh/', TokenRefreshView.as_view(), name='jwt_refresh'),
    path('auth/jwt/verify/', TokenVerifyView.as_view(), name='jwt_verify'),
    path('auth/jwt/logout/', jwt_logout_view, name='jwt_logout'),
    path('auth/jwt/profile/', jwt_user_profile, name='jwt_profile'),
    
    # Legacy Authentication endpoints (for backward compatibility)
    path('auth/login/', views.login_view, name='api_login'),
    path('auth/register/', views.register_view, name='api_register'),
    path('auth/logout/', views.logout_view, name='api_logout'),
    
    # Dynamic Forms endpoints
    path('forms/', views.DynamicFormListCreateView.as_view(), name='api_form_list_create'),
    path('forms/<int:pk>/', views.DynamicFormDetailView.as_view(), name='api_form_detail'),
    path('forms/<int:form_id>/fields/', views.FormFieldListCreateView.as_view(), name='api_form_fields'),
    path('forms/<int:form_id>/fields/<int:pk>/', views.FormFieldDetailView.as_view(), name='api_form_field_detail'),
    path('forms/<int:form_id>/employees/', views.employees_by_form, name='api_form_employees'),
    
    # Form Fields endpoints
    path('fields/', views.FormFieldListCreateView.as_view(), name='api_field_list_create'),
    path('fields/<int:pk>/', views.FormFieldDetailView.as_view(), name='api_field_detail'),
    
    # Employee endpoints
    path('employees/', views.EmployeeListCreateView.as_view(), name='api_employee_list_create'),
    path('employees/<int:pk>/', views.EmployeeDetailView.as_view(), name='api_employee_detail'),
    
    # Custom endpoints
    path('forms/<int:form_id>/fields-list/', views.form_fields_by_form, name='api_form_fields_list'),
    path('forms/<int:form_id>/bulk-fields/', views.bulk_create_fields, name='api_bulk_create_fields'),
    path('dashboard/stats/', views.dashboard_stats, name='api_dashboard_stats'),
]

# Include router URLs
urlpatterns += router.urls
