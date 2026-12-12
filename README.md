# Serverless AWS Personal Knowledge Hub

A serverless, cloud-hosted personal knowledge hub for organizing technical notes, tracking learning goals, and accessing curated AWS study resources.

## Project Overview

The **Serverless AWS Personal Knowledge Hub** is a cloud-native web application designed to provide a centralized space for managing technical knowledge and documenting continuous learning.

The application will allow users to store and retrieve technical notes, organize learning resources, and track their progress toward technical goals.

The project uses AWS managed services to build a scalable, secure, and serverless architecture, with Terraform for Infrastructure as Code (IaC) and GitHub Actions for CI/CD automation.

Beyond building a functional application, this project demonstrates practical cloud engineering concepts, including serverless architecture, API integration, cloud storage, infrastructure automation, and deployment pipelines.

## Architecture

The application will use two separate request flows:

### 1. Static Content Delivery

**Browser → CloudFront → S3**

- **Amazon S3:** Stores the frontend application and static assets.
- **Amazon CloudFront:** Distributes static content globally through a CDN.
- **Browser:** Accesses the application through the CloudFront distribution.

### 2. Dynamic Data Processing

**Browser → API Gateway → Lambda → DynamoDB**

- **Amazon API Gateway:** Exposes HTTPS endpoints for application requests.
- **AWS Lambda:** Processes requests and executes application logic.
- **Amazon DynamoDB:** Stores technical notes, learning goals, and other application data.

The two flows serve different purposes. CloudFront retrieves static frontend content from S3, while dynamic application requests are sent separately through API Gateway to Lambda.

**Important architectural distinction:** S3 does not call API Gateway. The browser communicates with the relevant service depending on the type of request.

## AWS Services and Technologies

| Technology | Purpose |
|---|---|
| Amazon S3 | Frontend hosting and static asset storage |
| Amazon CloudFront | Content delivery and distribution |
| Amazon DynamoDB | NoSQL database for application data |
| AWS Lambda | Serverless application logic |
| Amazon API Gateway | API endpoints and request routing |
| Terraform | Infrastructure as Code |
| GitHub Actions | CI/CD automation |
| Python | Backend development |
| HTML, CSS, JavaScript | Frontend development |

## Planned Features

- **Technical Notes:** Create, store, organize, and retrieve technical notes.
- **Learning Goals:** Track learning objectives and progress.
- **AWS Study Resources:** Maintain a curated collection of AWS learning materials.
- **Serverless Backend:** Process application requests without managing traditional servers.
- **Cloud-hosted Frontend:** Deliver the application through CloudFront.
- **Automated Deployment:** Use GitHub Actions to automate infrastructure and application deployment workflows.

## Security Considerations

Security will be incorporated into the architecture from the beginning.

Planned security practices include:

- Restricting access to S3 resources.
- Using Origin Access Control (OAC) to allow CloudFront to access the private S3 bucket.
- Applying least-privilege IAM permissions.
- Keeping application secrets and credentials out of source code.
- Using HTTPS for application communication.
- Managing AWS infrastructure through Terraform.
- Avoiding unnecessary public access to cloud resources.

## Infrastructure as Code

Terraform will be used to provision and manage the AWS infrastructure.

The goal is to make the infrastructure reproducible, maintainable, and version-controlled rather than relying on manual configuration through the AWS Management Console.

## CI/CD

GitHub Actions will be used to automate the deployment process.

The planned pipeline will support:

1. Source code changes pushed to GitHub.
2. Automated validation and testing.
3. Terraform formatting and validation.
4. Infrastructure deployment through an approved workflow.
5. Frontend deployment to Amazon S3.
6. CloudFront cache invalidation when necessary.

## Project Structure

The repository will gradually evolve toward the following structure:

```text
serverless-personal-knowledge-hub/
│
├── frontend/
│   ├── index.html
│   ├── css/
│   ├── js/
│   └── assets/
│
├── backend/
│   ├── functions/
│   └── tests/
│
├── infrastructure/
│   ├── main.tf
│   ├── variables.tf
│   ├── outputs.tf
│   ├── providers.tf
│   └── modules/
│
├── .github/
│   └── workflows/
│
├── docs/
│   └── architecture/
│
├── .gitignore
└── README.md
```

## Project Roadmap

- [ ] Design the application architecture.
- [ ] Create the GitHub repository and project structure.
- [ ] Build the frontend interface.
- [ ] Configure S3 and CloudFront using Terraform.
- [ ] Develop Lambda functions using Python.
- [ ] Create API Gateway endpoints.
- [ ] Configure DynamoDB tables.
- [ ] Integrate the frontend with the backend API.
- [ ] Implement security and IAM permissions.
- [ ] Configure GitHub Actions for CI/CD.
- [ ] Test the application and deployment workflow.
- [ ] Document the final architecture and implementation.

## Learning Objectives

This project provides an opportunity to gain practical experience with:

- AWS serverless architecture.
- Infrastructure as Code using Terraform.
- REST API development and integration.
- NoSQL database design.
- IAM and cloud security.
- CI/CD automation.
- AWS resource management and troubleshooting.

## Project Status

**Status: In Progress**

The Terraform-managed DynamoDB table and initial Python Lambda API code are in place. The handler supports CRUD operations for notes, learning goals, and resources, and has local unit tests. Lambda and API Gateway have not yet been provisioned through Terraform, and the frontend is not yet implemented.

The API is not deployed. It does not yet include authentication; do not expose it publicly until access control is added and tested.

### Run the backend tests

From the repository root:

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements-dev.txt
python3 -m pytest -q
```

### Planned API routes

| Method | Route | Purpose |
|---|---|---|
| GET | `/health` | Health check |
| GET, POST | `/notes` | List or create notes |
| GET, PUT, DELETE | `/notes/{id}` | Read, update, or delete a note |
| GET, POST | `/goals` | List or create learning goals |
| GET, PUT, DELETE | `/goals/{id}` | Read, update, or delete a goal |
| GET, POST | `/resources` | List or create study resources |
| GET, PUT, DELETE | `/resources/{id}` | Read, update, or delete a resource |

These are handler routes; they will become callable over HTTPS after API Gateway is configured and deployed.

More implementation details, architecture diagrams, screenshots, and technical documentation will be added as the project progresses.

---

**Built to learn, experiment, and grow through practical cloud engineering.**
