from unittest.mock import patch

import requests
from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from .models import Quest, QuestType, Report

User = get_user_model()
T = User.Role.TAVERN_KEEPER
A = User.Role.ADVENTURER


class BaseApiTest(TestCase):
    def setUp(self):
        self.keeper = User.objects.create_user(
            username="keeper", password="pass12345", role=T, level=1
        )
        self.adv = User.objects.create_user(
            username="adv", password="pass12345", role=A, level=3
        )
        self.adv2 = User.objects.create_user(
            username="adv2", password="pass12345", role=A, level=3
        )
        self.quest_type = QuestType.objects.create(name="kill", display_name="Убить")
        self.client = APIClient()

    def auth(self, user):
        self.client.force_authenticate(user=user)

    def make_quest(self, **kw):
        data = dict(
            title="Q",
            description="D",
            quest_type=self.quest_type,
            min_level=1,
            reward=10,
            monster_name="Goblin",
        )
        data.update(kw)
        return Quest.objects.create(**data)

    def post_quest(self, **overrides):
        data = {
            "title": "New",
            "description": "Desc",
            "quest_type": self.quest_type.id,
            "min_level": 1,
            "reward": 5,
        }
        data.update(overrides)
        return self.client.post("/api/quests/", data, format="json")

    def finish(self, quest, user=None, **data):
        self.auth(user or self.adv)
        payload = {"result": "success", "comment": "Done"}
        payload.update(data)
        return self.client.post(f"/api/quests/{quest.id}/finish/", payload, format="json")


class QuestCreateApiTests(BaseApiTest):
    def test_create_saves_monster_from_api(self):
        self.auth(self.keeper)
        with patch("quests.services.get_random_monster_name", return_value="Dragon"):
            r = self.post_quest()
        self.assertEqual(r.status_code, 201)
        self.assertEqual(r.data["monster_name"], "Dragon")
        self.assertEqual(Quest.objects.get().monster_name, "Dragon")

    def _assert_502(self, mock_get):
        mock_get.return_value = self._resp
        self.auth(self.keeper)
        r = self.post_quest()
        self.assertEqual(r.status_code, 502)
        self.assertEqual(Quest.objects.count(), 0)

    def _resp(self, status=200, payload=None, exc=None):
        resp = requests.Response()
        resp.status_code = status
        if exc:
            resp.raise_for_status = lambda: (_ for _ in ()).throw(exc)
        from unittest.mock import Mock

        resp.json = Mock(return_value=payload)
        return resp

    def test_external_timeout_502(self):
        from unittest.mock import Mock

        with patch("quests.dnd_client.requests.get") as m:
            m.side_effect = requests.Timeout("timeout")
            self.auth(self.keeper)
            r = self.post_quest()
        self.assertEqual(r.status_code, 502)
        self.assertEqual(Quest.objects.count(), 0)

    def test_external_5xx_502(self):
        with patch("quests.dnd_client.requests.get") as m:
            m.return_value = self._resp(500, exc=requests.HTTPError("500"))
            self.auth(self.keeper)
            r = self.post_quest()
        self.assertEqual(r.status_code, 502)
        self.assertEqual(Quest.objects.count(), 0)

    def test_external_empty_results_502(self):
        with patch("quests.dnd_client.requests.get") as m:
            m.return_value = self._resp(200, {"results": []})
            self.auth(self.keeper)
            r = self.post_quest()
        self.assertEqual(r.status_code, 502)
        self.assertEqual(Quest.objects.count(), 0)

    def test_external_missing_name_502(self):
        with patch("quests.dnd_client.requests.get") as m:
            m.return_value = self._resp(200, {"results": [{"index": "x"}]})
            self.auth(self.keeper)
            r = self.post_quest()
        self.assertEqual(r.status_code, 502)
        self.assertEqual(Quest.objects.count(), 0)

    def test_adventurer_cannot_create_quest_and_type(self):
        self.auth(self.adv)
        self.assertEqual(self.post_quest().status_code, 403)
        r = self.client.post(
            "/api/quest-types/", {"name": "x", "display_name": "X"}, format="json"
        )
        self.assertEqual(r.status_code, 403)
        self.assertEqual(QuestType.objects.count(), 1)

    def test_keeper_cannot_take(self):
        q = self.make_quest()
        self.auth(self.keeper)
        r = self.client.post(f"/api/quests/{q.id}/take/")
        self.assertEqual(r.status_code, 403)


