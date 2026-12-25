from rest_framework.permissions import BasePermission
#Метод из DRF(Django-Rest-Framework), для того чтобы создавать классы с разрешениями.


class IsTavernKeeper(BasePermission): 
    def has_permission(self, request, view): #view - грубо говоря хендлер
        #когда обращаемся к заданамму эндпоинту этот метод автоматически вызывается.
        return (
            request.user #есть ли объект пользователя?
            and request.user.is_authenticated #авторизирован ли пользователь?
            and request.user.role == "tavern_keeper" #у пользователя такая то роль?
        ) #функция вернёт булевое значение

class IsAdventurer(BasePermission):
    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and request.user.role == "adventurer"
        )