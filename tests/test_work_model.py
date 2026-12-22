import httpx
from typer.testing import CliRunner

import jobs.cli as cli_module
from jobs.cli import app
from jobs.core.providers import GupyAPI


runner = CliRunner()


def test_search_passes_work_model_to_api(mocker):
    search_jobs = mocker.patch.object(GupyAPI, "search_jobs", return_value={"data": []})

    result = runner.invoke(app, ["search", "--work-model", "remote"])

    assert result.exit_code == 0, result.output
    assert search_jobs.call_args.kwargs["model_work"] == "remote"


def test_search_without_work_model_still_searches(mocker):
    search_jobs = mocker.patch.object(GupyAPI, "search_jobs", return_value={"data": []})

    result = runner.invoke(app, ["search"])

    assert result.exit_code == 0, result.output
    assert search_jobs.call_count == 1
    assert "model_work" not in search_jobs.call_args.kwargs


def test_match_passes_work_model_to_api(mocker):
    search_jobs = mocker.patch.object(GupyAPI, "search_jobs", return_value={"data": []})
    mocker.patch.object(cli_module, "load_keywords", return_value=[])
    mocker.patch.object(cli_module, "save_history")

    result = runner.invoke(app, ["match", "--work-model", "hybrid"])

    assert result.exit_code == 0, result.output
    assert search_jobs.call_args.kwargs["model_work"] == "hybrid"


def test_work_model_rejects_unknown_value(mocker):
    search_jobs = mocker.patch.object(GupyAPI, "search_jobs", return_value={"data": []})

    result = runner.invoke(app, ["search", "--work-model", "office"])

    assert result.exit_code != 0
    assert search_jobs.call_count == 0


def test_search_jobs_maps_work_model_to_gupy_parameter(mocker):
    response = httpx.Response(
        200,
        json={"data": []},
        request=httpx.Request("GET", "https://example.com/jobs"),
    )
    get = mocker.patch("jobs.core.providers.httpx.get", return_value=response)

    GupyAPI().search_jobs(model_work="remote")

    assert get.call_args.kwargs["params"]["workplaceType"] == "remote"
