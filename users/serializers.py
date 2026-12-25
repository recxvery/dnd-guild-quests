from rest_framework import serializers
from django.contrib.auth import get_user_model

User = get_user_model() #вернёт модель пользователя именно нашу, а не стандартную именно поэтому этот файл у нас в папке users

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True) #write_only=True пароль передаём только при регистрации,пароль не вернётся клиенту в JSON ответе
    class Meta:
        model = User
        fields = ["username", "password", "role", "level"] #работает с моделью user и принимает только четыре поля

    def create(self, validated_data):
        user = User.objects.create_user( #это отличается от просто create'a тем что у нас хешируется пароль в БД и по сути там будет сохранён только его хэш
            username=validated_data["username"],
            password=validated_data["password"],
            role=validated_data.get("role", User.Role.ADVENTURER),
            level=validated_data.get("level", 1),
        )

        return user