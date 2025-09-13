from rest_framework import serializers
from adminapp.models import DynamicForm, FormField, Employee
from django.contrib.auth.models import User


class UserSerializer(serializers.ModelSerializer):
    """Serializer for User model"""
    
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'date_joined']
        read_only_fields = ['id', 'date_joined']


class FormFieldSerializer(serializers.ModelSerializer):
    """Serializer for FormField model"""
    
    class Meta:
        model = FormField
        fields = [
            'id', 'label', 'field_type', 'is_required', 
            'placeholder', 'help_text', 'order', 'options', 
            'validation_rules', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class DynamicFormSerializer(serializers.ModelSerializer):
    """Serializer for DynamicForm model"""
    fields = FormFieldSerializer(many=True, read_only=True)
    created_by = UserSerializer(read_only=True)
    employees_count = serializers.SerializerMethodField()
    
    class Meta:
        model = DynamicForm
        fields = [
            'id', 'name', 'description', 'is_active', 
            'created_by', 'created_at', 'updated_at',
            'fields', 'employees_count'
        ]
        read_only_fields = ['id', 'created_by', 'created_at', 'updated_at']
    
    def get_employees_count(self, obj):
        """Get the count of employees using this form"""
        return obj.employees.count()


class DynamicFormCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating DynamicForm with fields"""
    fields = FormFieldSerializer(many=True, required=False)
    
    class Meta:
        model = DynamicForm
        fields = [
            'id', 'name', 'description', 'is_active', 'fields'
        ]
    
    def create(self, validated_data):
        """Create DynamicForm with associated fields"""
        fields_data = validated_data.pop('fields', [])
        dynamic_form = DynamicForm.objects.create(**validated_data)
        
        for field_data in fields_data:
            FormField.objects.create(form=dynamic_form, **field_data)
        
        return dynamic_form
    
    def update(self, instance, validated_data):
        """Update DynamicForm with associated fields"""
        fields_data = validated_data.pop('fields', [])
        
        # Update form instance
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        
        # Update fields
        if fields_data:
            # Clear existing fields
            instance.fields.all().delete()
            
            # Create new fields
            for field_data in fields_data:
                FormField.objects.create(form=instance, **field_data)
        
        return instance


class EmployeeSerializer(serializers.ModelSerializer):
    """Serializer for Employee model"""
    form = DynamicFormSerializer(read_only=True)
    created_by = UserSerializer(read_only=True)
    form_id = serializers.IntegerField(write_only=True)
    
    class Meta:
        model = Employee
        fields = [
            'id', 'form', 'form_id', 'data', 'is_active',
            'created_by', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_by', 'created_at', 'updated_at']
    
    def create(self, validated_data):
        """Create Employee with form validation"""
        form_id = validated_data.pop('form_id')
        try:
            form = DynamicForm.objects.get(id=form_id)
        except DynamicForm.DoesNotExist:
            raise serializers.ValidationError("Form with this ID does not exist.")
        
        validated_data['form'] = form
        return super().create(validated_data)


class EmployeeCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating Employee with dynamic data validation"""
    form_id = serializers.IntegerField()
    
    class Meta:
        model = Employee
        fields = ['form_id', 'data', 'is_active']
    
    def validate(self, data):
        """Validate employee data against form fields"""
        form_id = data.get('form_id')
        employee_data = data.get('data', {})
        
        try:
            form = DynamicForm.objects.get(id=form_id)
        except DynamicForm.DoesNotExist:
            raise serializers.ValidationError("Form with this ID does not exist.")
        
        # Validate required fields
        for field in form.fields.filter(is_required=True):
            if field.label not in employee_data:
                raise serializers.ValidationError(
                    f"Required field '{field.label}' is missing."
                )
        
        # Validate field types
        for field in form.fields.all():
            if field.label in employee_data:
                value = employee_data[field.label]
                
                if field.field_type == 'email' and value:
                    # Basic email validation
                    if '@' not in value:
                        raise serializers.ValidationError(
                            f"Field '{field.label}' must be a valid email address."
                        )
                
                elif field.field_type == 'number' and value:
                    try:
                        float(value)
                    except (ValueError, TypeError):
                        raise serializers.ValidationError(
                            f"Field '{field.label}' must be a valid number."
                        )
        
        return data
    
    def create(self, validated_data):
        """Create Employee with validated data"""
        form_id = validated_data.pop('form_id')
        form = DynamicForm.objects.get(id=form_id)
        validated_data['form'] = form
        return super().create(validated_data)


class LoginSerializer(serializers.Serializer):
    """Serializer for user login"""
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)


class RegisterSerializer(serializers.ModelSerializer):
    """Serializer for user registration"""
    password = serializers.CharField(write_only=True, min_length=8)
    password_confirm = serializers.CharField(write_only=True)
    
    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name', 'password', 'password_confirm']
    
    def validate(self, data):
        """Validate password confirmation"""
        if data['password'] != data['password_confirm']:
            raise serializers.ValidationError("Passwords do not match.")
        return data
    
    def create(self, validated_data):
        """Create user with hashed password"""
        validated_data.pop('password_confirm')
        password = validated_data.pop('password')
        user = User.objects.create_user(**validated_data)
        user.set_password(password)
        user.save()
        return user
