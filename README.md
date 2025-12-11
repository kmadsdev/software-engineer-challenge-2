# Software Engineer Observability Challenge

# Documentação Geral e Arquitetura do Sistema
Este projeto é uma solução de observabilidade simplificada, formada por um conjunto de microserviços leves escritos em Go, organizados em modelo MVC, com um frontend React separado, e um único banco MySQL centralizando dados de alertas e incidentes.

### O sistema deve:
- Gerenciar alertas configuráveis via API.
- Receber métricas externas e validar contra as regras dos alertas.
- Registrar incidentes quando métricas violarem condições.
- Expor métricas internas da aplicação (/metrics).
- Expor status de saúde (/health).
- Rodar em Docker com auto-configuração (seed + metric-generator).
- Futuramente ser orquestrado em Kubernetes e monitorado em cloud (GCP).

## Stack do Projeto
Camada | Tecnologia | Observação
-------|------------|-----------
Frontend | React + Vite + JS/HTML/CSS | SPA simples para visualizar alertas, incidentes e métricas
Backend | GO, Microserviços | Go (Golang) API dividida por domínios: Alerts Service, Incidents Service, Metrics Service, Health Service
Banco de Dados | MySQL | Tabelas: alerts e incidents
Logs | JSON inline (1 evento por linha)	Padrão para facilitar coleta por ELK/Datadog/Grafana Loki
Containerização | Docker + Docker Compose Setup local
Orquestração | Kubernetes (futuro) Deploy, autoscaling, observabilidade
Cloud | Google Cloud Platform | Cloud SQL, GKE, Cloud Run, Cloud Logging, Cloud Monitoring
Documentação | Postman | Coleção documentando todos endpoints


## Arquitetura Geral do Sistema
Microserviços Leves (Go + MVC). <br>
O backend será dividido logicamente em 4 microsserviços:

### 1. Alert Service
CRUD + enable/disable de alertas
Endpoints:
- POST /alerts
- GET /alerts
- GET /alerts/{id}
- PATCH /alerts/{id}
- PATCH /alerts/{id}/enable
- DELETE /alerts/{id}


<br><br>


### 2. Metrics Receiver Service
Recebe payload:
```json
{"metricName":"throughput","appName":"ms-system-02","value":1651}
```
Valida contra alertas e cria incidentes se necessário. <br>
Será o serviço responsável por rodar continuamente com o metric-generator como "load generator".


<br><br>


### 3. Incident Service
Somente manipula incidentes gerados pelo Metrics Receiver.
Tabela:

Campo | Tipo
------|-----
timestamp | int
alert_id | int


<br><br>


### 4. System Metrics Service
Expõe `/health` e `/metrics` para Prometheus.
- `/health` → verifica MySQL + microserviços
- `/metrics` → expõe:
    - total de incidentes por alerta
    - total de alertas habilitados/desabilitados
    - total de incidentes por app



### Arquitetura Visual
```
                         +-----------------------+
                         |      React Frontend   |
                         |  Dashboard/Monitoring |
                         +-----------+-----------+
                                     |
                                     | HTTP
                                     v
                  +------------------+------------------+
                  |     API Gateway / BFF (opcional)    |
                  +-------------+-----------------------+
                                |
       +------------------+-----+---------------+--------------------+
       |                  |                     |                    |
       v                  v                     v                    v
+--------------+   +----------------+   +----------------+   +-----------------+
| Alert Svc    |   | Metrics Svc    |   | Incident Svc   |   | System Metrics  |
| CRUD Alerts  |   | Recebe métricas|   | Registra inc.  |   | /health /metrics|
+------+-------+   +--------+-------+   +-------+--------+   +-------+---------+
       |                    |                   |                    |
       |                    |                   |                    |
       +--------------------+-------------------+--------------------+
                                MySQL Database

```


### Fluxo de Funcionamento da Aplicação
Boot com Docker Compose
```
docker-compose up -d
```
- sobe um banco MySQL
- subir todos microserviços
- rodar um container “seed” que:
    - lê o arquivo `alerts-list.csv`
    - cadastra alertas uma única vez
- sobre o `metric-generator.sh` como container e disparar métricas automaticamente em loop infinito


### Estrutura dos Bancos
#### Tabela alerts
(id, app_name, title, description, enabled, metric, condition, threshold)

#### Tabela incidents
(timestamp, alert_id)

<br>

Regras:
- Todos campos obrigatórios
- alert_id é único
- N alertas podem ter o mesmo appName



