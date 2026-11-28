<a name="top"></a>

<div align="center">

<img src="./terminal.svg" width="840" alt="Terminal session. whoami: Swayam Kumar, software engineer — backend, data & AI, DevOps. systemctl status swayam: active (building) APIs, queues, pipelines, deploys. Motto: if it isn't monitored, it isn't in production.">

### Hi, I'm Swayam. Treat this profile like a service: everything below is running somewhere.

[`deployments`](#work) · [`stack.yaml`](#stack) · [`git log`](#log) · [`describe`](#about) · [`ping`](#contact)

</div>

<a name="work"></a>

## `$ kubectl get deployments`

| NAME | WHAT IT DOES | THE PROOF | BUILT WITH | ENDPOINT |
|---|---|---|---|---|
| [**churn-analytics**](https://github.com/swayamkr03/Customer_churn_analysis_dashboard) | Predicts which customers are about to leave, and why | **0.8432 ROC-AUC** across 7,043 customers and 21 attributes, with per-customer risk scores | Python · scikit-learn · PostgreSQL · Power BI · Streamlit | [live ↗](https://customerchurn-dashboard.streamlit.app/) |
| [**dispatchgrid**](https://github.com/swayamkr03/DispatchGrid) | Shipment platform for sellers and delivery partners | Assigns partners by ZIP coverage and capacity; email runs on Celery workers; JWT roles with token revocation | FastAPI · PostgreSQL · Redis · Celery · React · Docker | [code ↗](https://github.com/swayamkr03/DispatchGrid) |
| [**deployflow**](https://github.com/swayamkr03/DeployFlow) | Push a commit, watch it reach a Kubernetes cluster | GitHub Actions builds commit-addressed images, Argo CD syncs them, Prometheus and Grafana watch the nodes | Kubernetes · Argo CD · Helm · GitHub Actions · AWS EC2 | [code ↗](https://github.com/swayamkr03/DeployFlow) |
| [**rag-service**](https://github.com/swayamkr03/RAG_SERVICE) | Upload a PDF, ask it questions, get answers with sources | Async ingestion chunks and embeds documents into Qdrant, then retrieves passages to ground each answer | FastAPI · Qdrant · OpenAI · LlamaIndex · Inngest | [live ↗](https://rag-service-1lbq.onrender.com/) |

<details>
<summary><code>$ kubectl get deployments --all-namespaces</code></summary>
<br>

| NAME | WHAT IT DOES | BUILT WITH | ENDPOINT |
|---|---|---|---|
| [**sprintboard**](https://github.com/swayamkr03/SprintBoard) | Issue tracker with projects, assignments, priorities, and comments | React · ASP.NET Core · EF Core · SQLite | [live ↗](https://sprintboard-web-swayamkr03.onrender.com) |
| [**devconnector**](https://github.com/swayamkr03/DevConnector) | Developer community with profiles, posts, comments, and likes | MongoDB · Express · React · Redux | [live ↗](https://devconnector-3ctv.onrender.com/) |
| [**bert-sentiment**](https://github.com/swayamkr03/bert-sentiment-analysis) | Fine-tuned BERT tweet classifier with confidence scores | PyTorch · Transformers · Streamlit | [live ↗](https://bert-sentiment-analysis03.streamlit.app/) |
| [**fastapi-media**](https://github.com/swayamkr03/FastAPI_media_app) | Media-sharing app with JWT auth and image uploads | FastAPI · async SQLAlchemy · ImageKit | [live ↗](https://fastapi-media-app.onrender.com) |
| [**sql-ai-agent**](https://github.com/swayamkr03/SQL_AI_Agent) | Ask a database questions in plain English, fully local | Llama 3.2 · Ollama · SQLite | [code ↗](https://github.com/swayamkr03/SQL_AI_Agent) |
| [**etl-pipeline**](https://github.com/swayamkr03/ETL_Pipeline) | Pulls customer data from REST APIs, validates it, and reports on its quality | Python · Pandas · SQLite | [code ↗](https://github.com/swayamkr03/ETL_Pipeline) |
| [**leetcode**](https://github.com/swayamkr03/Leetcode_solutions) | Data structures, algorithms, and SQL practice | Java · SQL | [code ↗](https://github.com/swayamkr03/Leetcode_solutions) |

Free-tier endpoints sleep when idle, so give the live ones a few seconds to wake up.

</details>

<a name="stack"></a>

## `$ cat stack.yaml`

```yaml
languages:   [Python, Java, JavaScript, TypeScript, SQL, Bash]
backend:     [FastAPI, Flask, Node.js, Express, Spring Boot]
async:       [RabbitMQ, Celery, Redis]
data:        [PostgreSQL, MongoDB, Pandas, Power BI, Streamlit, Plotly, Excel]
ai:          [scikit-learn, PyTorch, Transformers, RAG, Qdrant, LangChain, LlamaIndex]
delivery:    [Docker, Kubernetes, GitHub Actions, Argo CD, Helm, AWS]
watching_it: [Prometheus, Grafana]
```

<a name="log"></a>

## `$ git log --oneline --author=swayam`

```text
a3f9c21 (HEAD -> learning) wip: system design, production observability, financial analytics
7d14e08 (tag: jio-platforms) feat: automate document conversion and cloud storage, thousands of assets a day
5b02c7a feat: RabbitMQ background services with Redis caching and workflow tracking
e91d3f4 feat: SLA monitoring, error handling, and structured logs for async pipelines
1c0ffee init: Computer & Communication Engineering degree
```

The middle three commits are from my time as a **Backend Engineering Intern at Jio Platforms**, where I worked on the pipelines that convert, preprocess, and store documents at scale.

<a name="about"></a>

## `$ kubectl describe engineer swayam`

I like the unglamorous parts of software: the queue that keeps the API fast, the pipeline that cleans the data before anyone trusts the chart, the deploy that happens without anyone touching a server.

So I build whole systems, end to end. Data goes in raw, gets validated, lands in a database, feeds a model or a dashboard, sits behind an authenticated API, ships through CI, and gets monitored once it's live. Most of the projects above cover at least three of those steps.

<a name="contact"></a>

## `$ ping swayam`

```text
64 bytes from swayam: icmp_seq=1 ttl=64  # open to projects, questions, and collaboration
```

<div align="center">

[![LinkedIn](https://img.shields.io/badge/LinkedIn-Connect-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white)](https://www.linkedin.com/in/swayam-kumar-970668247)
[![Email](https://img.shields.io/badge/Email-Say%20hello-0b1220?style=for-the-badge&logo=gmail&logoColor=67E8F9)](mailto:swayamkumar312@gmail.com)
[![GitHub](https://img.shields.io/badge/GitHub-swayamkr03-0b1220?style=for-the-badge&logo=github&logoColor=67E8F9)](https://github.com/swayamkr03?tab=repositories)

![Profile views](https://hits.sh/github.com/swayamkr03.svg?style=flat-square&label=requests%20served&color=0891b2)

[`$ cd ~` ↑](#top)

</div>
