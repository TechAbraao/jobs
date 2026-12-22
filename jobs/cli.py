from jobs.core.columns import HISTORY_COLUMNS, SEARCH_COLUMNS, MATCH_COLUMNS, OUTPUT_COLUMNS
from jobs.core.history import create_tables, save_history, all_commands
from jobs.core.types import JobType, TYPE_MAP, KeywordsType, WorkPlaceType
from jobs.core.validators import safe_value
from jobs.core.history import create_tables
from jobs.core.parser import load_keywords, save_to_txt
from jobs.core.matcher import calculate_match
from jobs.core.providers import GupyAPI, GupyAPIError
from rich.console import Console
from rich.table import Table
from datetime import datetime
from pathlib import Path
import shlex
import typer
import sys

app = typer.Typer()
console = Console()
DATA_DIR = Path(__file__).resolve().parent / "data" / "archives"


def _search_jobs(api, **filters):
    try:
        return api.search_jobs(**filters)
    except GupyAPIError as error:
        console.print(f"[red]{error}[/red]")
        raise typer.Exit(code=1) from None


@app.callback()
def main():
    create_tables()

@app.command()
def history(limit: int = typer.Option(10, "--limit", "-l", help="Número de comandos a exibir")):
    commands = all_commands()

    if not commands:
        console.print("[yellow]Nenhum comando no histórico ainda.[/yellow]")
        return

    table = Table()

    for column in HISTORY_COLUMNS:
        table.add_column(column.get("name"), style=column.get("style"), no_wrap=column.get("no_wrap"))

    for command, created_at in commands[-limit:]:
        table.add_row(str(created_at), command)

    console.print(table)

@app.command()
def match(
    file: KeywordsType = typer.Option(KeywordsType.keywords, "--file", "-f", help="Arquivo de palavras-chave."),
    keyword: str = typer.Option(None, "--keyword", "-k", help="Palavra-chave para buscar no título e na descrição das vagas."),
    limit: int = typer.Option(15, "--limit", "-l", help="Quantidade de resultados."),
    enterprise: str = typer.Option(None, "--enterprise", "-e", help="Filtra vagas por empresa."),
    state: str = typer.Option(None, "--state", "-s", help="Filtra vagas por estado."),
    city: str = typer.Option(None, "--city", "-c", help="Filtra vagas por cidade."),
    work_model: WorkPlaceType | None = typer.Option(None, "--work-model", "-wm", help="Filtra pelo modelo de trabalho.")
):
    path = Path(file.value)
    keywords = load_keywords(path)
        
    api = GupyAPI()
    filters = {"limit": limit}
    
    if keyword:
        filters["keyword"] = keyword
    if enterprise:
        filters["enterprise"] = enterprise
    if city:
        filters["city"] = city
    if state:
        filters["state"] = state    
    if work_model:
        filters["model_work"] = work_model.value
    
    with console.status("[bold green]Buscando vagas[/bold green]\n", spinner="dots"):
        data = _search_jobs(api, **filters)
    
    jobs = data["data"]
    results = []
    
    for job in jobs:
        score, found = calculate_match(job, keywords)
        results.append({
            "score": score,
            "found": found,
            "job": job,
        })
    
    results.sort(key=lambda item: item["score"], reverse=True)
    
    table = Table()

    for column in MATCH_COLUMNS:
        table.add_column(column)
    
    command = "jobs-cli " + " ".join(shlex.quote(arg) for arg in sys.argv[1:])
    save_history(command)
    
    command = "jobs-cli " + " ".join(shlex.quote(arg) for arg in sys.argv[1:])
    save_history(command)
    
    for result in results:

        job = result["job"]

        table.add_row(
        f"{result['score']:.0f}%",
        job["careerPageName"],
        job["name"],
        job["city"],
        job["state"],
        f"[link={job['jobUrl']}]Abrir Vaga[/link]",
        ", ".join(result["found"]),
        )

    console.print(table)
    
@app.command()
def search(
    city: str = typer.Option(None, "--city", "-c", help="Filtra vagas por cidade."),
    limit: int = typer.Option(10, "--limit", "-l", help="Quantidade de resultados."),
    keyword: str = typer.Option(None, "--keyword", "-k", help="Palavra-chave para buscar no título e na descrição das vagas."),
    state: str = typer.Option(None, "--state", "-s", help="Filtra vagas por estado."),
    type: JobType = typer.Option(JobType.efetivo, "--type", "-t", help="Tipo de vaga a ser filtrada."),
    output: str = typer.Option(None, "--output", "-o", help="Nome do arquivo .txt para salvar os resultados (salvo em jobs/data/archives)."),
    enterprise: str = typer.Option(None, "--enterprise", "-e", help="Filtra vagas por empresa."),
    work_model: WorkPlaceType | None = typer.Option(None, "--work-model", "-wm", help="Filtra pelo modelo de trabalho.")
):
    api = GupyAPI()
    type_employee = TYPE_MAP[type]

    filters = api.applying_filters(
        limit=limit, 
        type_employee=type_employee, 
        city=city, keyword=keyword, 
        state=state, 
        enterprise=enterprise, 
        model_work=work_model.value if work_model else None
    )
        
    with console.status("[bold green]Buscando vagas[/bold green]\n", spinner="dots"):
            data = _search_jobs(api, **filters)
    
    all_jobs = data["data"]
    
    table = Table()
    for column in SEARCH_COLUMNS:
        table.add_column(column)

    for job in all_jobs:
        raw_date = job.get("publishedDate")
        if raw_date:
            published = datetime.fromisoformat(raw_date.replace("Z", "+00:00"))
            format_date = published.strftime("%Y-%m-%d às %H:%M:%S")
        else:
            format_date = "N/A"

        is_remote_work = job.get("workplaceType")
        remote_work = None
        print("Traablho Remoto:",  is_remote_work)

        match is_remote_work:
            case WorkPlaceType.HYBRID:
                remote_work = "Híbrido"
            case WorkPlaceType.ON_SITE:
                remote_work = "Presencial"
            case WorkPlaceType.REMOTE:
                remote_work = "Home Office"
            case _:
                remote_work = "NULL"

        table.add_row(
            job["careerPageName"],
            job["name"],
            safe_value(job["city"]),
            safe_value(job["state"]),
            f"[link={job['jobUrl']}]Abrir Vaga[/link]",
            remote_work,
            format_date,
        )
    console.print(table)
    
    command = "jobs-cli " + " ".join(shlex.quote(arg) for arg in sys.argv[1:])
    save_history(command)
    
    if output:
        saved_path = save_to_txt(all_jobs, output, DATA_DIR)
        tableOutput = Table()

        for column in OUTPUT_COLUMNS:
            tableOutput.add_column(column)
            
        tableOutput.add_row(
            "Resultados salvos com sucesso",
            str(saved_path.relative_to(Path.cwd())) if saved_path.is_relative_to(Path.cwd()) else str(saved_path),
            saved_path.name,
        )
        console.print(tableOutput)

@app.command()
def configs():
    pass
