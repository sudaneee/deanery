from django.contrib.auth.signals import user_logged_in, user_logged_out, user_login_failed
from django.dispatch import receiver
from audit.models import AuditLog


@receiver(user_logged_in)
def on_login(sender, request, user, **kwargs):
    ip = AuditLog.get_client_ip(request)
    user.last_login_ip = ip
    user.save(update_fields=['last_login_ip'])
    AuditLog.log(user, 'login', f'User {user.username} logged in', module='accounts', request=request)


@receiver(user_logged_out)
def on_logout(sender, request, user, **kwargs):
    if user:
        AuditLog.log(user, 'logout', f'User {user.username} logged out', module='accounts', request=request)


@receiver(user_login_failed)
def on_login_failed(sender, credentials, request, **kwargs):
    AuditLog.objects.create(
        user=None,
        action='login',
        description=f"Failed login attempt for username: {credentials.get('username', 'unknown')}",
        module='accounts',
        ip_address=AuditLog.get_client_ip(request),
    )
