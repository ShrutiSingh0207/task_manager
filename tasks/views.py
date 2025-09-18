from django.shortcuts import render

from rest_framework import viewsets, permissions, status, generics
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from django.contrib.auth.models import User

from .models import Task
from .serializers import TaskSerializer, UserSerializer
from rest_framework.views import APIView


# User Registration
class RegisterAPIView(APIView):
    """
    API endpoint for user registration.
    Allows new users to sign up and returns JWT tokens.
    """
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        """Register a new user and return access/refresh tokens."""
        serializer = UserSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            refresh = RefreshToken.for_user(user)
            return Response({
                'user': serializer.data,
                'refresh': str(refresh),
                'access': str(refresh.access_token)
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LoginAPIView(APIView):
    """
    API endpoint for user login.
    Authenticates user and returns JWT tokens.
    """
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        """Authenticate user and return access/refresh tokens."""
        username = request.data.get('username')
        password = request.data.get('password')
        user = authenticate(username=username, password=password)
        if user:
            refresh = RefreshToken.for_user(user)
            return Response({
                'user': {
                    'id': user.id,
                    'username': user.username,
                    'email': user.email,
                    'is_staff': user.is_staff
                },
                'refresh': str(refresh),
                'access': str(refresh.access_token)
            }, status=status.HTTP_200_OK)
        return Response({'error': 'Invalid Credentials'}, status=status.HTTP_401_UNAUTHORIZED)


class TaskListCreateAPIView(generics.ListCreateAPIView):
    """
    API endpoint for listing and creating tasks.
    Supports filtering tasks by completion status.
    """
    serializer_class = TaskSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        """Return tasks for the authenticated user with optional filtering."""
        queryset = Task.objects.filter(user=self.request.user).order_by('-created_at') 
        completed = self.request.query_params.get("completed")

        if completed is not None:
            if completed.lower() in ["true", "1"]:
                queryset = queryset.filter(completed=True)
            elif completed.lower() in ["false", "0"]:
                queryset = queryset.filter(completed=False)

        return queryset

    def get(self, request, *args, **kwargs):
        """Get all tasks (with optional filtering & pagination)."""
        queryset = self.get_queryset()
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request, *args, **kwargs):
        """Create a new task for the authenticated user."""
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            serializer.save(user=request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class TaskRetrieveUpdateDeleteAPIView(APIView):
    """
    API endpoint for retrieving, updating, and deleting a single task by ID.
    """
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self, id, user):
        """Helper method: Get a task by ID for the authenticated user."""
        try:
            return Task.objects.get(id=id, user=user)
        except Task.DoesNotExist:
            return None

    def get(self, request, id):
        """Retrieve a single task by ID."""
        task = self.get_object(id, request.user)
        if not task:
            return Response({"error": "Task not found"}, status=status.HTTP_404_NOT_FOUND)
        serializer = TaskSerializer(task)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def put(self, request, id):
        """Update a task by ID (partial update allowed)."""
        task = self.get_object(id, request.user)
        if not task:
            return Response({"error": "Task not found"}, status=status.HTTP_404_NOT_FOUND)
        serializer = TaskSerializer(task, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, id):
        """Delete a task by ID and return a confirmation message."""
        task = self.get_object(id, request.user)
        if not task:
            return Response({"error": "Task not found"}, status=status.HTTP_404_NOT_FOUND)
        
        task_title = task.title
        task.delete()
        
        return Response(
            {"message": f"Your task '{task_title}' has been deleted successfully."},
            status=status.HTTP_200_OK
        )
