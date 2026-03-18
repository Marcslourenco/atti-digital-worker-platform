# ATTI Digital Worker Platform

Orquestração de workers stateless, roteamento de tarefas e multi-tenant core para o ecossistema ATTI.

## Componentes

- **Workers**: Pool de workers para processamento paralelo
- **Router**: Roteamento inteligente de tarefas
- **Orchestrator**: Orquestração de fluxos complexos
- **Multi-tenant**: Suporte a múltiplos tenants com isolamento

## Arquitetura

```
Event → Queue → Router → Worker Pool → Result
```

## Uso

```python
from atti_digital_worker_platform import WorkerRouter, WorkerPool

router = WorkerRouter()
pool = WorkerPool(workers=100)
```

## Licença

MIT
