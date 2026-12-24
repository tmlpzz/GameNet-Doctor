# Manual testing / Testes manuais

This is a test plan, not a claim that the following checks have passed. The Windows CI checks imports and loopback ICMP; it does not exercise a real audio device or the visible desktop interface.

## Preparation / Preparação

Use Windows 10 or 11, the source launcher from this repository and Python 3.11/3.12. If testing an experimental CI executable, note its exact build/commit. Do not disable security software or run unsolicited scripts. The app does not need administrator privileges.

Use Windows 10 ou 11, o inicializador do código-fonte e Python 3.11/3.12. Se testar o executável experimental de CI, anote o build/commit. Não desative proteções nem execute scripts enviados por desconhecidos.

## Checklist

| Check / Teste | Expected / Esperado |
|---|---|
| Open the app / Abrir o programa | Window opens; Rede and Áudio tabs are visible. |
| Start network test with 127.0.0.1 / Testar loopback | Successful samples appear if local ICMP is available; 0 ms is possible. |
| Optional gateway + public destination / Gateway e IP externo | Distinct results appear; compare with ordinary ping. Do not assume identical timing. |
| Stop and restart network test / Parar e reiniciar | Old run no longer updates the new run; new samples populate the chart. |
| Play audio in a known application / Reproduzir áudio em um app conhecido | A readable default-device session may trigger an event; compare process and time. Short clips can be missed. |
| Stop audio monitor / Parar monitor de áudio | Live rows clear; history remains available until a new run. |
| Export JSON and CSV on main / Exportar JSON e CSV na main | Files open as text, retained events and samples are present, missing latency is blank in CSV. |
| Close window during monitoring / Fechar durante testes | Window closes without requiring a forced shutdown. |

## Report / Relatório

Post a sanitized result in [issue #1](https://github.com/tmlpzz/GameNet-Doctor/issues/1), or open a separate issue for a reproducible bug.

```text
Windows version:
Python version or CI build/commit:
Source launcher or experimental executable:
Test(s) attempted:
Observed result (pass/fail/not tested):
Expected vs actual:
Reproduction steps, if applicable:
Sanitized logs/screenshots, if helpful:
```

Use only your own test results. You may report a single check. Review exports before sharing: IPs, process names and PIDs can reveal information about your environment.

Use apenas os resultados dos seus próprios testes. Você pode relatar um único item. Revise os arquivos antes de compartilhá-los.
