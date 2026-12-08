# Malnad Spice Kitchen — End-to-End 3-Tier DevOps CI/CD Project

A full-stack restaurant table check-in and digital menu web application deployed using **Infrastructure as Code (Terraform)**, **Automated CI/CD (Jenkins)**, **Containerization (Docker)**, and a managed cloud database (**AWS RDS for SQL Server**).

---

## Architecture Overview

```text
[ Developer (VS Code) ] 
        │  git push
        ▼
[ GitHub Repository ] 
        │  Checkout SCM
        ▼
[ AWS EC2 (Ubuntu 24.04) — Provisioned via Terraform ]
   ├── Jenkins CI/CD Pipeline (Port 8080)
   │      ├── Builds Docker Image (python:3.11-slim-bookworm)
   │      ├── Injects Secrets via Jenkins Credentials
   │      └── Deploys Stateless Container (Port 8081 -> 5000)
   └── Docker Engine
          └── Python Flask API + Frontend UI (login.html & index.html)
                 │  pymssql (TCP Port 1433)
                 ▼
[ AWS RDS (SQL Server Express) ] ◄── Inspected via SSMS
```

---

## Tech Stack
* **Cloud & Infrastructure as Code:** AWS (EC2, RDS, VPC Security Groups), Terraform
* **CI/CD & Source Control:** Git, GitHub, Jenkins (Declarative Pipeline)
* **Containerization:** Docker (`python:3.11-slim-bookworm`)
* **Backend & Database:** Python 3, Flask, `pymssql`, AWS RDS (Microsoft SQL Server Express), SSMS
* **Frontend:** HTML5, CSS3, Vanilla JavaScript

---

## Key Features & DevOps Practices Implemented
1. **Infrastructure as Code (`terraform/main.tf`):** Automated provisioning of an Ubuntu 24.04 EC2 instance (`t3.small`) and custom Security Groups opening only required ports (`22`, `8080`, `8081`).
2. **Table Check-In Flow (`login.html` & `index.html`):** Customers enter their Name, Seated Table Number, and 10-digit Mobile Number to unlock the interactive category-filtered menu.
3. **Stateless Container Architecture:** Decoupled application compute (Docker container on EC2) from persistent storage (AWS RDS SQL Server) so containers can be destroyed and recreated on every deployment without data loss.
4. **Zero Hardcoded Secrets:** Database host and credentials are injected at runtime using **Jenkins Credentials (`withCredentials`)** and OS environment variables.
5. **Automated Database Bootstrapping:** On startup, `app.py` automatically checks and creates `RestaurantDB` and the `customer_checkins` schema if not present.

---

## Project Structure

```text
├── terraform/
│   └── main.tf              # AWS EC2 & Security Group IaC definition
├── app.py                   # Python Flask backend & RDS SQL Server integration
├── login.html               # Customer table check-in landing page
├── index.html               # Interactive restaurant menu UI
├── style.css                # Responsive styling
├── script.js                # Category filtering & chef special logic
├── requirements.txt         # Python dependencies (flask, flask-cors, pymssql)
├── Dockerfile               # Container image specification
└── Jenkinsfile              # 4-stage declarative CI/CD pipeline
```

---

## Deployment Workflow

1. **Provision Infrastructure:**
   ```bash
   cd terraform
   terraform init
   terraform plan
   terraform apply
   ```
2. **Configure Jenkins Pipeline:**
   * Store the RDS master password in **Jenkins Credentials** (`Secret text` with ID `rds-db-password`).
   * Create a Pipeline job pointing to `Jenkinsfile` via SCM.
3. **Build & Verify:**
   * Trigger **Build Now** in Jenkins to build the Docker image and deploy on port `8081`.
   * Submit a table check-in via `http://<EC2-PUBLIC-IP>:8081` and query `SELECT * FROM RestaurantDB.dbo.customer_checkins;` in **SSMS**.

---

## Project Showcase (Screenshots)
* *(Upload your screenshots to a `screenshots/` folder in GitHub and link them here!)*
  * **Customer Check-In & Menu UI:** `screenshots/checkin-ui.png` & `screenshots/menu-ui.png`
  * **Jenkins Pipeline Console & Build:** `screenshots/jenkins-build.png`
  * **AWS EC2 & RDS Infrastructure:** `screenshots/aws-rds-ec2.png`
  * **Live Customer Records in SSMS:** `screenshots/ssms-records.png`

  ### Customer Check-In & Menu UI
![Customer Check-In Screen](screenshots/checkin-ui.png)
![Interactive Menu Screen](screenshots/menu-ui.png)

### Jenkins CI/CD Pipeline & Console Output
![Jenkins Build Success](screenshots/jenkins-build.png)

### AWS RDS SQL Server & Live SSMS Records
![AWS RDS Instance](screenshots/aws-rds.png)
![SSMS Database Records](screenshots/ssms-records.png)