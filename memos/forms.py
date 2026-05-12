from django import forms
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Submit, Row, Column, Field
from .models import Memo, MemoCategory


class MemoForm(forms.ModelForm):
    class Meta:
        model = Memo
        fields = ('title', 'content', 'category', 'priority', 'recipient_departments', 'recipient_users', 'requires_acknowledgement')
        widgets = {
            'content': forms.Textarea(attrs={'rows': 8}),
            'recipient_departments': forms.CheckboxSelectMultiple(),
            'recipient_users': forms.CheckboxSelectMultiple(),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from departments.models import Department
        from accounts.models import CustomUser
        self.fields['recipient_departments'].queryset = Department.objects.filter(is_active=True)
        self.fields['recipient_users'].queryset = CustomUser.objects.filter(is_active=True, role='hod')
        self.helper = FormHelper()
        self.helper.layout = Layout(
            'title',
            Row(Column('category', css_class='col-md-6'), Column('priority', css_class='col-md-6')),
            'content',
            'recipient_departments',
            'recipient_users',
            'requires_acknowledgement',
            Submit('save_draft', 'Save as Draft', css_class='btn btn-secondary me-2'),
            Submit('send', 'Send Memo', css_class='btn btn-primary'),
        )
