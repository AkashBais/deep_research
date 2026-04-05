
from enum import Enum

class AnalysisSource(Enum):
    STREAMING = "streaming"
    FAILSAFE = "failsafe"
    EMERGENCY = "emergency"

class AnalysisStatus(Enum):
    SUCCESS = "success"
    PARTIAL = "partial"
    FAILED = "failed"