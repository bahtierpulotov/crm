from rest_framework import viewsets, status
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter
from drf_spectacular.utils import extend_schema, extend_schema_view

from .models import Teacher, Student
from .serializers import (
    TeacherSerializer, TeacherCreateSerializer,
    StudentSerializer, StudentCreateSerializer,
)
from .permissions import IsAdmin


@extend_schema_view(
    list=extend_schema(tags=['👨‍🏫 Teachers']),
    retrieve=extend_schema(tags=['👨‍🏫 Teachers']),
    create=extend_schema(tags=['👨‍🏫 Teachers']),
    update=extend_schema( tags=['👨‍🏫 Teachers']),
    partial_update=extend_schema( tags=['👨‍🏫 Teachers']),
    destroy=extend_schema(tags=['👨‍🏫 Teachers']),
)
class TeacherViewSet(viewsets.ModelViewSet):
    queryset = Teacher.objects.select_related('user').all()
    filter_backends = [DjangoFilterBackend, SearchFilter]
    search_fields = ['user__full_name', 'specialization']

    def get_serializer_class(self):
        if self.action == 'create':
            return TeacherCreateSerializer
        return TeacherSerializer

    def get_permissions(self):
        if self.action in ('create', 'update', 'partial_update', 'destroy'):
            return [IsAdmin()]
        return super().get_permissions()

    def create(self, request, *args, **kwargs):
        serializer = TeacherCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        teacher = serializer.save()
        return Response(TeacherSerializer(teacher).data, status=status.HTTP_201_CREATED)


@extend_schema_view(
    list=extend_schema( tags=['🎓 Students']),
    retrieve=extend_schema( tags=['🎓 Students']),
    create=extend_schema( tags=['🎓 Students']),
    update=extend_schema( tags=['🎓 Students']),
    partial_update=extend_schema( tags=['🎓 Students']),
    destroy=extend_schema( tags=['🎓 Students']),
)
class StudentViewSet(viewsets.ModelViewSet):
    queryset = Student.objects.select_related('user').all()
    filter_backends = [DjangoFilterBackend, SearchFilter]
    filterset_fields = ['level']
    search_fields = ['user__full_name', 'user__email']

    def get_serializer_class(self):
        if self.action == 'create':
            return StudentCreateSerializer
        return StudentSerializer

    def get_permissions(self):
        if self.action in ('create', 'update', 'partial_update', 'destroy'):
            return [IsAdmin()]
        return super().get_permissions()

    def create(self, request, *args, **kwargs):
        serializer = StudentCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        student = serializer.save()
        return Response(StudentSerializer(student).data, status=status.HTTP_201_CREATED)


from rest_framework.permissions import AllowAny
from rest_framework_simplejwt.tokens import RefreshToken
from .serializers import RegisterSerializer
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated



@extend_schema(tags=['🔐 Auth'])
class RegisterView(generics.CreateAPIView):
    permission_classes = [AllowAny]
    serializer_class = RegisterSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()

        refresh = RefreshToken.for_user(user)
        return Response({
            'user': {
                'id': user.id,
                'email': user.email,
                'full_name': user.full_name,
            },
            'refresh': str(refresh),
            'access': str(refresh.access_token),
        }, status=status.HTTP_201_CREATED)

@extend_schema(tags=['🔐 Auth'])
class LogoutView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            refresh_token = request.data['refresh']
            token = RefreshToken(refresh_token)
            token.blacklist()
            return Response({'detail': 'Logged out successfully.'}, status=status.HTTP_205_RESET_CONTENT)
        except Exception:
            return Response({'detail': 'Invalid token.'}, status=status.HTTP_400_BAD_REQUEST)