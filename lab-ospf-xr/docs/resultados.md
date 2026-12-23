# Resultados

Valores registados no artigo, medidos no laboratório do autor.

| Cenário | Automatizado | Manual | Sucesso |
|---|---|---|---|
| Leitura de configuração (3 routers) | 3,73 s | não registado | 3/3 |
| Alteração de descrição (3 routers) | 8,78 s | não registado | 3/3 |
| Diagnóstico de falha OSPF (MTU) | 6,68 s | ~4 min 20 s | causa identificada |
| Diagnóstico após correção | 6,66 s | - | 3 enlaces FULL |

## Evidências (capturas do laboratório)

### Leitura e backup
![Leitura](img/03-leitura.png)

### Alteração de configuração
![Antes](img/04-interfaces-antes.png)
![Execução](img/05-escrita.png)
![Depois](img/06-interfaces-depois.png)

### Falha OSPF por MTU
![MTU 1000](img/07-mtu-falha.png)
![EXSTART](img/08-ospf-exstart.png)
![Diagnóstico](img/09-diagnostico-falha.png)

### Correção
![MTU 1514](img/10-mtu-corrigido.png)
![Diagnóstico OK](img/11-diagnostico-ok.png)
