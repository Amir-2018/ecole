from django.db import models


class School(models.Model):
    name = models.CharField(max_length=150)
    city = models.CharField(max_length=100)
    level = models.CharField(max_length=100)

    class Meta:
        ordering = ["name"]
        verbose_name = "école"
        verbose_name_plural = "écoles"

    def __str__(self):
        return self.name
