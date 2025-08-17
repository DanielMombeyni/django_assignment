from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from .serializers import LoginSerializer, ChangePasswordSerializer
from rest_framework.throttling import UserRateThrottle
from drf_spectacular.utils import extend_schema


class LoginView(generics.CreateAPIView):
    serializer_class = LoginSerializer
    throttle_classes = [UserRateThrottle]

    @extend_schema(
        responses={200: None, 401: None}, description="Login to get JWT tokens"
    )
    def perform_create(self, serializer):
        user = authenticate(
            username=serializer.validated_data["username"],
            password=serializer.validated_data["password"],
        )
        if user:
            refresh = RefreshToken.for_user(user)
            return Response(
                {
                    "refresh": str(refresh),
                    "access": str(refresh.access_token),
                }
            )
        return Response(
            {"error": "Invalid credentials"}, status=status.HTTP_401_UNAUTHORIZED
        )


class ChangePasswordView(generics.UpdateAPIView):
    serializer_class = ChangePasswordSerializer
    permission_classes = [IsAuthenticated]

    @extend_schema(
        responses={200: None, 403: None, 404: None},
        description="Change password (admin can change any, regular only own)",
    )
    def update(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        target_username = serializer.validated_data.get(
            "username", request.user.username
        )
        new_password = serializer.validated_data["new_password"]

        if request.user.is_superuser:
            try:
                target_user = User.objects.get(username=target_username)
            except User.DoesNotExist:
                return Response(
                    {"error": "User not found"}, status=status.HTTP_404_NOT_FOUND
                )
        else:
            if target_username != request.user.username:
                return Response(
                    {"error": "You can only change your own password"},
                    status=status.HTTP_403_FORBIDDEN,
                )
            target_user = request.user

        target_user.set_password(new_password)
        target_user.save()
        return Response({"success": "Password changed"})
