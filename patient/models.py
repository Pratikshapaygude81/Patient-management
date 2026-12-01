from django.db import models
from django.contrib.auth.models import AbstractUser
# Create your models here.

class CustomUser(AbstractUser):
    phone=models.CharField(max_length=15,unique=True)

    def __str__(self):
        return self.username
class Specialization(models.Model):
    name=models.CharField(max_length=50,unique=True)

    def __str__(self):
        return self.name


class Provider(models.Model):
    name=models.CharField(max_length=100)
    email=models.EmailField(unique=True)
    phone=models.CharField(unique=True, max_length=15)
    specialization=models.ManyToManyField(Specialization,related_name="providers",blank=True)

    def __str__(self):
        return self.name

class Appointment(models.Model):
    STATUS_CHOICES=[
        ('pending','Pending'),
        ('confirmed','Confirmed'),
        ('completed','Completed'),
        ('cancelled','Cancelled'),
    ]
    patient=models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='appointments'
    )

    provider=models.ForeignKey(
        Provider,
        on_delete=models.CASCADE,
        related_name='appointments'
    )

    appointment_date=models.DateTimeField()
    reason=models.TextField()

    fee=models.DecimalField(max_digits=10,decimal_places=2)

    status=models.CharField(max_length=20,choices=STATUS_CHOICES,default='pending')

    def __str__(self):
        return f"{self.patient.username}-{self.provider.name}"

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(fee__gte=0),
                name='check_appointment_fee'
            ),
            models.UniqueConstraint(
                fields=['provider', 'appointment_date'],
                name='unique_provider_appointment'
            )]
        indexes = [
            models.Index(
                fields=['appointment_date'],
                name='appointment_date_idx'
            )
            
        ]

