import jwt
from django.conf import settings
from django.contrib.auth.models import AnonymousUser
from django.contrib.auth import get_user_model
from rest_framework_simplejwt.tokens import AccessToken
from rest_framework_simplejwt.exceptions import TokenError, InvalidToken

User = get_user_model()


class JWTAuthenticationMiddleware:
    """
    Middleware to authenticate users via JWT token from Authorization header
    """
    
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        auth_header = request.META.get('HTTP_AUTHORIZATION', '')
        
        if auth_header.startswith('Bearer '):
            token = auth_header.split(' ')[1]
            user = self.authenticate_token(token)
            
            if user:
                request.user = user
            else:
                request.user = AnonymousUser()
        
        response = self.get_response(request)
        return response

    def authenticate_token(self, token):
        """Validate JWT token and return user"""
        try:
            access_token = AccessToken(token)
            user_id = access_token.get('user_id')
            
            if user_id:
                user = User.objects.get(id=user_id)
                return user
                
        except (TokenError, InvalidToken, User.DoesNotExist, jwt.ExpiredSignatureError):
            pass
        
        return None