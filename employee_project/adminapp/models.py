from django.db import models
from django.contrib.auth.models import User
import json

# Create your models here.

class DynamicForm(models.Model):
    """Model to store dynamic form configurations"""
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, null=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return self.name

class FormField(models.Model):
    """Model to store individual form fields"""
    FIELD_TYPES = [
        ('text', 'Text'),
        ('number', 'Number'),
        ('email', 'Email'),
        ('date', 'Date'),
        ('password', 'Password'),
        ('textarea', 'Textarea'),
        ('select', 'Select'),
        ('checkbox', 'Checkbox'),
        ('radio', 'Radio'),
    ]
    
    form = models.ForeignKey(DynamicForm, on_delete=models.CASCADE, related_name='fields')
    label = models.CharField(max_length=100)
    field_type = models.CharField(max_length=20, choices=FIELD_TYPES)
    is_required = models.BooleanField(default=False)
    placeholder = models.CharField(max_length=200, blank=True, null=True)
    help_text = models.TextField(blank=True, null=True)
    order = models.PositiveIntegerField(default=0)
    options = models.JSONField(blank=True, null=True, help_text="JSON array for select/radio/checkbox options")
    validation_rules = models.JSONField(blank=True, null=True, help_text="JSON object for validation rules")
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['order', 'created_at']
        unique_together = ['form', 'label']
    
    def __str__(self):
        return f"{self.form.name} - {self.label}"

class Employee(models.Model):
    """Model to store employee data using dynamic forms"""
    form = models.ForeignKey(DynamicForm, on_delete=models.CASCADE, related_name='employees')
    data = models.JSONField(help_text="JSON object containing all form field values")
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        # Try to get a name field from the data, otherwise use ID
        name_field = self.data.get('name') or self.data.get('full_name') or self.data.get('employee_name')
        if name_field:
            return f"{name_field} (ID: {self.id})"
        return f"Employee {self.id}"
    
    def get_field_value(self, field_name):
        """Helper method to get field value from JSON data"""
        return self.data.get(field_name, '')
    
    def set_field_value(self, field_name, value):
        """Helper method to set field value in JSON data"""
        if not self.data:
            self.data = {}
        self.data[field_name] = value
