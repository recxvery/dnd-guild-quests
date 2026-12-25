from rest_framework import viewsets, status 
from rest_framework.decorators import action 
from rest_framework.response import Response 
from rest_framework.permissions import IsAuthenticated 

from django_filters.rest_framework import DjangoFilterBackend
from .filters import QuestFilter

from users.permissions import IsAdventurer, IsTavernKeeper

from .models import Quest, QuestType, Report
from .serializers import QuestSerializer, QuestTypeSerializer, ReportSerializer
from .services import create_quest, take_quest, finish_quest, cancel_quest

class QuestTypeViewSet(viewsets.ModelViewSet): 
    queryset = QuestType.objects.all()
    serializer_class = QuestTypeSerializer 

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy"):
            return [IsTavernKeeper()] 
        return [IsAuthenticated()]

class QuestViewSet(viewsets.ModelViewSet):
    queryset = Quest.objects.all()
    serializer_class = QuestSerializer
    filter_backends = [DjangoFilterBackend] 
    filterset_class = QuestFilter 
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