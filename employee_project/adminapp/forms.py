from django import forms
from django.forms import inlineformset_factory
from .models import DynamicForm, FormField, Employee
import json

class OptionsField(forms.CharField):
    """Custom field to handle options input as plain text and convert to JSON"""
    
    def __init__(self, *args, **kwargs):
        kwargs.setdefault('widget', forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 3,
            'placeholder': 'Enter options separated by new lines (for select/radio/checkbox fields)'
        }))
        super().__init__(*args, **kwargs)
    
    def to_python(self, value):
        """Convert the input value to Python object"""
        if not value:
            return None
        
        # If it's already a list or dict, return as is
        if isinstance(value, (list, dict)):
            return value
        
        # If it's a string, convert to list
        if isinstance(value, str):
            # Split by newlines and clean up
            options_list = [opt.strip() for opt in value.split('\n') if opt.strip()]
            return options_list if options_list else None
        
        return value
    
    def validate(self, value):
        """Validate the converted value"""
        if value is None:
            return
        
        # Check if it's a valid list
        if not isinstance(value, list):
            raise forms.ValidationError("Options must be a list")
        
        # Check if all items are strings
        for item in value:
            if not isinstance(item, str):
                raise forms.ValidationError("All options must be strings")

class DynamicFormForm(forms.ModelForm):
    """Form for creating/editing dynamic forms"""
    
    class Meta:
        model = DynamicForm
        fields = ['name', 'description', 'is_active']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter form name'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Enter form description (optional)'
            }),
            'is_active': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            })
        }

class FormFieldForm(forms.ModelForm):
    """Form for creating/editing form fields"""
    
    # Use custom field for options
    options = OptionsField(required=False)
    
    class Meta:
        model = FormField
        fields = ['label', 'field_type', 'is_required', 'placeholder', 'help_text', 'order', 'options']
        widgets = {
            'label': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter field label'
            }),
            'field_type': forms.Select(attrs={
                'class': 'form-control'
            }),
            'is_required': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
            'placeholder': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter placeholder text (optional)'
            }),
            'help_text': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 2,
                'placeholder': 'Enter help text (optional)'
            }),
            'order': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '0'
            })
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Set the choices for field_type
        self.fields['field_type'].choices = FormField.FIELD_TYPES
    
    def clean(self):
        """Clean the entire form"""
        cleaned_data = super().clean()
        label = cleaned_data.get('label')
        field_type = cleaned_data.get('field_type')
        
        print(f"DEBUG: FormFieldForm.clean() - label: '{label}', field_type: '{field_type}'")
        
        # If both label and field_type are empty, this is likely an empty form
        if not label and not field_type:
            print("DEBUG: Empty form detected, skipping validation")
            # For empty forms, we need to return empty cleaned_data but not raise an error
            return {}
        
        # If label is provided but field_type is not, it's an error
        if label and not field_type:
            print("DEBUG: Label provided but no field type")
            raise forms.ValidationError("Field type is required when label is provided.")
        
        # If field_type is provided but label is not, it's an error
        if field_type and not label:
            print("DEBUG: Field type provided but no label")
            raise forms.ValidationError("Label is required when field type is provided.")
        
        print(f"DEBUG: Form validation passed for '{label}' ({field_type})")
        return cleaned_data
    

# Create inline formset for form fields
FormFieldFormSet = inlineformset_factory(
    DynamicForm,
    FormField,
    form=FormFieldForm,
    extra=0,  # Start with one extra form for new forms
    can_delete=True,
    can_delete_extra=True,
    min_num=0,
    validate_min=False,
    validate_max=False,
    fields=['label', 'field_type', 'is_required', 'placeholder', 'help_text', 'order', 'options']
)

# Create a custom formset with the correct prefix
class CustomFormFieldFormSet(FormFieldFormSet):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.prefix = 'formfield_set'
        print(f"DEBUG: CustomFormFieldFormSet initialized with prefix: {self.prefix}")
    
    def clean(self):
        """Custom clean method to handle empty forms"""
        print(f"DEBUG: CustomFormFieldFormSet.clean() called")
        
        # Get all forms that have data
        forms_with_data = []
        for form in self.forms:
            if form.cleaned_data and (form.cleaned_data.get('label') or form.cleaned_data.get('field_type')):
                forms_with_data.append(form)
                print(f"DEBUG: Form with data: {form.cleaned_data.get('label')} ({form.cleaned_data.get('field_type')})")
        
        print(f"DEBUG: Found {len(forms_with_data)} forms with data out of {len(self.forms)} total forms")
        
        # Check for duplicate labels
        labels = [form.cleaned_data.get('label') for form in forms_with_data if form.cleaned_data.get('label')]
        if len(labels) != len(set(labels)):
            raise forms.ValidationError("Field labels must be unique.")
        
        return super().clean()

