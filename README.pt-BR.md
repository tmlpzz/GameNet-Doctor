# GameNet Doctor

Ferramenta gratuita e de código aberto para Windows, projetada para investigar problemas de conexão durante jogos e identificar processos que emitem sons inesperados.

[English](README.md) · [Licença MIT](LICENSE)

## Versão 0.1.0 — prévia inicial

- Latência IPv4 real via ICMP, com um destino principal e um segundo opcional.
- Gráfico, ping atual, média, pico, jitter e perda de pacotes.
- Monitor de picos das sessões de áudio do dispositivo de saída padrão.
- Histórico de eventos com horário, nome do processo, PID e pico.
- Exportação opcional de relatório JSON; sem telemetria e sem alterações de sistema.

## Como iniciar

1. Instale [Python 3.11 ou 3.12](https://www.python.org/downloads/windows/) com Tcl/Tk e o launcher do Python.
2. Extraia a pasta do projeto.
3. Execute `iniciar.bat`. Na primeira execução será necessário acesso à internet para instalar as dependências gratuitas.
4. Use a aba **Rede** ou **Áudio** e clique em iniciar. As duas podem funcionar simultaneamente.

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

**Relatório:** clique em Exportar relatório para gravar um JSON com resultados. Antes de compartilhar, revise endereços IP, nomes de programas e PIDs.

## Privacidade e limitações

O programa funciona localmente e não tem telemetria, login, pagamento ou modificação de drivers, registro ou firewall. Não injeta código em jogos. Os únicos pacotes de rede gerados pelo monitor são os necessários às consultas DNS e aos testes ICMP dos destinos configurados. Nenhuma garantia de compatibilidade com anti-cheats é oferecida. A interface atual é em português; a documentação também está em inglês.

A primeira versão é distribuída como código-fonte, sem instalador ou executável assinado. Testes reais de áudio e interface no Windows ainda precisam ser feitos.

## Testes

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

## Publicação no GitHub

Crie um repositório vazio chamado `GameNet-Doctor` em sua conta. Envie todos os arquivos da pasta (incluindo os arquivos ocultos, exceto caches e ambiente virtual). Se tiver Git, abra o terminal na pasta:

```bash
git init
git add .
git commit -m "Initial GameNet Doctor preview"
git branch -M main
git remote add origin https://github.com/SEU-USUARIO/GameNet-Doctor.git
git push -u origin main
```

Substitua SEU-USUARIO pelo seu usuário real. Não publique relatórios de diagnóstico pessoais. Veja [CONTRIBUTING.md](CONTRIBUTING.md) para contribuir.
