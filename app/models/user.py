from django.contrib.auth.models import AbstractUser
from django.core.validators import FileExtensionValidator
from django.db import models
from django.db.models.signals import post_delete
from django.dispatch import receiver

from app.validators import validate_image_size


class User(AbstractUser):

    name = models.CharField(max_length=100)
    lastname = models.CharField(max_length=100)
    profile_image = models.ImageField(
        upload_to="profile_images/%Y/%m/",
        blank=True,
        validators=[
            FileExtensionValidator(["jpg", "jpeg", "png", "webp"]),
            validate_image_size,
        ],
    )

    email = models.EmailField(unique=True)

    ROLE_CHOICES = (
        ('user', 'User'),
        ('admin', 'Admin'),
    )

    role = models.CharField(
        max_length=10,
        choices=ROLE_CHOICES,
        default='user'
    )

    def __str__(self):
        return self.username


@receiver(post_delete, sender=User)
def delete_user_profile_image(sender, instance, **kwargs):
    if instance.profile_image:
        instance.profile_image.delete(save=False)