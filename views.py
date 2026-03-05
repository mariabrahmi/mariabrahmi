from rest_framework import viewsets, status
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from rest_framework.authtoken.models import Token
from rest_framework.permissions import AllowAny, IsAuthenticated
from django.utils import timezone
from datetime import date

from .models import Employee, LoginLog
from .serializers import EmployeeSerializer, LoginSerializer, LoginLogSerializer, EmployeeUpdateSerializer


def get_client_ip(request):
    """Récupérer l'adresse IP du client"""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip


@api_view(['POST'])
@permission_classes([AllowAny])
def login_view(request):
    """Endpoint de connexion"""
    
    try:
        serializer = LoginSerializer(data=request.data)
        
        if serializer.is_valid():
            employee = serializer.validated_data['employee']
            
            # Créer ou récupérer le token
            token, created = Token.objects.get_or_create(user=employee)
            
            # Mettre à jour last_login
            employee.last_login = timezone.now()
            employee.last_login_ip = get_client_ip(request)
            employee.save()
            
            # Logger la connexion
            LoginLog.objects.create(
                employee=employee,
                ip_address=get_client_ip(request),
                user_agent=request.META.get('HTTP_USER_AGENT', ''),
                success=True
            )
            
            return Response({
                'success': True,
                'message': 'Connexion réussie',
                'token': token.key,
                'employee': EmployeeSerializer(employee).data
            }, status=status.HTTP_200_OK)
        
        else:
            return Response({
                'success': False,
                'message': serializer.errors.get('non_field_errors', ['Erreur de connexion'])[0],
                'errors': serializer.errors
            }, status=status.HTTP_401_UNAUTHORIZED)
            
    except Exception as e:
        return Response({
            'success': False,
            'message': f"Erreur serveur: {str(e)}"
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def logout_view(request):
    """Endpoint de déconnexion"""
    
    try:
        LoginLog.objects.filter(
            employee=request.user,
            logout_time=None
        ).update(logout_time=timezone.now())
        
        request.user.auth_token.delete()
        
        return Response({
            'success': True,
            'message': 'Déconnexion réussie'
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response({
            'success': False,
            'message': f"Erreur: {str(e)}"
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def profile_view(request, matricule):
    """Récupérer le profil d'un employé"""
    
    try:
        employee = Employee.objects.get(matricule=matricule.upper())
        serializer = EmployeeSerializer(employee)
        
        return Response({
            'success': True,
            'employee': serializer.data
        }, status=status.HTTP_200_OK)
        
    except Employee.DoesNotExist:
        return Response({
            'success': False,
            'message': 'Employé non trouvé'
        }, status=status.HTTP_404_NOT_FOUND)


@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def update_profile_view(request, matricule):
    """Mettre à jour le profil"""
    
    try:
        employee = Employee.objects.get(matricule=matricule.upper())
        
        if request.user.id != employee.id and not request.user.is_staff:
            return Response({
                'success': False,
                'message': 'Non autorisé'
            }, status=status.HTTP_403_FORBIDDEN)
        
        serializer = EmployeeUpdateSerializer(employee, data=request.data, partial=True)
        
        if serializer.is_valid():
            serializer.save()
            return Response({
                'success': True,
                'message': 'Profil mis à jour',
                'employee': EmployeeSerializer(employee).data
            }, status=status.HTTP_200_OK)
        
        return Response({
            'success': False,
            'errors': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)
        
    except Employee.DoesNotExist:
        return Response({
            'success': False,
            'message': 'Employé non trouvé'
        }, status=status.HTTP_404_NOT_FOUND)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def list_employees_view(request):
    """Lister tous les employés"""
    
    try:
        department = request.query_params.get('department', None)
        status_filter = request.query_params.get('status', None)
        
        employees = Employee.objects.all()
        
        if department:
            employees = employees.filter(department=department)
        if status_filter:
            employees = employees.filter(status=status_filter)
        
        serializer = EmployeeSerializer(employees, many=True)
        
        return Response({
            'success': True,
            'count': employees.count(),
            'employees': serializer.data
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response({
            'success': False,
            'message': f"Erreur: {str(e)}"
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_login_logs(request, matricule):
    """Récupérer l'historique des connexions"""
    
    try:
        employee = Employee.objects.get(matricule=matricule.upper())
        logs = employee.login_logs.all()[:10]
        serializer = LoginLogSerializer(logs, many=True)
        
        return Response({
            'success': True,
            'logs': serializer.data
        }, status=status.HTTP_200_OK)
        
    except Employee.DoesNotExist:
        return Response({
            'success': False,
            'message': 'Employé non trouvé'
        }, status=status.HTTP_404_NOT_FOUND)