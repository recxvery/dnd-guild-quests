from rest_framework.exceptions import APIException

class ExternalAPIError(APIException):
    status_code = 502
    default_detail = "Внешний сервис временно недоступен"
    default_code = "external_api_error"

class QuestBusinessError(APIException):
    status_code = 409
    default_detail = "Нельзя выполнить операцию с квестом"
    default_code = "quest_business_error"