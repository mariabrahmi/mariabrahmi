from rest_framework import serializers
from django.contrib.auth import authenticate
from .models import Employee, LoginLog
from datetime import date

class EmployeeSerializer(serializers.ModelSerializer):
    """Sérialiseur pour l'affichage des employés"""
    
    class Meta:
        model = Employee
        fields = [
            'id', 'matricule', 'email', 'first_name', 'last_name',
            'role', 'department', 'hire_date', 'status', 'phone',
            'address', 'last_login', 'created_at'
        ]
        read_only_fields = ['id', 'last_login', 'created_at']


class LoginSerializer(serializers.Serializer):
    """Sérialiseur pour la connexion"""
    
    matricule = serializers.CharField(required=True)
    password = serializers.CharField(write_only=True, required=True)
    
    def validate(self, data):
        matricule = data.get('matricule', '').upper()
        password = data.get('password', '')
        
        try:
            employee = Employee.objects.get(matricule=matricule)
            
            if employee.check_password(password):
                if not employee.is_active:
                    raise serializers.ValidationError("Ce compte est désactivé")
                return {'employee': employee}
            else:
                raise serializers.ValidationError("Matricule ou mot de passe incorrect")
                
        except Employee.DoesNotExist:
            raise serializers.ValidationError("Matricule ou mot de passe incorrect")


class LoginLogSerializer(serializers.ModelSerializer):
    """Sérialiseur pour les logs"""
    
    employee_name = serializers.CharField(
        source='employee.get_full_name',
        read_only=True
    )
    
    class Meta:
        model = LoginLog
        fields = ['id', 'employee', 'employee_name', 'login_time', 'logout_time', 'ip_address', 'success']
        read_only_fields = ['id', 'login_time']


class EmployeeUpdateSerializer(serializers.ModelSerializer):
    """Sérialiseur pour la mise à jour du profil"""
    
    class Meta:
        model = Employee
        fields = ['email', 'phone', 'address', 'first_name', 'last_name']
        
    def update(self, instance, validated_data):
        instance.email = validated_data.get('email', instance.email)
        instance.phone = validated_data.get('phone', instance.phone)
        instance.address = validated_data.get('address', instance.address)
        instance.first_name = validated_data.get('first_name', instance.first_name)
        instance.last_name = validated_data.get('last_name', instance.last_name)
        instance.save()
        return instance