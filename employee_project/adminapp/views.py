from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.core.paginator import Paginator
from django.db.models import Q
from django.views.decorators.csrf import ensure_csrf_cookie
import json
from .models import DynamicForm, FormField, Employee
from .forms import DynamicFormForm, FormFieldFormSet, CustomFormFieldFormSet, EmployeeForm, EmployeeSearchForm
import json

# Create your views here.

@login_required
def index(request):
    """Admin dashboard"""
    print(f"DEBUG: admin index called - User: {request.user.username}")
    print(f"DEBUG: User is_superuser: {request.user.is_superuser}, is_staff: {request.user.is_staff}")
    
    # Get statistics
    total_forms = DynamicForm.objects.count()
    total_employees = Employee.objects.count()
    active_forms = DynamicForm.objects.filter(is_active=True).count()
    total_fields = FormField.objects.count()
    
    # Get recent data
    recent_forms = DynamicForm.objects.filter(is_active=True)[:5]
    recent_employees = Employee.objects.filter(is_active=True)[:5]
    
    print(f"DEBUG: Total forms: {total_forms}, Total employees: {total_employees}")
    
    context = {
        'total_forms': total_forms,
        'total_employees': total_employees,
        'active_forms': active_forms,
        'total_fields': total_fields,
        'recent_forms': recent_forms,
        'recent_employees': recent_employees,
    }
    print("DEBUG: Rendering admin/index.html")
    return render(request, 'admin/index.html', context)

@login_required
def form_list(request):
    """List all dynamic forms"""
    forms = DynamicForm.objects.all()
    
    # Search functionality
    search_query = request.GET.get('search', '')
    if search_query:
        forms = forms.filter(
            Q(name__icontains=search_query) | 
            Q(description__icontains=search_query)
        )
    
    # Pagination
    paginator = Paginator(forms, 10)
    page_number = request.GET.get('page')
    forms = paginator.get_page(page_number)
    
    context = {
        'forms': forms,
        'search_query': search_query,
    }
    return render(request, 'admin/form_list.html', context)

@login_required
def form_create(request):
    """Create a new dynamic form (basic info only)"""
    if request.method == 'POST':
        form = DynamicFormForm(request.POST)
        
        if form.is_valid():
            try:
                dynamic_form = form.save(commit=False)
                dynamic_form.created_by = request.user
                dynamic_form.save()
                
                messages.success(request, f'Form "{dynamic_form.name}" created successfully! You can now add fields to it.')
                return redirect('adminapp:form_list')
            except Exception as e:
                print(f"DEBUG: Error saving form: {e}")
                import traceback
                traceback.print_exc()
                messages.error(request, f'Error creating form: {e}')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = DynamicFormForm()
    
    context = {
        'form': form,
        'title': 'Create New Form'
    }
    return render(request, 'admin/form_create.html', context)

