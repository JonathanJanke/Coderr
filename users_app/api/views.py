from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes

from users_app.models import User
from .serializers import UserRegistrationSerializer, UserLoginSerializer

from rest_framework.permissions import AllowAny
from django.contrib.auth import authenticate


class RegistrationView(APIView):

    """Handle registration API requests."""
    permission_classes = [AllowAny]

    def post(self, request):
        """Handle a POST request."""
        serializer = UserRegistrationSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        user = serializer.save()
        return Response(serializer.get_response(user), status=status.HTTP_201_CREATED)

class LoginView(APIView):
    """Handle login API requests."""
    permission_classes = [AllowAny]

    def post(self, request):
        """Handle a POST request."""
        serializer = UserLoginSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        user = authenticate(
            request=request,
            username=serializer.validated_data["username"],
            password=serializer.validated_data["password"],
        )
        
        if user is None:
            return Response(
                {"error": "Invalid credentials"},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        return Response(serializer.get_response(user), status=status.HTTP_200_OK)