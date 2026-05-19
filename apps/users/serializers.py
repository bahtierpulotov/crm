from rest_framework import serializers
from .models import User, Teacher, Student


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'email', 'full_name', 'phone', 'is_active', 'date_joined']
        read_only_fields = ['id', 'date_joined']


class UserCreateSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=6)

    class Meta:
        model = User
        fields = ['email', 'full_name', 'phone', 'password']

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)


class TeacherSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(source='user.email', read_only=True)
    full_name = serializers.CharField(source='user.full_name', read_only=True)
    phone = serializers.CharField(source='user.phone', read_only=True)

    class Meta:
        model = Teacher
        fields = [
            'id', 'email', 'full_name', 'phone',
            'specialization', 'years_of_experience',
            'salary', 'hire_date', 'bio',
        ]


class TeacherCreateSerializer(serializers.ModelSerializer):
    username = serializers.CharField()
    email = serializers.EmailField()
    full_name = serializers.CharField()
    phone = serializers.CharField(required=False, allow_blank=True)
    password = serializers.CharField(write_only=True)

    specialization = serializers.CharField()
    years_of_experience = serializers.IntegerField()
    salary = serializers.DecimalField(max_digits=10, decimal_places=2)
    hire_date = serializers.DateField()
    bio = serializers.CharField(required=False, allow_blank=True)

    class Meta:
        model = Teacher
        fields = [
            'username', 'email', 'full_name', 'phone', 'password',
            'specialization', 'years_of_experience', 'salary', 'hire_date', 'bio'
        ]

    def create(self, validated_data):
        user_data = {
            'username': validated_data.pop('username'),
            'email': validated_data.pop('email'),
            'full_name': validated_data.pop('full_name'),
            'phone': validated_data.pop('phone', ''),
        }
        password = validated_data.pop('password')
        user = User.objects.create_user(**user_data, password=password)
        teacher = Teacher.objects.create(user=user, **validated_data)
        return teacher


class StudentSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(source='user.email', read_only=True)
    full_name = serializers.CharField(source='user.full_name', read_only=True)
    phone = serializers.CharField(source='user.phone', read_only=True)

    class Meta:
        model = Student
        fields = [
            'id', 'email', 'full_name', 'phone',
            'parent_phone', 'enrolled_date', 'level',
        ]
        read_only_fields = ['id', 'enrolled_date']

class StudentCreateSerializer(serializers.ModelSerializer):
    username = serializers.CharField()
    email = serializers.EmailField()
    full_name = serializers.CharField()
    phone = serializers.CharField(required=False, allow_blank=True)
    password = serializers.CharField(write_only=True)

    parent_phone = serializers.CharField(required=False, allow_blank=True)
    level = serializers.ChoiceField(choices=['Beginner', 'Intermediate', 'Advanced'])

    class Meta:
        model = Student
        fields = [
            'username', 'email', 'full_name', 'phone', 'password',
            'parent_phone', 'level'
        ]

    def create(self, validated_data):
        user_data = {
            'username': validated_data.pop('username'),
            'email': validated_data.pop('email'),
            'full_name': validated_data.pop('full_name'),
            'phone': validated_data.pop('phone', ''),
        }
        password = validated_data.pop('password')
        user = User.objects.create_user(**user_data, password=password)
        student = Student.objects.create(user=user, **validated_data)
        return student
    
    def validate_email(self, value):
        from apps.users.models import User
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("Bu email allaqachon ro'yxatdan o'tgan.")
        return value

    def validate_username(self, value):
        from apps.users.models import User
        if User.objects.filter(username=value).exists():
            raise serializers.ValidationError("Bu username band.")
        return value

from django.contrib.auth import get_user_model

User = get_user_model()

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = ['email', 'username', 'full_name', 'phone', 'password']

    def create(self, validated_data):
        password = validated_data.pop('password')
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user