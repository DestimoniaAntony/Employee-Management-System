from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.forms import UserCreationForm
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
import json

# Create your views here.

def index(request):
    """Home page - redirect based on user type if logged in, otherwise show landing page"""
    print(f"DEBUG: index called - Method: {request.method}")
    print(f"DEBUG: User authenticated: {request.user.is_authenticated}")
    
    if request.user.is_authenticated:
        print(f"DEBUG: User authenticated - is_superuser: {request.user.is_superuser}, is_staff: {request.user.is_staff}")
        if request.user.is_superuser or request.user.is_staff:
            print("DEBUG: Redirecting to adminapp:index")
            return redirect('adminapp:index')
        else:
            print("DEBUG: Redirecting to employee_dashboard")
            return redirect('employee_app:employee_dashboard')
    
    print("DEBUG: Showing landing page")
    return render(request, 'authentication-login.html')

def user_login(request):
    """Universal login view for both admin and employees"""
    print(f"DEBUG: user_login called - Method: {request.method}")
    print(f"DEBUG: User authenticated: {request.user.is_authenticated}")
    
    if request.user.is_authenticated:
        print(f"DEBUG: User already authenticated - is_superuser: {request.user.is_superuser}, is_staff: {request.user.is_staff}")
        if request.user.is_superuser or request.user.is_staff:
            print("DEBUG: Redirecting to adminapp:index")
            return redirect('adminapp:index')
        else:
            print("DEBUG: Redirecting to employee_dashboard")
            return redirect('employee_app:employee_dashboard')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        print(f"DEBUG: POST data - username: {username}, password: {'*' * len(password) if password else 'None'}")
        
        if username and password:
            user = authenticate(request, username=username, password=password)
            print(f"DEBUG: Authentication result - user: {user}")
            
            if user is not None:
                print(f"DEBUG: User found - is_superuser: {user.is_superuser}, is_staff: {user.is_staff}")
                login(request, user)
                messages.success(request, f'Welcome back, {user.username}!')
                
                # Redirect to next page if specified
                next_page = request.GET.get('next')
                if next_page:
                    print(f"DEBUG: Redirecting to next page: {next_page}")
                    return redirect(next_page)
                
                # Redirect based on user type
                if user.is_superuser or user.is_staff:
                    print("DEBUG: Redirecting to adminapp:index")
                    return redirect('adminapp:index')
                else:
                    print("DEBUG: Redirecting to employee_dashboard")
                    return redirect('employee_app:employee_dashboard')
            else:
                print("DEBUG: Authentication failed - user is None")
                messages.error(request, 'Invalid username or password.')
        else:
            print("DEBUG: Missing username or password")
            messages.error(request, 'Please fill in all fields.')
    else:
        print("DEBUG: GET request - showing login form")
    
    return render(request, 'authentication-login.html')

def user_logout(request):
    """Universal logout view for both admin and employees"""
    if request.user.is_authenticated:
        username = request.user.username
        logout(request)
        messages.success(request, f'Goodbye, {username}! You have been logged out.')
    return redirect('employee_app:index')

@login_required
def employee_dashboard(request):
    """Employee dashboard - only accessible by regular users (not admin/staff)"""
    if request.user.is_superuser or request.user.is_staff:
        messages.error(request, 'Admin users should use the admin panel.')
        return redirect('adminapp:index')
    
    # Get employee data if exists
    from adminapp.models import Employee
    try:
        employee = Employee.objects.filter(
            data__icontains=request.user.username
        ).first()
    except:
        employee = None
    
    context = {
        'user': request.user,
        'employee': employee,
    }
    return render(request, 'employee_dashboard.html', context)

@login_required
def change_password(request):
    """Change password view for both admin and employees"""
    if request.method == 'POST':
        old_password = request.POST.get('old_password')
        new_password1 = request.POST.get('new_password1')
        new_password2 = request.POST.get('new_password2')
        
        if not request.user.check_password(old_password):
            messages.error(request, 'Your old password was entered incorrectly.')
            return render(request, 'admin/change_password.html')
        
        if new_password1 != new_password2:
            messages.error(request, 'The two password fields didn\'t match.')
            return render(request, 'admin/change_password.html')
        
        if len(new_password1) < 8:
            messages.error(request, 'Password must be at least 8 characters long.')
            return render(request, 'admin/change_password.html')
        
        request.user.set_password(new_password1)
        request.user.save()
        
        messages.success(request, 'Your password was successfully updated!')
        
        # Redirect based on user type
        if request.user.is_superuser or request.user.is_staff:
            return redirect('adminapp:index')
        else:
            return redirect('employee_app:employee_dashboard')
    
    return render(request, 'admin/change_password.html')

@login_required
def profile(request):
    """Profile view for both admin and employees"""
    # Get employee data if user is not admin
    employee = None
    if not (request.user.is_superuser or request.user.is_staff):
        from adminapp.models import Employee
        try:
            employee = Employee.objects.filter(
                data__icontains=request.user.username
            ).first()
        except:
            pass
    
    context = {
        'user': request.user,
        'employee': employee,
    }
    return render(request, 'admin/profile.html', context)

@login_required
def profile_wizard(request):
    """Profile wizard view for both admin and employees"""
    # Get employee data if user is not admin
    employee = None
    if not (request.user.is_superuser or request.user.is_staff):
        from adminapp.models import Employee
        try:
            employee = Employee.objects.filter(
                data__icontains=request.user.username
            ).first()
        except:
            pass
    
    if request.method == 'POST':
        # Handle form submission
        email = request.POST.get('email')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        
        # Update user information
        if email:
            request.user.email = email
        if first_name:
            request.user.first_name = first_name
        if last_name:
            request.user.last_name = last_name
        
        request.user.save()
        messages.success(request, 'Profile updated successfully!')
        
        # Redirect based on user type
        if request.user.is_superuser or request.user.is_staff:
            return redirect('adminapp:index')
        else:
            return redirect('employee_app:employee_dashboard')
    
    context = {
        'user': request.user,
        'employee': employee,
    }
    return render(request, 'admin/profile_wizard.html', context)

# AJAX login for API endpoints
@csrf_exempt
@require_http_methods(["POST"])
def ajax_login(request):
    """AJAX login endpoint for API authentication - supports both admin and employees"""
    try:
        data = json.loads(request.body)
        username = data.get('username')
        password = data.get('password')
        
        if not username or not password:
            return JsonResponse({
                'success': False,
                'error': 'Username and password are required'
            }, status=400)
        
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return JsonResponse({
                'success': True,
                'message': 'Login successful',
                'user': {
                    'id': user.id,
                    'username': user.username,
                    'email': user.email,
                    'is_staff': user.is_staff,
                    'is_superuser': user.is_superuser,
                    'user_type': 'admin' if (user.is_superuser or user.is_staff) else 'employee'
                },
                'redirect_url': '/admin/' if (user.is_superuser or user.is_staff) else '/employee-dashboard/'
            })
        else:
            return JsonResponse({
                'success': False,
                'error': 'Invalid credentials'
            }, status=401)
            
    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'error': 'Invalid JSON data'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)

@csrf_exempt
@require_http_methods(["POST"])
def ajax_logout(request):
    """AJAX logout endpoint"""
    if request.user.is_authenticated:
        logout(request)
        return JsonResponse({
            'success': True,
            'message': 'Logout successful'
        })
    else:
        return JsonResponse({
            'success': False,
            'error': 'User not authenticated'
        }, status=400)