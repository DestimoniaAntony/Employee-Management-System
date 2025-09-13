from rest_framework import generics, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.authtoken.models import Token
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404
from django.db.models import Q
from adminapp.models import DynamicForm, FormField, Employee
from .serializers import (
    UserSerializer, DynamicFormSerializer, DynamicFormCreateSerializer,
    FormFieldSerializer, EmployeeSerializer, EmployeeCreateSerializer,
    LoginSerializer, RegisterSerializer
)


# Authentication Views
@api_view(['POST'])
@permission_classes([AllowAny])
def login_view(request):
    """User login API endpoint"""
    serializer = LoginSerializer(data=request.data)
    if serializer.is_valid():
        username = serializer.validated_data['username']
        password = serializer.validated_data['password']
        
        user = authenticate(username=username, password=password)
        if user:
            token, created = Token.objects.get_or_create(user=user)
            return Response({
                'success': True,
                'message': 'Login successful',
                'token': token.key,
                'user': UserSerializer(user).data
            })
        else:
            return Response({
                'success': False,
                'message': 'Invalid credentials'
            }, status=status.HTTP_401_UNAUTHORIZED)
    else:
        return Response({
            'success': False,
            'message': 'Invalid data',
            'errors': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([AllowAny])
def register_view(request):
    """User registration API endpoint"""
    serializer = RegisterSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()
        token, created = Token.objects.get_or_create(user=user)
        return Response({
            'success': True,
            'message': 'Registration successful',
            'token': token.key,
            'user': UserSerializer(user).data
        }, status=status.HTTP_201_CREATED)
    else:
        return Response({
            'success': False,
            'message': 'Registration failed',
            'errors': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def logout_view(request):
    """User logout API endpoint"""
    try:
        request.user.auth_token.delete()
        return Response({
            'success': True,
            'message': 'Logout successful'
        })
    except:
        return Response({
            'success': True,
            'message': 'Logout successful'
        })


# Dynamic Form Views
class DynamicFormListCreateView(generics.ListCreateAPIView):
    """List and create dynamic forms"""
    permission_classes = [IsAuthenticated]
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return DynamicFormCreateSerializer
        return DynamicFormSerializer
    
    def get_queryset(self):
        """Filter forms by user and search"""
        queryset = DynamicForm.objects.all()
        
        # Search functionality
        search = self.request.query_params.get('search', None)
        if search:
            queryset = queryset.filter(
                Q(name__icontains=search) | 
                Q(description__icontains=search)
            )
        
        # Filter by active status
        is_active = self.request.query_params.get('is_active', None)
        if is_active is not None:
            queryset = queryset.filter(is_active=is_active.lower() == 'true')
        
        return queryset.order_by('-created_at')
    
    def perform_create(self, serializer):
        """Set the created_by field to current user"""
        serializer.save(created_by=self.request.user)


class DynamicFormDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update, or delete a dynamic form"""
    permission_classes = [IsAuthenticated]
    
    def get_serializer_class(self):
        if self.request.method in ['PUT', 'PATCH']:
            return DynamicFormCreateSerializer
        return DynamicFormSerializer
    
    def get_queryset(self):
        return DynamicForm.objects.all()


# Form Field Views
class FormFieldListCreateView(generics.ListCreateAPIView):
    """List and create form fields for a specific form"""
    serializer_class = FormFieldSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        form_id = self.kwargs['form_id']
        return FormField.objects.filter(form_id=form_id).order_by('order')
    
    def perform_create(self, serializer):
        """Set the form for the field"""
        form_id = self.kwargs['form_id']
        form = get_object_or_404(DynamicForm, id=form_id)
        serializer.save(form=form)


class FormFieldDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update, or delete a form field"""
    serializer_class = FormFieldSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        form_id = self.kwargs['form_id']
        return FormField.objects.filter(form_id=form_id)


# Employee Views
class EmployeeListCreateView(generics.ListCreateAPIView):
    """List and create employees"""
    permission_classes = [IsAuthenticated]
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return EmployeeCreateSerializer
        return EmployeeSerializer
    
    def get_queryset(self):
        """Filter employees by form and search"""
        queryset = Employee.objects.all()
        
        # Filter by form
        form_id = self.request.query_params.get('form_id', None)
        if form_id:
            queryset = queryset.filter(form_id=form_id)
        
        # Search in employee data
        search = self.request.query_params.get('search', None)
        if search:
            # This is a basic search - you might want to implement more sophisticated search
            queryset = queryset.filter(
                Q(form__name__icontains=search) |
                Q(data__icontains=search)
            )
        
        return queryset.order_by('-created_at')
    
    def perform_create(self, serializer):
        """Set the created_by field to current user"""
        serializer.save(created_by=self.request.user)


class EmployeeDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update, or delete an employee"""
    permission_classes = [IsAuthenticated]
    
    def get_serializer_class(self):
        if self.request.method in ['PUT', 'PATCH']:
            return EmployeeCreateSerializer
        return EmployeeSerializer
    
    def get_queryset(self):
        return Employee.objects.all()


# Custom API Views
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def form_fields_by_form(request, form_id):
    """Get all fields for a specific form"""
    try:
        form = DynamicForm.objects.get(id=form_id)
        fields = form.fields.all().order_by('order')
        serializer = FormFieldSerializer(fields, many=True)
        return Response({
            'success': True,
            'form': DynamicFormSerializer(form).data,
            'fields': serializer.data
        })
    except DynamicForm.DoesNotExist:
        return Response({
            'success': False,
            'message': 'Form not found'
        }, status=status.HTTP_404_NOT_FOUND)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def employees_by_form(request, form_id):
    """Get all employees for a specific form"""
    try:
        form = DynamicForm.objects.get(id=form_id)
        employees = form.employees.all().order_by('-created_at')
        serializer = EmployeeSerializer(employees, many=True)
        return Response({
            'success': True,
            'form': DynamicFormSerializer(form).data,
            'employees': serializer.data,
            'count': employees.count()
        })
    except DynamicForm.DoesNotExist:
        return Response({
            'success': False,
            'message': 'Form not found'
        }, status=status.HTTP_404_NOT_FOUND)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def dashboard_stats(request):
    """Get dashboard statistics"""
    total_forms = DynamicForm.objects.count()
    active_forms = DynamicForm.objects.filter(is_active=True).count()
    total_employees = Employee.objects.count()
    total_fields = FormField.objects.count()
    
    return Response({
        'success': True,
        'stats': {
            'total_forms': total_forms,
            'active_forms': active_forms,
            'total_employees': total_employees,
            'total_fields': total_fields
        }
    })


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def bulk_create_fields(request, form_id):
    """Bulk create form fields"""
    try:
        form = DynamicForm.objects.get(id=form_id)
        fields_data = request.data.get('fields', [])
        
        if not fields_data:
            return Response({
                'success': False,
                'message': 'No fields provided'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        created_fields = []
        for field_data in fields_data:
            field_data['form'] = form.id
            serializer = FormFieldSerializer(data=field_data)
            if serializer.is_valid():
                field = serializer.save(form=form)
                created_fields.append(field)
            else:
                return Response({
                    'success': False,
                    'message': 'Invalid field data',
                    'errors': serializer.errors
                }, status=status.HTTP_400_BAD_REQUEST)
        
        return Response({
            'success': True,
            'message': f'{len(created_fields)} fields created successfully',
            'fields': FormFieldSerializer(created_fields, many=True).data
        }, status=status.HTTP_201_CREATED)
        
    except DynamicForm.DoesNotExist:
        return Response({
            'success': False,
            'message': 'Form not found'
        }, status=status.HTTP_404_NOT_FOUND)