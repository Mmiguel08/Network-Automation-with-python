# Automação de Redes com Python: Configuração como Código

EVE-NG + Cisco IOS XR + Python/Scrapli: backup, alteração de configuração e diagnóstico OSPF.
Material de apoio ao artigo de Moises Miguel.

> Os tempos e capturas apresentados são os registados no artigo. Valide os scripts no seu laboratório antes de usar.

![Topologia](lab-ospf-rx/docs/img/01-topologia.png)

> **Nota sobre a topologia:** o servidor do laboratório é um **Windows Server**, e os scripts foram
> executados a partir de uma máquina **Windows** (PowerShell). Algumas versões da publicação podem
> apresentar um ícone de Linux nesse servidor.

## Endereçamento

| Equipamento | Loopback0 | Gi0/0/0/0 | Gi0/0/0/1 | Gi0/0/0/2 |
|---|---|---|---|---|
| Router-1 | 10.10.0.1/32 | 10.10.0.13/30 (R3) | 10.10.0.5/30 (R2) | 192.168.1.101/24 |
| Router-2 | 10.10.0.2/32 | 10.10.0.6/30 (R1) | 10.10.0.10/30 (R3) | 192.168.1.102/24 |
| Router-3 | 10.10.0.3/32 | 10.10.0.14/30 (R1) | 10.10.0.9/30 (R2) | 192.168.1.103/24 |

Windows Server: 192.168.1.14/24. Gerência (MgmtEth0/0/CPU0/0): 192.168.100.11 a .13.

## Como usar

1. No EVE-NG, monte a topologia acima com imagens IOS XR (não incluídas; são licenciadas pela Cisco).
   Ligue também as portas de gerência a uma rede acessível ao seu PC.
2. Em cada router, entre em `configure`, cole o ficheiro de `configs/`, saia com `end` e gere a chave com `crypto key generate rsa`.
3. Prepare o ambiente virtual e instale as dependências:

```powershell
conda create -n lab-ospf python=3.11 -y
conda activate lab-ospf
pip install -r automation\requirements.txt
```

4. Defina as credenciais como variáveis de ambiente:

```powershell
$env:NET_USERNAME = "admin"
$env:NET_PASSWORD = "a-sua-password"
```

5. Execute:

```powershell
python .\automation\read_config.py
python .\automation\write_config.py "Loopback0-managed-by-automation"
python .\automation\ospf_diagnose.py
```

Por omissão a execução é sequencial; `--parallel` liga aos routers em simultâneo.

## Reproduzir a falha

No Router-1:

```
interface GigabitEthernet0/0/0/1
 mtu 1000
commit
```

Execute o diagnóstico. Para corrigir: `no mtu` e `commit`.

## Testes offline

```bash
pip install pytest
python -m pytest tests
```

## Resultados

Ver [docs/resultados.md](docs/resultados.md).

## Trabalhos futuros

**ContainerLab:** migrar o laboratório do EVE-NG para o ContainerLab, descrevendo toda a topologia
num ficheiro YAML versionável, com implantação mais rápida e menor consumo de recursos.

**Servidores MCP e agentes de IA:** expor as rotinas Python/Scrapli através do Model Context Protocol
(MCP), para que um assistente de IA interprete pedidos em linguagem natural, como
*"verifique por que o OSPF caiu entre o roteador 1 e o roteador 2"*, e os traduza em chamadas às
ferramentas de leitura, escrita e diagnóstico.
