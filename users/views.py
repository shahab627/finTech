from django.shortcuts import render

# Create your views here.
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from .controller import UserController


class UserRegistrationAPIView(APIView):
    """API view for user registration"""
    
    permission_classes = [AllowAny]
    user_controller = UserController()
    
    @classmethod
    def post(cls, request):
        return cls.user_controller.register_user(request)


class UserLoginAPIView(APIView):
    """API view for user login"""
    
    permission_classes = [AllowAny]
    user_controller = UserController()
    
    @classmethod
    def post(cls, request):
        return cls.user_controller.login_user(request)


class UserProfileAPIView(APIView):
    """API view for user profile"""
    
    permission_classes = [IsAuthenticated]
    user_controller = UserController()
    
    @classmethod
    def get(cls, request):
        return cls.user_controller.get_user_profile(request)