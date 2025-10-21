from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.exceptions import ValidationError, AuthenticationFailed
from .serializers import UserLoginSerializer
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from .serializers import UserUpdateSerializer,ChangePasswordSerializer
from django.contrib.auth.models import User

class UserLoginAPIView(APIView):
    permission_classes = []
    
    def post(self, request):
        try:
            serializer = UserLoginSerializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            user = serializer.validated_data["user"]
            
            refresh = RefreshToken.for_user(user)
            response_data = {
                "data": {
                    "access_token": str(refresh.access_token),
                    "user": {
                        "id": user.id,
                        "email": user.email,
                        "username": user.username,
                        "first_name": user.first_name,
                        "last_name": user.last_name,
                        "phone_number": getattr(user.profile, 'contact_number', None)
                    }
                },
                "message": "User logged in successfully",
                "status": "success",
                "code": status.HTTP_200_OK
            }
            
            return Response(response_data, status=status.HTTP_200_OK)
            
        except ValidationError as e:
            return Response({
                "data": None,
                "message": e.detail if isinstance(e.detail, str) else str(e.detail),
                "status": "error",
                "code": status.HTTP_400_BAD_REQUEST
            }, status=status.HTTP_400_BAD_REQUEST)
            
        except Exception as e:
            return Response({
                "data": None,
                "message": "An unexpected error occurred",
                "status": "error",
                "code": status.HTTP_500_INTERNAL_SERVER_ERROR
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class UserProfileView(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request, pk=None):
        """Get user details"""
        try:
            # If pk is provided, get that user; otherwise get current user
            if pk:
                user = User.objects.get(pk=pk)
            else:
                user = request.user
            
            user_data = {
                "id": user.id,
                "email": user.email,
                "username": user.username,
                "first_name": user.first_name,
                "last_name": user.last_name,
                "phone_number": getattr(user.profile, 'contact_number', None) if hasattr(user, 'profile') else None
            }
            
            return Response({
                "data": user_data,
                "message": "User retrieved successfully",
                "status": "success",
                "code": status.HTTP_200_OK
            }, status=status.HTTP_200_OK)
            
        except User.DoesNotExist:
            return Response({
                "data": None,
                "message": "User not found",
                "status": "error",
                "code": status.HTTP_404_NOT_FOUND
            }, status=status.HTTP_404_NOT_FOUND)
    
    def put(self, request, pk=None):
        """Full update user"""
        try:
            # If pk is provided, get that user; otherwise get current user
            if pk:
                user = User.objects.get(pk=pk)
            else:
                user = request.user
            
            # Check permission: users can only update their own profile unless admin
            if user != request.user and not request.user.is_staff:
                return Response({
                    "data": None,
                    "message": "You don't have permission to update this user",
                    "status": "error",
                    "code": status.HTTP_403_FORBIDDEN
                }, status=status.HTTP_403_FORBIDDEN)
            
            serializer = UserUpdateSerializer(
                data=request.data,
                context={'user': user}
            )
            
            if serializer.is_valid():
                updated_user = serializer.update(user, serializer.validated_data)
                
                user_data = {
                    "id": updated_user.id,
                    "email": updated_user.email,
                    "username": updated_user.username,
                    "first_name": updated_user.first_name,
                    "last_name": updated_user.last_name,
                    "phone_number": getattr(updated_user.profile, 'contact_number', None) if hasattr(updated_user, 'profile') else None
                }
                
                return Response({
                    "data": user_data,
                    "message": "User updated successfully",
                    "status": "success",
                    "code": status.HTTP_200_OK
                }, status=status.HTTP_200_OK)
            
            return Response({
                "data": None,
                "message": serializer.errors,
                "status": "error",
                "code": status.HTTP_400_BAD_REQUEST
            }, status=status.HTTP_400_BAD_REQUEST)
            
        except User.DoesNotExist:
            return Response({
                "data": None,
                "message": "User not found",
                "status": "error",
                "code": status.HTTP_404_NOT_FOUND
            }, status=status.HTTP_404_NOT_FOUND)
    
class ChangePasswordAPIView(APIView):
    permission_classes = [IsAuthenticated]
    
    def post(self, request, pk):
        """Change user password"""
        try:
           
            user = User.objects.get(pk=pk)
            
            
            if user != request.user and not request.user.is_staff:
                return Response({
                    "message": "You don't have permission to change this user's password",
                    "status": "error",
                    "code": status.HTTP_403_FORBIDDEN
                }, status=status.HTTP_403_FORBIDDEN)
            
            serializer = ChangePasswordSerializer(
                data=request.data,
                context={'user': user}  # Use the fetched user, not request.user
            )
            serializer.is_valid(raise_exception=True)
            serializer.save()
            
            return Response({
                "message": "Password changed successfully",
                "status": "success",
                "code": status.HTTP_200_OK
            }, status=status.HTTP_200_OK)
            
        except User.DoesNotExist:
            return Response({
                "message": "User not found",
                "status": "error",
                "code": status.HTTP_404_NOT_FOUND
            }, status=status.HTTP_404_NOT_FOUND)
            
        except ValidationError as e:
            return Response({
                "message": e.detail if isinstance(e.detail, str) else str(e.detail),
                "status": "error",
                "code": status.HTTP_400_BAD_REQUEST
            }, status=status.HTTP_400_BAD_REQUEST)
            
        except Exception as e:
            return Response({
                "message": "An unexpected error occurred",
                "status": "error",
                "code": status.HTTP_500_INTERNAL_SERVER_ERROR
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)