class QuestTakeApiTests(BaseApiTest):
    def test_take_success(self):
        q = self.make_quest(min_level=2)
        self.auth(self.adv)
        r = self.client.post(f"/api/quests/{q.id}/take/")
        self.assertEqual(r.status_code, 200)
        q.refresh_from_db()
        self.assertEqual(q.status, Quest.Status.IN_PROGRESS)
        self.assertEqual(q.executor, self.adv)

    def test_take_level_too_low(self):
        q = self.make_quest(min_level=10)
        self.auth(self.adv)
        r = self.client.post(f"/api/quests/{q.id}/take/")
        self.assertEqual(r.status_code, 409)

    def test_take_already_taken(self):
        q = self.make_quest(status=Quest.Status.IN_PROGRESS, executor=self.adv2)
        self.auth(self.adv)
        r = self.client.post(f"/api/quests/{q.id}/take/")
        self.assertEqual(r.status_code, 409)

    def test_take_fourth_active(self):
        for _ in range(3):
            self.make_quest(status=Quest.Status.IN_PROGRESS, executor=self.adv)
        q = self.make_quest()
        self.auth(self.adv)
        r = self.client.post(f"/api/quests/{q.id}/take/")
        self.assertEqual(r.status_code, 409)
        q.refresh_from_db()
        self.assertEqual(q.status, Quest.Status.AVAILABLE)

    def test_take_not_available(self):
        for st in (Quest.Status.COMPLETED, Quest.Status.CANCELLED, Quest.Status.FAILED):
            q = self.make_quest(status=st)
            self.auth(self.adv)
            r = self.client.post(f"/api/quests/{q.id}/take/")
            self.assertEqual(r.status_code, 409)

    def test_available_for_me(self):
        low = self.make_quest(min_level=1)
        high = self.make_quest(min_level=5)
        taken = self.make_quest(status=Quest.Status.IN_PROGRESS, executor=self.adv2)
        self.auth(self.adv)
        r = self.client.get("/api/quests/?available_for_me=true")
        self.assertEqual(r.status_code, 200)
        ids = {item["id"] for item in r.data}
        self.assertEqual(ids, {low.id})
        self.assertNotIn(high.id, ids)
        self.assertNotIn(taken.id, ids)

    def test_adventurer_sees_available_and_own(self):
        available = self.make_quest()
        own = self.make_quest(status=Quest.Status.IN_PROGRESS, executor=self.adv)
        other = self.make_quest(status=Quest.Status.IN_PROGRESS, executor=self.adv2)
        self.auth(self.adv)
        r = self.client.get("/api/quests/")
        self.assertEqual(r.status_code, 200)
        ids = {item["id"] for item in r.data}
        self.assertEqual(ids, {available.id, own.id})
        self.assertNotIn(other.id, ids)


class QuestFinishApiTests(BaseApiTest):
    def test_finish_success(self):
        q = self.make_quest(status=Quest.Status.IN_PROGRESS, executor=self.adv)
        r = self.finish(q, result="success", comment="Won")
        self.assertEqual(r.status_code, 200)
        q.refresh_from_db()
        self.assertEqual(q.status, Quest.Status.COMPLETED)
        rep = Report.objects.get(quest=q)
        self.assertEqual(rep.result, "success")
        self.assertEqual(rep.comment, "Won")
        self.assertEqual(rep.adventurer, self.adv)

    def test_finish_failed(self):
        q = self.make_quest(status=Quest.Status.IN_PROGRESS, executor=self.adv)
        r = self.finish(q, result="failed", comment="Lost")
        self.assertEqual(r.status_code, 200)
        q.refresh_from_db()
        self.assertEqual(q.status, Quest.Status.FAILED)
        self.assertEqual(Report.objects.get(quest=q).result, "failed")

    def test_finish_other_users_quest_403(self):
        q = self.make_quest(status=Quest.Status.IN_PROGRESS, executor=self.adv2)
        r = self.finish(q, user=self.adv)
        self.assertEqual(r.status_code, 403)
        self.assertFalse(Report.objects.filter(quest=q).exists())

    def test_finish_not_in_progress_409(self):
        for st in (Quest.Status.AVAILABLE, Quest.Status.COMPLETED, Quest.Status.CANCELLED):
            q = self.make_quest(status=st, executor=self.adv)
            r = self.finish(q)
            self.assertEqual(r.status_code, 409)

    def test_finish_invalid_result_400(self):
        q = self.make_quest(status=Quest.Status.IN_PROGRESS, executor=self.adv)
        self.assertEqual(self.finish(q, result="weird").status_code, 400)
        self.assertFalse(Report.objects.exists())

    def test_finish_empty_comment_400(self):
        q = self.make_quest(status=Quest.Status.IN_PROGRESS, executor=self.adv)
        self.assertEqual(self.finish(q, comment="   ").status_code, 400)
        self.assertFalse(Report.objects.exists())


class CancelAndReportApiTests(BaseApiTest):
    def test_cancel_available_ok(self):
        q = self.make_quest()
        self.auth(self.keeper)
        r = self.client.post(f"/api/quests/{q.id}/cancel/")
        self.assertEqual(r.status_code, 200)
        q.refresh_from_db()
        self.assertEqual(q.status, Quest.Status.CANCELLED)

    def test_cancel_in_progress_409(self):
        q = self.make_quest(status=Quest.Status.IN_PROGRESS, executor=self.adv)
        self.auth(self.keeper)
        r = self.client.post(f"/api/quests/{q.id}/cancel/")
        self.assertEqual(r.status_code, 409)

    def test_reports_only_keeper(self):
        q = self.make_quest(status=Quest.Status.IN_PROGRESS, executor=self.adv)
        Report.objects.create(quest=q, adventurer=self.adv, result="success", comment="ok")
        self.auth(self.adv)
        self.assertEqual(self.client.get("/api/reports/").status_code, 403)
        self.auth(self.keeper)
        r = self.client.get("/api/reports/")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(len(r.data), 1)

    def test_delete_quest_type_with_quests_409(self):
        self.make_quest()
        self.auth(self.keeper)
        r = self.client.delete(f"/api/quest-types/{self.quest_type.id}/")
        self.assertEqual(r.status_code, 409)
        self.assertTrue(QuestType.objects.filter(id=self.quest_type.id).exists())

    def test_patch_only_available(self):
        q = self.make_quest()
        self.auth(self.keeper)
        r = self.client.patch(f"/api/quests/{q.id}/", {"title": "Updated"}, format="json")
        self.assertEqual(r.status_code, 200)
        q.refresh_from_db()
        q.status = Quest.Status.IN_PROGRESS
        q.executor = self.adv
        q.save()
        r = self.client.patch(f"/api/quests/{q.id}/", {"title": "No"}, format="json")
        self.assertEqual(r.status_code, 409)
        q.refresh_from_db()
        self.assertEqual(q.title, "Updated")
