from django import forms
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Submit, Row, Column
from .models import Department


class DepartmentForm(forms.ModelForm):
    class Meta:
        model = Department
        fields = ('name', 'code', 'description', 'hod', 'email', 'phone', 'location', 'established_year', 'is_active')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from accounts.models import CustomUser
        self.fields['hod'].queryset = CustomUser.objects.filter(role='hod', is_active=True)
        self.helper = FormHelper()
        self.helper.layout = Layout(
            Row(Column('name', css_class='col-md-8'), Column('code', css_class='col-md-4')),
            'description',
            Row(Column('hod', css_class='col-md-6'), Column('established_year', css_class='col-md-6')),
            Row(Column('email', css_class='col-md-6'), Column('phone', css_class='col-md-6')),
            'location',
            'is_active',
            Submit('submit', 'Save Department', css_class='btn btn-primary'),
        )
