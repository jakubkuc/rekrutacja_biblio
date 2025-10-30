from django.db import models
from django.core.validators import RegexValidator
from django.core.exceptions import ValidationError
from django.utils import timezone


class Book(models.Model):
    serial_number = models.CharField(
        max_length=6,
        unique=True,
        validators=[
            RegexValidator(
                regex=r"^\d{6}$", message="Serial number must be exactly 6 digits."
            )
        ],
        help_text="6-digit serial number for the book.",
    )
    title = models.CharField(max_length=200)
    author = models.CharField(max_length=200)

    is_borrowed = models.BooleanField(default=False)
    borrowed_by = models.CharField(
        max_length=6,
        null=True,
        validators=[
            RegexValidator(
                regex=r"^\d{6}$",
                message="Borrower card number must be exactly 6 digits.",
            )
        ],
        help_text="6-digit library card number of the borrower.",
    )
    borrowed_at = models.DateTimeField(null=True)

    def clean(self):
        if self.is_borrowed:
            if not self.borrowed_by:
                raise ValidationError(
                    "The 'borrowed_by' field is required when the book is borrowed."
                )
            if not self.borrowed_at:
                raise ValidationError(
                    "The 'borrowed_at' field is required when the book is borrowed."
                )
        else:
            if self.borrowed_by or self.borrowed_at:
                self.borrowed_by = None
                self.borrowed_at = None

    def save(self, *args, **kwargs):
        if self.is_borrowed:
            if not self.borrowed_at:
                self.borrowed_at = timezone.now()
        else:
            self.borrowed_by = None
            self.borrowed_at = None

        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        status = "Borrowed" if self.is_borrowed else "Available"
        return f"{self.title} ({self.serial_number}) - {status}"
