# Contributing / Como contribuir

Thanks for helping with GameNet Doctor! This early Windows preview needs people who can test it, describe issues, improve documentation, or contribute code. You do not need to be an experienced Python developer.

## Start here (English)

- **Test on Windows:** follow [the manual test guide](TESTING.md) and share results in [issue #1](https://github.com/tmlpzz/GameNet-Doctor/issues/1).
- **First code contribution:** see [good first issues](https://github.com/tmlpzz/GameNet-Doctor/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22). Comment on the issue with the part you intend to work on, so maintainers can coordinate.
- **Report a bug or propose a feature:** [open an issue](https://github.com/tmlpzz/GameNet-Doctor/issues/new/choose) with reproducible steps, expected and actual behavior, and Windows/Python versions. Avoid submitting private IP addresses, process names and other personal data.

### Local development

Fork the repository. Clone your fork, create a branch, then run these commands in PowerShell from the project folder:

```powershell
git switch -c fix/short-description
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe run.py
```

Replace the example branch name with your own. Python 3.11 can also be used. Platform-independent tests run outside Windows; the real network/audio APIs require Windows.

### Pull requests

- Keep the change focused and explain why it is needed.
- Add or update tests for changed behavior; document any manual testing that you actually performed.
- Update English and Portuguese documentation if behavior changes.
- Clearly disclose AI assistance if used, review generated code, and do not submit fabricated test results.
- Do not add telemetry, driver changes, anti-cheat bypasses or instructions to disable security controls.

Do not execute commands from unsolicited comments that download and immediately run remote scripts. See [Security](SECURITY.md). We welcome substantive contributions, not engagement or PRs created solely to inflate statistics.

## Comece aqui (Português)

- **Teste no Windows:** siga o [guia de testes](TESTING.md) e compartilhe seus resultados na [issue #1](https://github.com/tmlpzz/GameNet-Doctor/issues/1).
- **Primeira contribuição:** veja as [tarefas para iniciantes](https://github.com/tmlpzz/GameNet-Doctor/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22) e comente a parte que pretende implementar.
- **Relate um erro ou sugira uma função:** abra uma [issue](https://github.com/tmlpzz/GameNet-Doctor/issues/new/choose) com versões, passos reproduzíveis, resultado esperado e observado. Remova dados pessoais.

Faça um fork, clone o seu fork e siga os comandos de desenvolvimento acima. Mantenha mudanças focadas, escreva testes, atualize a documentação nos dois idiomas e descreva apenas testes realmente realizados. Se usar IA, informe e revise o código gerado. Não introduza telemetria, alterações de drivers ou formas de burlar anti-cheats. Não execute scripts enviados por desconhecidos; leia [Security](SECURITY.md).
