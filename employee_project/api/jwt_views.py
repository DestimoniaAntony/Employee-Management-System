from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework import status
from rest_framework.response import Response
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from .jwt_serializers import CustomTokenObtainPairSerializer, UserSerializer


class CustomTokenObtainPairView(TokenObtainPairView):
    """Custom JWT login view with user information"""
    serializer_class = CustomTokenObtainPairSerializer


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def jwt_logout_view(request):
    """JWT logout view - in JWT, logout is handled client-side by discarding tokens"""
    return Response({
        'success': True,
        'message': 'Logout successful. Please discard your tokens on the client side.'
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def jwt_user_profile(request):
    """Get current user profile using JWT authentication"""
    serializer = UserSerializer(request.user)
    return Response({
        'success': True,
        'user': serializer.data
    })