@login_required
@ensure_csrf_cookie
def form_edit_fields(request, form_id):
    """Edit form fields dynamically"""
    dynamic_form = get_object_or_404(DynamicForm, id=form_id)
    
    if request.method == 'POST':
        print(f"DEBUG: POST request received for form {form_id}")
        print(f"DEBUG: POST data keys: {list(request.POST.keys())}")
        
        # Check if we have any formset data
        formset_data = {k: v for k, v in request.POST.items() if k.startswith('formfield_set')}
        print(f"DEBUG: Formset data keys: {list(formset_data.keys())}")
        
        formset = CustomFormFieldFormSet(request.POST, instance=dynamic_form)
        
        print(f"DEBUG: Formset is valid: {formset.is_valid()}")
        print(f"DEBUG: Formset total forms: {formset.total_form_count()}")
        print(f"DEBUG: Formset initial forms: {formset.initial_form_count()}")
        
        if not formset.is_valid():
            print(f"DEBUG: Formset errors: {formset.errors}")
            print(f"DEBUG: Formset non-form errors: {formset.non_form_errors()}")
            for i, form_item in enumerate(formset):
                if not form_item.is_valid():
                    print(f"DEBUG: Form {i} errors: {form_item.errors}")
                    print(f"DEBUG: Form {i} data: {form_item.data}")
                    print(f"DEBUG: Form {i} cleaned_data: {getattr(form_item, 'cleaned_data', 'No cleaned_data')}")
        
        if formset.is_valid():
            try:
                print("DEBUG: Formset is valid, attempting to save...")
                
                # Save the formset
                saved_forms = formset.save()
                print(f"DEBUG: Saved {len(saved_forms)} form fields")
                for i, field in enumerate(saved_forms):
                    print(f"DEBUG: Field {i}: {field.label} ({field.field_type})")
                
                # Also save any deleted forms
                deleted_forms = formset.deleted_objects
                if deleted_forms:
                    print(f"DEBUG: Deleted {len(deleted_forms)} form fields")
                    for field in deleted_forms:
                        print(f"DEBUG: Deleted field: {field.label}")
                
                # Check if this is an AJAX request
                if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                    return JsonResponse({
                        'success': True,
                        'message': f'Form fields updated successfully! {len(saved_forms)} fields saved.',
                        'redirect_url': f'/admin/forms/{dynamic_form.id}/'
                    })
                else:
                    messages.success(request, f'Form fields updated successfully! {len(saved_forms)} fields saved.')
                    return redirect('adminapp:form_detail', form_id=dynamic_form.id)
            except Exception as e:
                print(f"DEBUG: Error saving form fields: {e}")
                import traceback
                traceback.print_exc()
                
                # Check if this is an AJAX request
                if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                    return JsonResponse({
                        'success': False,
                        'message': f'Error updating form fields: {e}',
                        'errors': {}
                    })
                else:
                    messages.error(request, f'Error updating form fields: {e}')
        else:
            print("DEBUG: Formset is not valid, checking for specific issues...")
            # Try to save anyway to see what happens
            try:
                print("DEBUG: Attempting to save invalid formset to see what happens...")
                saved_forms = formset.save()
                print(f"DEBUG: Surprisingly saved {len(saved_forms)} form fields")
                
                # Check if this is an AJAX request
                if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                    return JsonResponse({
                        'success': True,
                        'message': f'Form fields updated successfully! {len(saved_forms)} fields saved.',
                        'redirect_url': f'/admin/forms/{dynamic_form.id}/'
                    })
                else:
                    messages.success(request, f'Form fields updated successfully! {len(saved_forms)} fields saved.')
                    return redirect('adminapp:form_detail', form_id=dynamic_form.id)
            except Exception as e:
                print(f"DEBUG: Save failed as expected: {e}")
                
                # Check if this is an AJAX request
                if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                    return JsonResponse({
                        'success': False,
                        'message': 'Please correct the errors below.',
                        'errors': {}
                    })
                else:
                    messages.error(request, 'Please correct the errors below.')
    else:
        formset = CustomFormFieldFormSet(instance=dynamic_form)
        print(f"DEBUG: GET request - formset created with {len(formset)} forms")
        print(f"DEBUG: Existing fields: {[f.label for f in dynamic_form.fields.all()]}")
    
    context = {
        'dynamic_form': dynamic_form,
        'formset': formset,
        'title': f'Manage Fields - {dynamic_form.name}'
    }
    return render(request, 'admin/form_edit_fields.html', context)

@login_required
def form_detail(request, form_id):
    """View form details and fields"""
    dynamic_form = get_object_or_404(DynamicForm, id=form_id)
    fields = dynamic_form.fields.all()
    
    context = {
        'dynamic_form': dynamic_form,
        'fields': fields,
    }
    return render(request, 'admin/form_detail.html', context)

