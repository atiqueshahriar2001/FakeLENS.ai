from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.generics import RetrieveUpdateAPIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import AnonRateThrottle
from rest_framework.views import APIView
<<<<<<< HEAD
from .serializers import LoginSerializer, RegisterSerializer, UserSerializer

User = get_user_model()
=======

from .serializers import LoginSerializer, RegisterSerializer, UserSerializer

User = get_user_model()


>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
def _auth_payload(user):
    token, _ = Token.objects.get_or_create(user=user)
    return {"token": token.key, "user": UserSerializer(user).data}


class RegisterView(APIView):
<<<<<<< HEAD
=======
    """POST /api/auth/register/ -> { token, user }"""

>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
    permission_classes = [AllowAny]
    throttle_classes = [AnonRateThrottle]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response(_auth_payload(user), status=status.HTTP_201_CREATED)


class LoginView(APIView):
<<<<<<< HEAD
=======
    """POST /api/auth/login/ -> { token, user }"""

>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
    permission_classes = [AllowAny]
    throttle_classes = [AnonRateThrottle]

    def post(self, request):
        serializer = LoginSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        return Response(_auth_payload(serializer.validated_data["user"]))


class LogoutView(APIView):
<<<<<<< HEAD
=======
    """POST /api/auth/logout/ — deletes the token, so it cannot be reused."""

>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
    permission_classes = [IsAuthenticated]

    def post(self, request):
        Token.objects.filter(user=request.user).delete()
        return Response({"detail": "Signed out."}, status=status.HTTP_200_OK)


class ProfileView(RetrieveUpdateAPIView):
<<<<<<< HEAD
=======
    """GET/PATCH /api/auth/profile/ — always the requesting user, never another."""

>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user
