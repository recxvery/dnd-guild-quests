from rest_framework.routers import DefaultRouter
from .views import QuestViewSet, QuestTypeViewSet, ReportViewSet

router = DefaultRouter() 
router.register("quests", QuestViewSet, basename="quest") 
router.register("quest-types", QuestTypeViewSet, basename="quest-type")
router.register("reports", ReportViewSet, basename="report")

urlpatterns = router.urls 