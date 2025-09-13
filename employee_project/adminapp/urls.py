from django.urls import path
from django.conf.urls.static import static
from django.conf import settings
from adminapp import views

app_name = 'adminapp'

urlpatterns = [
    # Dashboard
    path('', views.index, name='index'),
    
    # Form Management
    path('forms/', views.form_list, name='form_list'),
    path('forms/create/', views.form_create, name='form_create'),
    path('forms/<int:form_id>/', views.form_detail, name='form_detail'),
    path('forms/<int:form_id>/edit/', views.form_edit, name='form_edit'),
    path('forms/<int:form_id>/fields/', views.form_edit_fields, name='form_edit_fields'),
    path('forms/<int:form_id>/delete/', views.form_delete, name='form_delete'),
    
    # Employee Management
    path('employees/', views.employee_list, name='employee_list'),
    path('employees/create/<int:form_id>/', views.employee_create, name='employee_create'),
    path('employees/<int:employee_id>/', views.employee_detail, name='employee_detail'),
    path('employees/<int:employee_id>/edit/', views.employee_edit, name='employee_edit'),
    path('employees/<int:employee_id>/delete/', views.employee_delete, name='employee_delete'),
    
    # AJAX endpoints
    path('ajax/add-field/', views.add_form_field, name='add_form_field'),
    path('ajax/update-field-order/', views.update_field_order, name='update_field_order'),
]

if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
