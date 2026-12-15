from rest_framework.throttling import UserRateThrottle

class DetectionThrottle(UserRateThrottle):
    scope = "detection"
