from rest_framework.throttling import UserRateThrottle


class DetectionThrottle(UserRateThrottle):
    """
    Bucket for endpoints that run a transformer.

    Inference plus LIME and SHAP can occupy a worker for a long time, so these
    get a tighter rate than ordinary reads. Configure with
    FAKELENS_THROTTLE_DETECTION.
    """

    scope = "detection"