@login_required
@ensure_csrf_cookie
def form_edit(request, form_id):
    """Edit an existing dynamic form"""
    dynamic_form = get_object_or_404(DynamicForm, id=form_id)
    
    if request.method == 'POST':
        form = DynamicFormForm(request.POST, instance=dynamic_form)
        formset = CustomFormFieldFormSet(request.POST, instance=dynamic_form)
        
        print(f"DEBUG: Edit form is valid: {form.is_valid()}")
        print(f"DEBUG: Edit formset is valid: {formset.is_valid()}")
        
        if not form.is_valid():
            print(f"DEBUG: Edit form errors: {form.errors}")
            
        if not formset.is_valid():
            print(f"DEBUG: Edit formset errors: {formset.errors}")
            for i, form_item in enumerate(formset):
                if not form_item.is_valid():
                    print(f"DEBUG: Edit form {i} errors: {form_item.errors}")
        
        if form.is_valid() and formset.is_valid():
            try:
                form.save()
                saved_forms = formset.save()
                
                print(f"DEBUG: Updated form with {len(saved_forms)} form fields")
                for i, field in enumerate(saved_forms):
                    print(f"DEBUG: Updated field {i}: {field.label} ({field.field_type})")
                
                # Check if this is an AJAX request
                if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                    return JsonResponse({
                        'success': True,
                        'message': f'Form "{dynamic_form.name}" updated successfully with {len(saved_forms)} fields!',
                        'redirect_url': f'/admin/forms/{dynamic_form.id}/'
                    })
                else:
                    messages.success(request, f'Form "{dynamic_form.name}" updated successfully with {len(saved_forms)} fields!')
                    return redirect('adminapp:form_detail', form_id=dynamic_form.id)
            except Exception as e:
                print(f"DEBUG: Error updating form: {e}")
                import traceback
                traceback.print_exc()
                
                # Check if this is an AJAX request
                if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                    return JsonResponse({
                        'success': False,
                        'message': f'Error updating form: {e}',
                        'errors': {}
                    })
                else:
                    messages.error(request, f'Error updating form: {e}')
        else:
            print("DEBUG: Edit form validation failed")
            if not form.is_valid():
                print(f"DEBUG: Edit form errors: {form.errors}")
            if not formset.is_valid():
                print(f"DEBUG: Edit formset errors: {formset.errors}")
            
            # Check if this is an AJAX request
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                # Collect all errors
                all_errors = {}
                if not form.is_valid():
                    all_errors.update(form.errors)
                if not formset.is_valid():
                    all_errors.update(formset.errors)
                
                return JsonResponse({
                    'success': False,
                    'message': 'Please correct the errors below.',
                    'errors': all_errors
                })
            else:
                messages.error(request, 'Please correct the errors below.')
    else:
        form = DynamicFormForm(instance=dynamic_form)
        formset = CustomFormFieldFormSet(instance=dynamic_form)
        print(f"DEBUG: Loading edit form for: {dynamic_form.name}")
        print(f"DEBUG: Existing fields count: {dynamic_form.fields.count()}")
    
    context = {
        'form': form,
        'formset': formset,
        'dynamic_form': dynamic_form,
        'title': f'Edit Form: {dynamic_form.name}'
    }
    return render(request, 'admin/form_edit.html', context)

@login_required
def form_delete(request, form_id):
    """Delete a dynamic form"""
    dynamic_form = get_object_or_404(DynamicForm, id=form_id)
    
    if request.method == 'POST':
        form_name = dynamic_form.name
        dynamic_form.delete()
        messages.success(request, f'Form "{form_name}" deleted successfully!')
        return redirect('adminapp:form_list')
    
    context = {
        'dynamic_form': dynamic_form,
    }
    return render(request, 'admin/form_delete.html', context)

@login_required
def employee_list(request):
    """List all employees"""
    employees = Employee.objects.all()
    search_form = EmployeeSearchForm(request.GET)
    
    if search_form.is_valid():
        search_query = search_form.cleaned_data.get('search')
        form_filter = search_form.cleaned_data.get('form_filter')
        
        if search_query:
            # Search in JSON data - this is a simple approach
            # For production, consider using PostgreSQL JSONField queries
            employees = employees.filter(
                Q(data__icontains=search_query)
            )
        
        if form_filter:
            employees = employees.filter(form=form_filter)
    
    # Pagination
    paginator = Paginator(employees, 10)
    page_number = request.GET.get('page')
    employees = paginator.get_page(page_number)
    
    context = {
        'employees': employees,
        'search_form': search_form,
    }
    return render(request, 'admin/employee_list.html', context)