## Arquitetura de Observabilidade
### Objetivos
- Coletar métricas de aplicação (`/metrics`) e sistema (k8s).
- Armazenar logs JSON-inline centralizados.
- Criar alertas acionáveis (pagos/Slack/email).
- Dashboard para visualização (Grafana) e histórico.

### Componentes recomendados

- Instrumentação (app)
    - Expor /metrics no formato Prometheus (já definido no desafio).
    - Logs em JSON inline (uma linha = um JSON) para endpoints relevantes.

- Coletor de métricas:
    - Managed Service for Prometheus (ou Prometheus no cluster se preferir self-managed). Use o exporter scraping nos endpoints dos serviços. 
Google Cloud Documentation

- Visualização:
    - Grafana (deploy em GKE ou Grafana Cloud). Grafana consome Prometheus (Managed Prometheus) para dashboards. 
d3vtech.com

- Alerting:
    - Prometheus Alertmanager (self-managed) ou Cloud Monitoring Alerting integrado ao Managed Prometheus para escalonamento/notifications. 
Google Cloud
+1

- Logs:
    - Cloud Logging (Stackdriver) ingestion: envie logs do stdout/stderr dos containers (JSON), com labels (service, pod, alert_id quando aplicável). Cloud Logging suporta análise, alertas e export para BigQuery / storage. 
Google Cloud

- Tracing (opcional, recomendado):
    - OpenTelemetry → Cloud Trace / Jaeger para traces distribuídos.


### Fluxo de dados (observabilidade)

1. Application services expõem /metrics e escrevem logs JSON inline no stdout.
2. Managed Prometheus (ou sidecar Prometheus) faz scrape desses endpoints. 
Google Cloud Documentation
3. Logs são colhidos pelo agente nativo do GKE/Cloud Logging. 
Google Cloud
4. Grafana consulta Managed Prometheus para dashboards; Alertmanager / Cloud Monitoring dispara notificações.
5. Traces (OpenTelemetry) enviados para Cloud Trace/Jager para investigação de latência.

### Métricas e alertas específicos (sugestões)
- Métricas: incidents_total{alert_id="X"}, alerts_enabled_total, app_name_incidents_qtd{app_name="ms-system-01"} — já requerido pelo desafio (formato Prometheus).
- Alertas: p.ex. incidents_total{alert_id="X"} > 0 → criar alerta no Cloud Monitoring ou Alertmanager.
- SLO/SLI: response_time percentil, error_rate etc. Alertas baseados em SLOs.

### Arquitetura GCP (cloud)
- GKE (Google Kubernetes Engine) — rodar os microserviços (Alert, Metrics receiver, Incident, System metrics, Grafana). Use Autopilot para reduzir overhead ou Standard se precisar de controle fino. GKE é ideal para microservices e workloads stateful/complexos. 
- Cloud SQL for MySQL — banco gerenciado para alerts e incidents. Siga práticas de Cloud SQL para conexões, alta disponibilidade e backups. 
- Managed Service for Prometheus — coleta/armazenamento de métricas compatível com Prometheus sem precisar gerenciar instância Prometheus. 
- Cloud Monitoring & Cloud Logging — painel central de métricas, alertas e logs. Integração nativa com GKE/Cloud SQL. 
- Grafana — dashboards (pode rodar em GKE ou usar Grafana Cloud; integre com Managed Prometheus e Cloud Monitoring). 
- Secret Manager — armazenar credenciais do DB, tokens, chaves.
- Artifact Registry — guardar imagens docker privadas.
- Cloud Build / GitHub Actions — pipelines de CI/CD para build, tests e push de imagens.
- Terraform — IaC para criar GKE, Cloud SQL, roles, service accounts.
- Workload Identity — evitar chaves de serviço, fazer o mapeamento entre service accounts GCP e service accounts K8s. (melhor prática de segurança). 
Grafana Labs

### Arquitetura do GCP
```
    Developers (repo + CI) 
      |
    Cloud Build / GitHub Actions
      |
    Artifact Registry (docker images)
      |
    -------------------------------
    | GKE Cluster (microservices) |  Managed Prometheus
    |   - alert-svc               |  - Scrapes /metrics
    |   - metrics-receiver        |  - Stores metrics
    |   - incident-svc            |
    |   - grafana (optional)      |
    -------------------------------
      |
    VPC / Private IP
      |
    Cloud SQL (MySQL) <- Secret Manager (DB creds)
      |
    Cloud Logging <- logs (json-inline)
      |
    Cloud Monitoring & Alerting -> Notifications (Slack/Email/PagerDuty)
```

