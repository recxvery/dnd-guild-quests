from rest_framework import viewsets, status 
from rest_framework.decorators import action 
from rest_framework.response import Response 
from rest_framework.permissions import IsAuthenticated 

from django_filters.rest_framework import DjangoFilterBackend
from .filters import QuestFilter

from django.db.models import ProtectedError, Q
from users.permissions import IsAdventurer, IsTavernKeeper

from .models import Quest, QuestType, Report
from .serializers import QuestSerializer, QuestTypeSerializer, ReportSerializer
from .services import create_quest, take_quest, finish_quest, cancel_quest, QuestBusinessError

class QuestTypeViewSet(viewsets.ModelViewSet): 
    queryset = QuestType.objects.all()
    serializer_class = QuestTypeSerializer 

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy"):
            return [IsTavernKeeper()] 
        return [IsAuthenticated()]

    def perform_destroy(self, instance):
        try:
            instance.delete()
        except ProtectedError:
            raise QuestBusinessError(detail="Нельзя удалить тип, к которому привязаны квесты.")

class QuestViewSet(viewsets.ModelViewSet):
    queryset = Quest.objects.all()
    serializer_class = QuestSerializer
    filter_backends = [DjangoFilterBackend] 
    filterset_class = QuestFilter 

    def get_queryset(self):
        queryset = Quest.objects.all()
        user = self.request.user
        if user.is_authenticated and user.role == "adventurer":
            queryset = queryset.filter(Q(status=Quest.Status.AVAILABLE) | Q(executor=user))
        return queryset

    def update(self, request, *args, **kwargs):
        instance = self.get_object()
        if instance.status != Quest.Status.AVAILABLE:
            raise QuestBusinessError(detail="Изменять можно только доступный квест.")
        return super().update(request, *args, **kwargs)

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy", "cancel"):
            return [IsTavernKeeper()]
        if self.action in ("take", "finish"):
            return [IsAdventurer()]
        return [IsAuthenticated()]

    def perform_create(self, serializer):
        quest = create_quest(
            title=serializer.validated_data["title"], 
            description=serializer.validated_data["description"],
            quest_type=serializer.validated_data["quest_type"],
            min_level=serializer.validated_data["min_level"],
            reward=serializer.validated_data["reward"],
            user=self.request.user,
        )

        serializer.instance = quest


    @action(detail=True, methods=["post"])
    def take(self, request, pk=None): 
        quest = take_quest(pk, request.user) 
        return Response(QuestSerializer(quest).data) 

    @action(detail=True, methods=["post"])
    def finish(self, request, pk=None):
        result = request.data.get("result")
        comment = request.data.get("comment", "") 
        quest = finish_quest(pk, request.user, result, comment) 
        return Response(QuestSerializer(quest).data)

    @action(detail=True,methods=["post"])
    def cancel(self, request, pk=None):
        quest = cancel_quest(pk, request.user)
        return Response(QuestSerializer(quest).data)

class ReportViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Report.objects.all()
    serializer_class = ReportSerializer
    permission_classes = [IsTavernKeeper]