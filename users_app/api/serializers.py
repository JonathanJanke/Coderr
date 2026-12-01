from users_app.models import User
from rest_framework.authtoken.models import Token
from rest_framework import serializers

class UserRegistrationSerializer(serializers.Serializer):
    """Serialize and validate user registration data."""
    username = serializers.CharField(max_length=150)
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)
    repeated_password = serializers.CharField(write_only=True)
    type = serializers.CharField(max_length=50)

    def validate_username(self, value):
        """Validate that the username is available."""
        if User.objects.filter(username=value).exists():
            raise serializers.ValidationError("Username already exists.")
        return value

    def validate_email(self, value):
        """Validate that the email is available."""
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("Email already exists.")
        return value

    def validate(self, data):
        """Validate the supplied data."""
        if data["password"] != data["repeated_password"]:
            raise serializers.ValidationError({"repeated_password": "Passwords must match."})
        if data["type"] not in ["customer", "business"]:
            raise serializers.ValidationError({"type": "Invalid type."})
        return data

    def create(self, validated_data):
        """Create and return a new resource."""
        validated_data.pop("repeated_password")
        user = User.objects.create_user(**validated_data)
        return user

    def get_response(self,obj):

        """Build and return the paginated response."""
        token, _ = Token.objects.get_or_create(user=obj)
        return{
            "token": token.key,
            "username": obj.username,
            "email": obj.email,
            "user_id": obj.id,
        }

class UserLoginSerializer(serializers.Serializer):
    """Serialize and validate user login data."""
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)   

    def validate(self, data):
        """Validate the supplied data."""
        if not User.objects.filter(username=data["username"]).exists():
            raise serializers.ValidationError({"username": "User does not exist."})
        return data

    def get_response(self, obj):
        """Build and return the paginated response."""
        return UserRegistrationSerializer().get_response(obj)