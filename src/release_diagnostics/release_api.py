from fastapi import FastAPI
from pydantic import BaseModel, Field

from .gateway_client import InfraiDiagnosticGateway
from .release_service import BuildEvent, BuildState, assess_release


class BuildEventRequest(BaseModel):
    job: str = Field(min_length=1)
    state: BuildState
    log_excerpt: str = Field(min_length=1, max_length=4000)


class ReleaseRequest(BaseModel):
    release_id: str = Field(min_length=1)
    builds: list[BuildEventRequest] = Field(min_length=1)


class ReleaseResponse(BaseModel):
    release_id: str
    state: str
    failed_jobs: list[str]
    diagnostic: str


app = FastAPI(title="Release diagnostics")


@app.post("/releases/assess", response_model=ReleaseResponse)
def assess(request: ReleaseRequest) -> ReleaseResponse:
    gateway = InfraiDiagnosticGateway.from_environment()
    decision = assess_release(
        request.release_id,
        [
            BuildEvent(
                job=build.job,
                state=build.state,
                log_excerpt=build.log_excerpt,
            )
            for build in request.builds
        ],
        gateway,
    )
    return ReleaseResponse(
        release_id=decision.release_id,
        state=decision.state.value,
        failed_jobs=decision.failed_jobs,
        diagnostic=decision.diagnostic,
    )

