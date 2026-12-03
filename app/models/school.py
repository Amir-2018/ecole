from django.core.validators import FileExtensionValidator
from django.db import models
from django.db.models.signals import post_delete
from django.dispatch import receiver

from app.validators import validate_image_size


class School(models.Model):
    name = models.CharField(max_length=150)
    address = models.CharField(max_length=255)
    city = models.CharField(max_length=100)
    level = models.CharField(max_length=100)
    student_count = models.PositiveIntegerField(default=0)
    image = models.ImageField(
        upload_to="school_images/%Y/%m/",
        blank=True,
        validators=[
            FileExtensionValidator(["jpg", "jpeg", "png", "webp"]),
            validate_image_size,
        ],
    )

    class Meta:
        ordering = ["name"]
        verbose_name = "école"
        verbose_name_plural = "écoles"

    def __str__(self):
        return self.name


class SchoolDocument(models.Model):
    school = models.ForeignKey(
        School,
        on_delete=models.CASCADE,
        related_name="documents",
    )
    title = models.CharField(max_length=150)
    file = models.FileField(
        upload_to="school_documents/%Y/%m/",
        validators=[FileExtensionValidator(["pdf", "png", "jpg", "jpeg"])],
    )
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-uploaded_at"]
        verbose_name = "document d'école"
        verbose_name_plural = "documents d'école"

    def __str__(self):
        return self.title


@receiver(post_delete, sender=SchoolDocument)
def delete_school_document_file(sender, instance, **kwargs):
    if instance.file:
        instance.file.delete(save=False)


@receiver(post_delete, sender=School)
def delete_school_image_file(sender, instance, **kwargs):
    if instance.image:
        instance.image.delete(save=False)
