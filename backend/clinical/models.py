from django.db import models
from django.utils import timezone


class Patient(models.Model):
    GENDER_CHOICES = [
        ("male", "Male"),
        ("female", "Female"),
        ("other", "Other"),
        ("unknown", "Unknown"),
    ]
    external_id = models.CharField(
        max_length=255, blank=False, null=False, unique=True, default=""
    )
    identifier = models.CharField(max_length=255, blank=True)
    first_name = models.CharField(max_length=255)
    surname = models.CharField(max_length=255)
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES)
    birth_date = models.DateField(blank=True, null=True, default=None)
    phone = models.CharField(max_length=255)
    address = models.TextField(blank=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(default=timezone.now)


class Observation(models.Model):
    STATUS_CHOICES = [
        ("registered", "Registered"),
        ("preliminary", "Preliminary"),
        ("final", "Final"),
        ("amended", "Amended"),
        ("corrected", "Corrected"),
        ("cancelled", "Cancelled"),
        ("entered-in-error", "Entered in Error"),
        ("unknown", "Unknown"),
    ]
    external_id = models.CharField(
        max_length=255, blank=False, null=False, unique=True, default=""
    )
    status = models.CharField(max_length=20, choices=STATUS_CHOICES)
    category = models.CharField(max_length=255, blank=True)
    patient = models.ForeignKey(
        Patient, on_delete=models.CASCADE, related_name="observations"
    )
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(default=timezone.now)
    date_time = models.DateTimeField(blank=True, null=True, default=None)
    interpretation = models.CharField(max_length=255, blank=True)
    note = models.TextField(blank=True)