class EmployeeForm(forms.ModelForm):
    """Dynamic form for employee creation/editing"""
    
    def __init__(self, *args, **kwargs):
        self.dynamic_form = kwargs.pop('dynamic_form', None)
        super().__init__(*args, **kwargs)
        
        print(f"DEBUG: EmployeeForm init - dynamic_form: {self.dynamic_form}")
        if self.dynamic_form:
            print(f"DEBUG: Dynamic form has {len(self.dynamic_form.fields.all())} fields")
            for field in self.dynamic_form.fields.all():
                print(f"DEBUG: Processing field {field.id}: {field.label} ({field.field_type})")
            # Add dynamic fields based on the form configuration
            for field in self.dynamic_form.fields.all():
                field_name = f"field_{field.id}"
                
                # Set initial value if editing existing employee
                initial_value = ''
                if self.instance and self.instance.pk:
                    initial_value = self.instance.get_field_value(field.label)
                
                # Create form field based on field type
                if field.field_type == 'text':
                    self.fields[field_name] = forms.CharField(
                        label=field.label,
                        required=field.is_required,
                        initial=initial_value,
                        widget=forms.TextInput(attrs={
                            'class': 'form-control',
                            'placeholder': field.placeholder or ''
                        }),
                        help_text=field.help_text
                    )
                elif field.field_type == 'number':
                    self.fields[field_name] = forms.DecimalField(
                        label=field.label,
                        required=field.is_required,
                        initial=initial_value,
                        widget=forms.NumberInput(attrs={
                            'class': 'form-control',
                            'placeholder': field.placeholder or ''
                        }),
                        help_text=field.help_text
                    )
                elif field.field_type == 'email':
                    self.fields[field_name] = forms.EmailField(
                        label=field.label,
                        required=field.is_required,
                        initial=initial_value,
                        widget=forms.EmailInput(attrs={
                            'class': 'form-control',
                            'placeholder': field.placeholder or ''
                        }),
                        help_text=field.help_text
                    )
                elif field.field_type == 'date':
                    self.fields[field_name] = forms.DateField(
                        label=field.label,
                        required=field.is_required,
                        initial=initial_value,
                        widget=forms.DateInput(attrs={
                            'class': 'form-control',
                            'type': 'date'
                        }),
                        help_text=field.help_text
                    )
                elif field.field_type == 'password':
                    self.fields[field_name] = forms.CharField(
                        label=field.label,
                        required=field.is_required,
                        initial=initial_value,
                        widget=forms.PasswordInput(attrs={
                            'class': 'form-control',
                            'placeholder': field.placeholder or ''
                        }),
                        help_text=field.help_text
                    )
                elif field.field_type == 'textarea':
                    self.fields[field_name] = forms.CharField(
                        label=field.label,
                        required=field.is_required,
                        initial=initial_value,
                        widget=forms.Textarea(attrs={
                            'class': 'form-control',
                            'rows': 3,
                            'placeholder': field.placeholder or ''
                        }),
                        help_text=field.help_text
                    )
                elif field.field_type == 'select':
                    choices = [(opt, opt) for opt in (field.options or [])]
                    self.fields[field_name] = forms.ChoiceField(
                        label=field.label,
                        required=field.is_required,
                        initial=initial_value,
                        choices=choices,
                        widget=forms.Select(attrs={
                            'class': 'form-control'
                        }),
                        help_text=field.help_text
                    )
                elif field.field_type == 'radio':
                    choices = [(opt, opt) for opt in (field.options or [])]
                    self.fields[field_name] = forms.ChoiceField(
                        label=field.label,
                        required=field.is_required,
                        initial=initial_value,
                        choices=choices,
                        widget=forms.RadioSelect(attrs={
                            'class': 'form-check-input'
                        }),
                        help_text=field.help_text
                    )
                elif field.field_type == 'checkbox':
                    choices = [(opt, opt) for opt in (field.options or [])]
                    self.fields[field_name] = forms.MultipleChoiceField(
                        label=field.label,
                        required=field.is_required,
                        initial=initial_value.split(',') if initial_value else [],
                        choices=choices,
                        widget=forms.CheckboxSelectMultiple(attrs={
                            'class': 'form-check-input'
                        }),
                        help_text=field.help_text
                    )
                else:
                    # For any field type not handled above, create a basic text field
                    self.fields[field_name] = forms.CharField(
                        label=field.label,
                        required=field.is_required,
                        initial=initial_value,
                        widget=forms.TextInput(attrs={
                            'class': 'form-control',
                            'placeholder': field.placeholder or ''
                        }),
                        help_text=field.help_text
                    )
            
            print(f"DEBUG: EmployeeForm - Total fields created: {len(self.fields)}")
            print(f"DEBUG: EmployeeForm - Field names: {list(self.fields.keys())}")
    
    class Meta:
        model = Employee
        fields = ['form', 'is_active']
        widgets = {
            'form': forms.HiddenInput(),
            'is_active': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            })
        }
    
    def save(self, commit=True):
        """Override save to handle dynamic field data"""
        employee = super().save(commit=False)
        
        if self.dynamic_form:
            # Collect all dynamic field values
            field_data = {}
            for field in self.dynamic_form.fields.all():
                field_name = f"field_{field.id}"
                if field_name in self.cleaned_data:
                    value = self.cleaned_data[field_name]
                    # Handle checkbox multiple values
                    if field.field_type == 'checkbox' and isinstance(value, list):
                        value = ','.join(value)
                    # Convert Decimal to string for JSON serialization
                    elif hasattr(value, '__class__') and value.__class__.__name__ == 'Decimal':
                        value = str(value)
                    # Convert date to string for JSON serialization
                    elif hasattr(value, 'strftime'):
                        value = value.strftime('%Y-%m-%d')
                    field_data[field.label] = value
            
            employee.data = field_data
        
        if commit:
            employee.save()
        
        return employee

class EmployeeSearchForm(forms.Form):
    """Form for searching employees"""
    search = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Search employees...'
        })
    )
    
    form_filter = forms.ModelChoiceField(
        queryset=DynamicForm.objects.filter(is_active=True),
        required=False,
        empty_label="All Forms",
        widget=forms.Select(attrs={
            'class': 'form-control'
        })
    )
