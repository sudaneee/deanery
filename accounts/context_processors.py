def user_role_processor(request):
    if request.user.is_authenticated:
        return {
            'user_role': request.user.role,
            'is_dean': request.user.role == 'dean',
            'is_deputy_dean': request.user.role == 'deputy_dean',
            'is_assistant_dean': request.user.role == 'assistant_dean',
            'is_hod': request.user.role == 'hod',
            'is_super_admin': request.user.role == 'super_admin' or request.user.is_superuser,
            'is_faculty_officer': request.user.role == 'faculty_officer',
            'is_admin_staff': request.user.role == 'admin_staff',
            'can_approve': request.user.role in ('dean', 'deputy_dean', 'assistant_dean', 'super_admin'),
        }
    return {}
