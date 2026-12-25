from rest_framework.permissions import BasePermission

class IsTavernKeeper(BasePermission):
    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and request.user.role == "tavern_keeper"
        )

class IsAdventurer(BasePermission):
    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and request.user.role == "adventurer"
        )
