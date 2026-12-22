# Orientações do projeto

## Sobre o projeto
- Este repositório implementa o `jobs-cli`, uma CLI em Python para buscar vagas na API da Gupy.
- A CLI usa Typer e Rich; a comunicação HTTP usa httpx.
- Consulte o `README.md` para a documentação dos comandos e opções disponíveis.

## Organização do código
- Comandos e fluxo da CLI ficam em `jobs/cli.py`.
- Integrações com provedores e tratamento de erros de API ficam em `jobs/core/providers.py`.
- Tipos e enums compartilhados ficam em `jobs/core/types.py`.
- Reutilize os módulos existentes em `jobs/core/` antes de criar lógica duplicada.

## Ao alterar o código
- Preserve o comportamento dos comandos e filtros existentes.
- Encaminhe erros de API de forma explícita; não esconda falhas com retornos silenciosos.
- Atualize a documentação quando mudar opções ou comportamento visível da CLI.
- Adicione ou ajuste testes para cobrir o comportamento alterado.

## Testes
- Execute a suíte com `.venv/bin/python -m pytest -q`.
- Os testes do projeto ficam em `tests/`.