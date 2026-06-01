from django.db import models
from django.forms import ModelForm
from django.contrib.auth.models import User
from datetime import datetime
from .questionpaper_models import Question_Paper
from django import forms
from django.utils import timezone

class Exam_Model(models.Model):
    professor = models.ForeignKey(User, limit_choices_to={'groups__name': "Professor"}, on_delete=models.CASCADE)
    name = models.CharField(max_length=50)
    total_marks = models.IntegerField()
    question_paper = models.ForeignKey(Question_Paper, on_delete=models.CASCADE, related_name='exams')
    start_time = models.DateTimeField(default=datetime.now)
    end_time = models.DateTimeField(default=datetime.now)
    subject = models.CharField(max_length=100, default="General")
    semester = models.IntegerField(default=1)
    

    def __str__(self):
        return self.name


class ExamForm(ModelForm):
    def __init__(self,professor,*args,**kwargs):
        super (ExamForm,self ).__init__(*args,**kwargs) 
        self.fields['question_paper'].queryset = Question_Paper.objects.filter(professor=professor)

    class Meta:
        model = Exam_Model
        fields = '__all__'
        exclude = ['professor']
        widgets = {
            'name': forms.TextInput(attrs = {'class':'form-control', 'placeholder': 'Exam Name'}),
            'total_marks' : forms.NumberInput(attrs = {'class':'form-control', 'placeholder': 'Total Marks'}),
            
            # --- THE STEP BYPASS FIX ---
            'start_time': forms.DateTimeInput(
                format='%Y-%m-%dT%H:%M', 
                attrs = {'class':'form-control', 'type': 'datetime-local', 'step': 'any'}
            ),
            'end_time': forms.DateTimeInput(
                format='%Y-%m-%dT%H:%M', 
                attrs = {'class':'form-control', 'type': 'datetime-local', 'step': 'any'}
            ),
            # ---------------------------
            
            'subject': forms.TextInput(attrs={'class':'form-control', 'placeholder': 'e.g., Computer Science, Mathematics'}),
            'semester': forms.NumberInput(attrs={'class':'form-control', 'placeholder': 'e.g., 1, 2, 3', 'min': '1', 'max': '8'}),
        }