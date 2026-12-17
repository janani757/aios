from services.prediction_reporting_service import PredictionReportingService


class NotificationService:
    @staticmethod
    def get_notifications(limit=100):
        return PredictionReportingService.get_notifications(limit)
