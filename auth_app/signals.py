from django.conf import settings
from django.db.models.signals import post_migrate
from django.dispatch import receiver
from django.contrib.auth.models import User


@receiver(post_migrate)
def create_auto_users(sender, **kwargs):
    for user_data in settings.AUTO_CREATE_USERS:
        username = user_data["username"]
        if not User.objects.filter(username=username).exists():
            user = User.objects.create_user(
                username=username,
                password=user_data["password"],
            )
            user.is_staff = user_data.get("is_staff", False)
            user.is_superuser = user_data.get("is_superuser", False)
            user.save()
