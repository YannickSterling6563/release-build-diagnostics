from dataclasses import dataclass
from enum import StrEnum

from .gateway_client import DiagnosticGateway


class BuildState(StrEnum):
    PASSED = "passed"
    FAILED = "failed"


class ReleaseState(StrEnum):
    READY = "ready"
    BLOCKED = "blocked"


@dataclass(frozen=True)
class BuildEvent:
    job: str
    state: BuildState
    log_excerpt: str


@dataclass(frozen=True)
class ReleaseDecision:
    release_id: str
    state: ReleaseState
    failed_jobs: list[str]
    diagnostic: str


def assess_release(
    release_id: str,
    events: list[BuildEvent],
    gateway: DiagnosticGateway,
) -> ReleaseDecision:
    failed = [event for event in events if event.state is BuildState.FAILED]
    state = ReleaseState.BLOCKED if failed else ReleaseState.READY
    evidence = failed or events
    build_text = "\n".join(
        f"{event.job}: {event.state.value}; {event.log_excerpt}" for event in evidence
    )
    embedding = gateway.embed(build_text)
    fingerprint = ",".join(f"{value:.4f}" for value in embedding[:8])
    prompt = (
        "Write a terse maintainer diagnostic for this release decision. "
        f"Release: {release_id}. State: {state.value}. "
        f"Build evidence: {build_text}. Embedding fingerprint: {fingerprint}. "
        "Name the next concrete action in one sentence."
    )
    diagnostic = gateway.summarize(prompt)
    return ReleaseDecision(
        release_id=release_id,
        state=state,
        failed_jobs=[event.job for event in failed],
        diagnostic=diagnostic,
    )