@login_required
def employee_create(request, form_id):
    """Create a new employee using a specific form"""
    dynamic_form = get_object_or_404(DynamicForm, id=form_id)
    
    if request.method == 'POST':
        print(f"DEBUG: Creating employee for form {form_id}")
        print(f"DEBUG: POST data: {request.POST}")
        
        form = EmployeeForm(request.POST, dynamic_form=dynamic_form)
        
        print(f"DEBUG: Form is valid: {form.is_valid()}")
        if not form.is_valid():
            print(f"DEBUG: Form errors: {form.errors}")
        
        if form.is_valid():
            try:
                employee = form.save(commit=False)
                employee.created_by = request.user
                employee.form = dynamic_form
                employee.save()
                
                print(f"DEBUG: Employee created successfully with ID: {employee.id}")
                print(f"DEBUG: Employee data: {employee.data}")
                
                messages.success(request, 'Employee created successfully!')
                return redirect('adminapp:employee_detail', employee_id=employee.id)
            except Exception as e:
                print(f"DEBUG: Error creating employee: {e}")
                import traceback
                traceback.print_exc()
                messages.error(request, f'Error creating employee: {e}')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = EmployeeForm(dynamic_form=dynamic_form)
        form.fields['form'].initial = dynamic_form
        print(f"DEBUG: GET request - form created with {len(dynamic_form.fields.all())} dynamic fields")
        print(f"DEBUG: Dynamic form fields: {[f'{f.id}: {f.label} ({f.field_type})' for f in dynamic_form.fields.all()]}")
        print(f"DEBUG: Form fields created: {list(form.fields.keys())}")
    
    context = {
        'form': form,
        'dynamic_form': dynamic_form,
        'title': f'Create Employee - {dynamic_form.name}'
    }
    return render(request, 'admin/employee_create.html', context)

@login_required
def employee_detail(request, employee_id):
    """View employee details"""
    employee = get_object_or_404(Employee, id=employee_id)
    
    context = {
        'employee': employee,
    }
    return render(request, 'admin/employee_detail.html', context)

@login_required
def employee_edit(request, employee_id):
    """Edit an existing employee"""
    employee = get_object_or_404(Employee, id=employee_id)
    
    if request.method == 'POST':
        form = EmployeeForm(request.POST, instance=employee, dynamic_form=employee.form)
        
        if form.is_valid():
            form.save()
            
            messages.success(request, 'Employee updated successfully!')
            return redirect('adminapp:employee_detail', employee_id=employee.id)
    else:
        form = EmployeeForm(instance=employee, dynamic_form=employee.form)
    
    context = {
        'form': form,
        'employee': employee,
        'dynamic_form': employee.form,
        'title': f'Edit Employee - {employee.form.name}'
    }
    return render(request, 'admin/employee_create.html', context)

@login_required
def employee_delete(request, employee_id):
    """Delete an employee"""
    employee = get_object_or_404(Employee, id=employee_id)
    
    if request.method == 'POST':
        employee_name = str(employee)
        employee.delete()
        messages.success(request, f'Employee "{employee_name}" deleted successfully!')
        return redirect('adminapp:employee_list')
    
    context = {
        'employee': employee,
    }
    return render(request, 'admin/employee_delete.html', context)

# AJAX views for dynamic form functionality
@login_required
def add_form_field(request):
    """AJAX view to add a new form field"""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            form_id = data.get('form_id')
            label = data.get('label')
            field_type = data.get('field_type')
            
            if not all([form_id, label, field_type]):
                return JsonResponse({'error': 'Missing required fields'}, status=400)
            
            dynamic_form = get_object_or_404(DynamicForm, id=form_id)
            
            # Create new form field
            form_field = FormField.objects.create(
                form=dynamic_form,
                label=label,
                field_type=field_type,
                order=dynamic_form.fields.count()
            )
            
            return JsonResponse({
                'success': True,
                'field_id': form_field.id,
                'message': 'Field added successfully'
            })
            
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
    
    return JsonResponse({'error': 'Invalid request method'}, status=405)

@login_required
def update_field_order(request):
    """AJAX view to update field order"""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            field_orders = data.get('field_orders', [])
            
            for item in field_orders:
                field_id = item.get('field_id')
                order = item.get('order')
                
                if field_id and order is not None:
                    FormField.objects.filter(id=field_id).update(order=order)
            
            return JsonResponse({'success': True, 'message': 'Field order updated successfully'})
            
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
    
    return JsonResponse({'error': 'Invalid request method'}, status=405)