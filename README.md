# Secure Task Manager

A containerized, JWT-authenticated REST API for task management built with **Flask** and **PostgreSQL**, complete with **Docker Compose** for local development, **Terraform** for AWS infrastructure provisioning, **Ansible** for server configuration and deployment, and **Jenkins** pipelines for CI/CD.

---

## Tech Stack

- **Application:** Python 3.12, Flask 3.0.3, Flask-SQLAlchemy, Flask-JWT-Extended, Gunicorn, PostgreSQL (`psycopg2-binary`), Pytest
- **Containers:** Docker, Docker Compose (`postgres:16-alpine` + Flask app)
- **Infrastructure as Code:** Terraform (AWS VPC, ALB, EC2, Bastion Host, RDS PostgreSQL, ECR, Secrets Manager, IAM, S3 remote state)
- **Configuration & Deployment:** Ansible (`common`, `docker`, `aws_cli`, and `app` roles)
- **CI/CD:** Jenkins (`Jenkinsfile` pipelines for Terraform and App build/deploy)

---

## Project Structure

```text
secure-task-manager-main/
├── Jenkinsfile                          # Root starter Jenkins pipeline
└── secure-task-manager/
    ├── .env.example                     # Example environment variables
    ├── docker-compose.yml               # Local multi-container setup (Flask + PostgreSQL)
    ├── app/
    │   ├── Dockerfile                   # Production container image (Python 3.12 + Gunicorn)
    │   ├── requirements.txt             # Python dependencies
    │   ├── src/
    │   │   ├── main.py                  # Flask app factory & /health endpoint
    │   │   ├── database.py              # SQLAlchemy database setup
    │   │   ├── models.py                # User and Task models
    │   │   ├── auth.py                  # /register and /login endpoints
    │   │   └── tasks.py                 # CRUD endpoints for /tasks
    │   └── testes/
    │       └── test_health.py           # Health endpoint tests
    ├── ansible/
    │   ├── ansible.cfg
    │   ├── inventories/
    │   ├── playbooks/
    │   │   ├── site.yml                 # Server provisioning (common, docker, aws_cli)
    │   │   └── deploy.yml               # Application container deployment (app role)
    │   └── roles/
    ├── jenkins/
    │   ├── app/Jenkinsfile              # Build & push Docker image to ECR + run Ansible
    │   └── terraform/Jenkinsfile        # Terraform fmt, validate, plan, and apply
    └── terraform/
        ├── main.tf                      # VPC, public/private subnets, IGW, NAT Gateway
        ├── alb.tf                       # Application Load Balancer & target group (:80 -> :8000)
        ├── bastion.tf                   # Public bastion host for SSH ProxyJump
        ├── compute.tf                   # Private EC2 app server & RDS PostgreSQL instance
        ├── ecr.tf                       # Amazon ECR repository
        ├── iam.tf & iam-policy.json     # EC2 IAM instance profile and policies
        ├── jwt_secret.tf                # AWS Secrets Manager secret for JWT
        ├── security.tf                  # Security groups (ALB, App, Bastion, RDS)
        ├── backend.tf                   # S3 remote state configuration (ap-south-1)
        ├── providers.tf, variable.tf, output.tf, terraform.tfvars
```

---

## API Endpoints

All `/tasks` endpoints require a valid JWT Bearer token (`Authorization: Bearer <access_token>`).

| Method | Endpoint | Auth | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/health` | No | Health check (`{"status": "healthy"}`) |
| `POST` | `/register` | No | Register a user (`username`, `password` min 8 chars) |
| `POST` | `/login` | No | Authenticate and receive a JWT `access_token` |
| `GET` | `/tasks` | JWT | List all tasks belonging to the authenticated user |
| `POST` | `/tasks` | JWT | Create a task (`title` required, `description`, `status`) |
| `PUT` | `/tasks/<task_id>` | JWT | Update a task owned by the authenticated user |
| `DELETE` | `/tasks/<task_id>` | JWT | Delete a task owned by the authenticated user |

Valid task statuses: `pending` (default), `in-progress`, `completed`.

---

## Local Development (Docker Compose)

1. **Navigate to the project directory:**
   ```bash
   cd secure-task-manager
   ```

2. **Configure environment variables (optional for local Compose, required for standalone runs):**
   ```bash
   cp .env.example .env
   ```
   Update `JWT_SECRET_KEY` in `.env` with a strong random secret.

3. **Start the application and PostgreSQL database:**
   ```bash
   docker compose up --build
   ```
   The API will be available at `http://localhost:8000`.

4. **Verify the service:**
   ```bash
   curl http://localhost:8000/health
   ```

5. **Run tests:**
   ```bash
   cd app
   pytest testes/
   ```

---

## AWS Infrastructure & CI/CD

### Architecture Overview
- **Networking (`terraform/main.tf`):** Custom VPC with public and private subnets, an Internet Gateway, and a NAT Gateway.
- **Ingress (`terraform/alb.tf`):** Public Application Load Balancer listening on port `80` and forwarding traffic to the private EC2 instance on port `8000` with `/health` checks.
- **Compute & Data (`terraform/compute.tf`):** Private Ubuntu 22.04 EC2 app server (`t3.micro`) and private RDS PostgreSQL instance (`db.t3.micro`) with credentials stored in AWS Secrets Manager.
- **Access (`terraform/bastion.tf`):** Public bastion host (`t3.micro`) used by Ansible for SSH `ProxyCommand` access into the private app server.
- **Registry (`terraform/ecr.tf`):** Amazon ECR repository (`secure-task-manager-dev`) for storing Docker images.

### Jenkins Pipelines
- **Infrastructure Pipeline (`secure-task-manager/jenkins/terraform/Jenkinsfile`):**
  Runs `terraform fmt -check`, `terraform init`, `terraform validate`, and `terraform plan`, with a manual approval gate before `terraform apply` (controlled via the `TERRAFORM_ACTION` parameter: `plan` or `apply`).
- **Application Pipeline (`secure-task-manager/jenkins/app/Jenkinsfile`):**
  - Parameterized with `PLAYBOOK` (`site.yml` or `deploy.yml`) and `CHECK_ONLY` (`--check` dry run).
  - When `deploy.yml` is selected, builds a `linux/amd64` Docker image from `secure-task-manager/app` and pushes it to Amazon ECR.
  - Reads `bastion_public_ip` and `ec2_private_ip` from Terraform outputs and executes the selected Ansible playbook against the private EC2 instance via the bastion host.

**Required Jenkins Credentials:**
- `aws-jenkins`: AWS credentials for Terraform, ECR, and S3 state access.
- `app-ssh-key`: SSH private key for Ansible connections to the bastion and app server.
