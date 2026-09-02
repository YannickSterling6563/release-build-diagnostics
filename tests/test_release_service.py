from release_diagnostics.release_service import (
    BuildEvent,
    BuildState,
    ReleaseState,
    assess_release,
)


class RecordingGateway:
    def __init__(self) -> None:
        self.summary_prompt = ""

    def embed(self, text: str) -> list[float]:
        assert "typecheck" in text
        return [0.125, -0.5, 0.75]

    def summarize(self, prompt: str) -> str:
        self.summary_prompt = prompt
        return "Fix the typecheck errors, then rerun the build."


def test_failed_build_blocks_release_and_hands_embedding_to_summary() -> None:
    gateway = RecordingGateway()

    decision = assess_release(
        "release-42",
        [
            BuildEvent("unit-tests", BuildState.PASSED, "92 tests passed"),
            BuildEvent("typecheck", BuildState.FAILED, "three incompatible assignments"),
        ],
        gateway,
    )

    assert decision.state is ReleaseState.BLOCKED
    assert decision.failed_jobs == ["typecheck"]
    assert decision.diagnostic == "Fix the typecheck errors, then rerun the build."
    assert "0.1250,-0.5000,0.7500" in gateway.summary_prompt
    assert "unit-tests" not in gateway.summary_prompt

