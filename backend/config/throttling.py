from rest_framework.throttling import UserRateThrottle

<<<<<<< HEAD
class DetectionThrottle(UserRateThrottle):
=======

class DetectionThrottle(UserRateThrottle):
    """
    Bucket for endpoints that run a transformer.

    Inference plus LIME and SHAP can occupy a worker for a long time, so these
    get a tighter rate than ordinary reads. Configure with
    FAKELENS_THROTTLE_DETECTION.
    """

>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
    scope = "detection"
