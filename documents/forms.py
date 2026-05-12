from django import forms
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Submit, Row, Column
from .models import Document, DocumentCategory


class DocumentForm(forms.ModelForm):
    class Meta:
        model = Document
        fields = ('title', 'description', 'file', 'category', 'department', 'permission_level')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.layout = Layout(
            'title',
            'description',
            'file',
            Row(Column('category', css_class='col-md-6'), Column('department', css_class='col-md-6')),
            'permission_level',
            Submit('submit', 'Upload Document', css_class='btn btn-primary'),
        )
