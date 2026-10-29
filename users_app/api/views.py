from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

# Create your views here.
class RegistrationView(APIView):
    def post(self, request):
        # Implement registration logic here
        return Response({"message": "User registered successfully"}, status=status.HTTP_201_CREATED)