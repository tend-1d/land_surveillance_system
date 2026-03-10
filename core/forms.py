from django import forms

from .models import AnalysisJob, VerificationReport


class DateInput(forms.DateInput):
    input_type = 'date'


class VerificationReportForm(forms.ModelForm):
    class Meta:
        model = VerificationReport
        fields = ['field_status', 'ranger_notes', 'photo']
        widgets = {
            'field_status': forms.Select(attrs={'class': 'form-select'}),
            'ranger_notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'photo': forms.ClearableFileInput(attrs={'class': 'form-control'}),
        }


class AnalysisJobForm(forms.ModelForm):
    class Meta:
        model = AnalysisJob
        fields = ['aoi', 'name', 'start_date', 'end_date', 'summary']
        widgets = {
            'aoi': forms.Select(attrs={'class': 'form-select'}),
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'start_date': DateInput(attrs={'class': 'form-control'}),
            'end_date': DateInput(attrs={'class': 'form-control'}),
            'summary': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
        }
