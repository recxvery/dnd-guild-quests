from django.urls import path
from .views import RegisterView, MeView

urlpatterns = [
    path("register/", RegisterView.as_view(), name="register"),
    path("me/", MeView.as_view(), name="me"), #ручка кто я
] #registerView_as_view() - превращает класс предсатвелния в полноценный хендлер