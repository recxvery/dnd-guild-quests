from rest_framework import generics #специальный модуль DRF в котором лежат готовые классы для операций по типу создания модели и т.д.
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.views import APIView
from rest_framework.response import Response
from .serializers import RegisterSerializer

class RegisterView(generics.CreateAPIView): #CreateAPIView - готовый view который сам создаёт объекты и прогоняет их через сериализатор(нам не нужен ViewSet) как в quests/view, мы же делаем только метод POST
    serializer_class = RegisterSerializer  #подключаем сериализатор из serializers.py
    permission_classes = [AllowAny] #так стоит так как иначе у нас пользователь вообще никогда не сможет зарегистрироваться если включить только IsAuthenticated получится так что нам нужны только авторизованные пользователи

class MeView(APIView): #ApiView тоже самое что и до этого(базовый DRF класс) для создания хендлеров
    permission_classes = [IsAuthenticated] #разрешаем запрос только авторизованному пользователю
    def get(self, request): #get requests handler
        user = request.user #DRF определяет пользователя по токену и возвращает его
        return Response({
            "id" : user.id,
            "username" : user.username,
            "role" : user.role,
            "level" : user.level,
        }
        )
