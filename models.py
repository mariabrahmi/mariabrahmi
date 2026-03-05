from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone

class Employee(AbstractUser):
    """Modèle personnalisé pour les employés"""
    
    STATUTS = [
        ('Actif', 'Actif'),
        ('Congé', 'Congé'),
        ('Suspension', 'Suspension'),
        ('Inactif', 'Inactif'),
    ]
    
    # Champs personnalisés
    matricule = models.CharField(
        max_length=20,
        unique=True,
        verbose_name="Matricule"
    )
    
    role = models.CharField(
        max_length=100,
        verbose_name="Poste/Rôle",
        blank=True
    )
    
    department = models.CharField(
        max_length=100,
        verbose_name="Département",
        blank=True
    )
    
    hire_date = models.DateField(
        verbose_name="Date d'embauche",
        null=True,
        blank=True
    )
    
    status = models.CharField(
        max_length=20,
        choices=STATUTS,
        default='Actif',
        verbose_name="Statut"
    )
    
    phone = models.CharField(
        max_length=20,
        blank=True,
        verbose_name="Téléphone"
    )
    
    address = models.TextField(
        blank=True,
        verbose_name="Adresse"
    )
    
    profile_picture = models.ImageField(
        upload_to='profiles/',
        null=True,
        blank=True,
        verbose_name="Photo de profil"
    )
    
    last_login_ip = models.GenericIPAddressField(
        null=True,
        blank=True,
        verbose_name="IP de dernière connexion"
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Date de création"
    )
    
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name="Date de modification"
    )
    
    # Configuration Django
    USERNAME_FIELD = 'matricule'
    REQUIRED_FIELDS = ['email', 'first_name', 'last_name']
    
    class Meta:
        db_table = 'employees'
        verbose_name = 'Employé'
        verbose_name_plural = 'Employés'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.matricule} - {self.get_full_name()}"
    
    def get_initials(self):
        return f"{self.first_name[0]}{self.last_name[0]}".upper()


class LoginLog(models.Model):
    """Log des connexions"""
    
    employee = models.ForeignKey(
        Employee,
        on_delete=models.CASCADE,
        related_name='login_logs'
    )
    
    login_time = models.DateTimeField(auto_now_add=True)
    logout_time = models.DateTimeField(null=True, blank=True)
    ip_address = models.GenericIPAddressField()
    user_agent = models.TextField(blank=True)
    success = models.BooleanField(default=True)
    
    class Meta:
        db_table = 'login_logs'
        ordering = ['-login_time']
    
    def __str__(self):
        return f"{self.employee.matricule} - {self.login_time}"