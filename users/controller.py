from django.contrib.auth import authenticate, get_user_model
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken

from transactions.models import User
from .serializers import UserRegistrationSerializer, UserLoginSerializer, UserSerializer
from common.utility import success_response, error_response
from transection_system import settings
logger = settings.logger


class UserController:
    """Controller for user-related operations"""
    
    @classmethod
    def register_user(cls, request):
        """Register a new user"""
        try:
            serializer = UserRegistrationSerializer(data=request.data)
            
            if serializer.is_valid():
                user = serializer.save()
                logger.info(f"New user registered: {user.email}")
                
                user_data = UserSerializer(user).data
                return success_response(
                    data=user_data,
                    message="User registered successfully",
                    status_code=status.HTTP_201_CREATED
                )
            
            logger.warning(f"User registration failed: {serializer.errors}")
            return error_response(
                message="Registration failed",
                errors=serializer.errors,
                status_code=status.HTTP_400_BAD_REQUEST
            )
            
        except Exception as e:
            logger.error(f"Error in user registration: {str(e)}")
            return error_response(
                message="An error occurred during registration",
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    @classmethod
    def login_user(cls, request):
        """Authenticate user and return JWT tokens"""
        try:
            serializer = UserLoginSerializer(data=request.data)
            
            if not serializer.is_valid():
                return error_response(
                    message="Invalid input",
                    errors=serializer.errors,
                    status_code=status.HTTP_400_BAD_REQUEST
                )
            
            email = serializer.validated_data['email']
            password = serializer.validated_data['password']
            
            try:
                user = User.objects.get(email=email)
            except User.DoesNotExist:
                return error_response(
                    message="Invalid credentials",
                    status_code=status.HTTP_401_UNAUTHORIZED
                )
            
            if not user.check_password(password):
                return error_response(
                    message="Invalid credentials",
                    status_code=status.HTTP_401_UNAUTHORIZED
                )
            
            if not user.is_active:
                return error_response(
                    message="Account is disabled",
                    status_code=status.HTTP_403_FORBIDDEN
                )
            
            refresh = RefreshToken.for_user(user)
            
            logger.info(f"User logged in: {user.email}")
            
            return success_response(
                data={
                    'access': str(refresh.access_token),
                    'refresh': str(refresh),
                    'user': UserSerializer(user).data
                },
                message="Login successful",
                status_code=status.HTTP_200_OK
            )
            
        except Exception as e:
            logger.error(f"Error in user login: {str(e)}")
            return error_response(
                message="An error occurred during login",
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    @classmethod
    def get_user_profile(cls, request):
        """Get authenticated user profile"""
        try:
            user = request.user
            
            if not user.is_authenticated:
                return error_response(
                    message="Authentication required",
                    status_code=status.HTTP_401_UNAUTHORIZED
                )
            
            user_data = UserSerializer(user).data
            return success_response(data=user_data, message="Profile retrieved successfully")
            
        except Exception as e:
            logger.error(f"Error retrieving user profile: {str(e)}")
            return error_response(
                message="An error occurred",
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
            )