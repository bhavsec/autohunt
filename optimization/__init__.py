from autohunt.optimization import events, sampling, stopping
from autohunt.optimization.adapters import (
    CapabilityEnvAdapter,
    AutoHuntAgentAdapter,
    SessionRuntimeAdapter,
    StackAwareCapabilityAdapter,
)
from autohunt.optimization.api import Optimization, optimize_anything
from autohunt.optimization.backends import (
    GEPABackend,
    OptimizationAdapter,
    OptimizationBackend,
    OptimizationBackendError,
    OptimizationDependencyError,
    OptimizationEvaluationBatch,
    OptimizationEvaluator,
)
from autohunt.optimization.config import (
    EngineConfig,
    MergeConfig,
    OptimizationConfig,
    RefinerConfig,
    ReflectionConfig,
    TrackingConfig,
)
from autohunt.optimization.events import (
    BudgetUpdated,
    CandidateAccepted,
    CandidateRejected,
    IterationStart,
    NewBestTrial,
    NewBestTrialFound,
    OptimizationEnd,
    OptimizationError,
    OptimizationEvent,
    OptimizationStart,
    ParetoFrontUpdated,
    StudyEnd,
    StudyEvent,
    StudyStart,
    TrialComplete,
    TrialEvent,
    TrialFailed,
    TrialPruned,
    TrialStart,
    ValsetEvaluated,
)
from autohunt.optimization.result import (
    OptimizationEvaluation,
    OptimizationResult,
    StudyResult,
)
from autohunt.optimization.sampler import Sample, Sampler
from autohunt.optimization.search import (
    Categorical,
    Distribution,
    Float,
    Int,
    SearchSpace,
)
from autohunt.optimization.stopping import StudyStopCondition
from autohunt.optimization.study import Direction, Study
from autohunt.optimization.trial import Trial, TrialStatus

# Backwards compatibility alias
Attack = Study

# Rebuild models to resolve forward references (Trial forward reference)
TrialEvent.model_rebuild()
TrialStart.model_rebuild()
TrialComplete.model_rebuild()
TrialPruned.model_rebuild()
TrialFailed.model_rebuild()
NewBestTrial.model_rebuild()
StudyEnd.model_rebuild()
OptimizationEnd.model_rebuild()

__all__ = [
    "BudgetUpdated",
    "CandidateAccepted",
    "CandidateRejected",
    "CapabilityEnvAdapter",
    "Categorical",
    "Direction",
    "Distribution",
    "AutoHuntAgentAdapter",
    "EngineConfig",
    "Float",
    "GEPABackend",
    "Int",
    "IterationStart",
    "MergeConfig",
    "NewBestTrial",
    "NewBestTrialFound",  # backwards compat alias
    "Optimization",
    "OptimizationAdapter",
    "OptimizationBackend",
    "OptimizationBackendError",
    "OptimizationConfig",
    "OptimizationDependencyError",
    "OptimizationEnd",
    "OptimizationError",
    "OptimizationEvaluation",
    "OptimizationEvaluationBatch",
    "OptimizationEvaluator",
    "OptimizationEvent",
    "OptimizationResult",
    "OptimizationStart",
    "ParetoFrontUpdated",
    "RefinerConfig",
    "ReflectionConfig",
    "Sample",
    "Sampler",
    "SearchSpace",
    "SessionRuntimeAdapter",
    "StackAwareCapabilityAdapter",
    "Study",
    "StudyEnd",
    "StudyEvent",
    "StudyResult",
    "StudyStart",
    "StudyStopCondition",
    "TrackingConfig",
    "Trial",
    "TrialComplete",
    "TrialEvent",
    "TrialFailed",
    "TrialPruned",
    "TrialStart",
    "TrialStatus",
    "ValsetEvaluated",
    "events",
    "optimize_anything",
    "sampling",
    "stopping",
]
