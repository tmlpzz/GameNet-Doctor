# GameNet Doctor

Ferramenta gratuita e de código aberto para Windows, projetada para investigar problemas de conexão durante jogos e identificar processos que emitem sons inesperados.

[English](README.md) · [Licença MIT](LICENSE)

**Ajude a testar ou contribuir:** [Guia de testes](TESTING.md) · [Issues abertas](https://github.com/tmlpzz/GameNet-Doctor/issues) · [Segurança](SECURITY.md)

## Prévia em desenvolvimento

- Latência IPv4 real via ICMP, com um destino principal e um segundo opcional.
- Gráfico, ping atual, média, pico, jitter e perda de pacotes.
- Monitor de picos das sessões de áudio do dispositivo de saída padrão.
- Histórico de eventos com horário, nome do processo, PID e pico.
- Exportação opcional de relatório JSON e CSV (CSV na branch main); sem telemetria e sem alterações de sistema.

## Como iniciar

1. Instale [Python 3.11 ou 3.12](https://www.python.org/downloads/windows/) com Tcl/Tk e o launcher do Python.
2. Extraia a pasta do projeto.
3. Execute `iniciar.bat`. Na primeira execução será necessário acesso à internet para instalar as dependências gratuitas.
4. Use a aba **Rede** ou **Áudio** e clique em iniciar. As duas podem funcionar simultaneamente.

Um executável experimental e não assinado está disponível nos [builds do Windows](https://github.com/tmlpzz/GameNet-Doctor/actions/workflows/windows-build.yml) bem-sucedidos. Os artefatos expiram em sete dias e exigem login no GitHub para baixar. O código-fonte continua sendo a opção de prévia suportada; falta a validação real no desktop.

Alternativa no PowerShell, dentro da pasta:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe run.py
```

## Diagnóstico

**Rede:** deixe o destino principal em 1.1.1.1, ou escolha outro endereço IPv4/nome DNS. Execute `ipconfig` e copie o gateway padrão IPv4 para o segundo destino. Isso ajuda a comparar o roteador (inclusive em redes mesh) com um destino externo. Picos em ambos podem indicar problema local; picos só no externo podem apontar para o caminho externo. Não é uma conclusão automática.

As métricas consideram as últimas 120 amostras por destino, e os cartões mostram o destino principal. Jitter é a média das diferenças absolutas de latência entre medições bem-sucedidas consecutivas. Perda é a proporção de tentativas ICMP concluídas sem resposta bem-sucedida, excluindo erros locais do monitor. ICMP não mede diretamente o ping UDP do jogo; o destino pode também filtrar pings.

**Áudio:** inicie o monitor, volte para o jogo e procure no histórico o horário em que ouviu o efeito. O programa verifica picos aproximadamente a cada 100 ms, atualiza as sessões a cada segundo e registra atividade a partir de 2%. Três amostras silenciosas separam eventos. O pico representa amplitude, não volume percebido. Sons muito curtos podem escapar; navegadores podem aparecer como um único processo. A captura abrange apenas o dispositivo padrão de reprodução, não o microfone, e não grava áudio.

**Relatório:** use Exportar JSON para métricas e amostras ou Exportar CSV (branch main) para uma tabela de amostras e eventos de áudio. Latência ausente fica vazia, não zero. Textos que possam ser interpretados como fórmulas em planilhas são escapados. Antes de compartilhar, revise endereços IP, nomes de programas e PIDs.

## Privacidade e limitações

O programa funciona localmente e não tem telemetria, login, pagamento ou modificação de drivers, registro ou firewall. Não injeta código em jogos. Os únicos pacotes de rede gerados pelo monitor são os necessários às consultas DNS e aos testes ICMP dos destinos configurados. Nenhuma garantia de compatibilidade com anti-cheats é oferecida. A interface atual é em português; a documentação também está em inglês.

A versão 0.1.0 foi distribuída como código-fonte; ainda não há instalador ou executável assinado. Testes reais de áudio e interface no Windows ainda precisam ser feitos.

## Testes

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

## Contribuição

O projeto está publicado no [GitHub](https://github.com/tmlpzz/GameNet-Doctor). Veja as [issues abertas](https://github.com/tmlpzz/GameNet-Doctor/issues) e [CONTRIBUTING.md](CONTRIBUTING.md) para contribuir. Não publique relatórios de diagnóstico pessoais.
