import json

from release_diagnostics.gateway_client import InfraiDiagnosticGateway
from release_diagnostics.release_service import BuildEvent, BuildState, assess_release


def main() -> None:
    decision = assess_release(
        release_id="release-2026-08-31",
        events=[
            BuildEvent(
                job="python-tests",
                state=BuildState.PASSED,
                log_excerpt="184 tests passed",
            ),
            BuildEvent(
                job="package-build",
                state=BuildState.PASSED,
                log_excerpt="wheel and source archive created",
            ),
        ],
        gateway=InfraiDiagnosticGateway.from_environment(),
    )
    print(json.dumps(decision.__dict__, indent=2))


if __name__ == "__main__":
    main()

