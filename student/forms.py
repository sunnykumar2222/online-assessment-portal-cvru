from django import forms
from .models import StudentInfo
from django.contrib.auth.models import User

class StudentForm(forms.ModelForm):
    
    class Meta():
        model = User
        fields = ['username', 'email', 'password']
        widgets = {
            'password': forms.PasswordInput(attrs = {'id':'passwordfield','class':'form-control'}),
            'email' : forms.EmailInput(attrs = {'id':'emailfield','class':'form-control'}),
            'username' : forms.TextInput(attrs = {'id':'usernamefield','class':'form-control'})
        }

class StudentInfoForm(forms.ModelForm):
    class Meta():
        model = StudentInfo
        # --- WE ADDED 'parent_email' TO THIS LIST ---
        fields = ['address', 'stream', 'roll_number', 'mobile_number', 'parent_email', 'picture']
        
        widgets = {
            'address': forms.Textarea(attrs={'class':'form-control'}),
            'stream' : forms.TextInput(attrs={'class':'form-control'}),
            
            # --- ADD THESE NEW WIDGETS ---
            'roll_number': forms.TextInput(attrs={'class':'form-control', 'placeholder': 'e.g., CS-2026-001'}),
            'mobile_number': forms.TextInput(attrs={'class':'form-control', 'placeholder': 'e.g., +91 9876543210'}),
            # -----------------------------
            
            'parent_email': forms.EmailInput(attrs={'class':'form-control', 'placeholder': 'Parent\'s Email Address'})
        }