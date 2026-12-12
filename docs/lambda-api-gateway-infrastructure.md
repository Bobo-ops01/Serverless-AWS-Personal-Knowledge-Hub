# AWS Lambda and API Gateway Infrastructure

This document describes the planned serverless backend for the Serverless AWS Personal Knowledge Hub. It is a focused implementation plan for the Lambda, API Gateway, DynamoDB, IAM, and CloudWatch components; the repository's root `README.md` remains the overview for the whole application.

## Project Overview

The backend will use Terraform to provision AWS infrastructure for the existing Python Lambda handler, connect it to the knowledge hub's DynamoDB table, and expose it through an HTTPS API Gateway endpoint.

The goal is to build a repeatable, secure serverless backend without provisioning or managing traditional servers.

## Architecture

**Client → API Gateway → AWS Lambda → Amazon DynamoDB**

| AWS service | Responsibility |
|---|---|
| AWS Lambda | Runs Python application logic. |
| Amazon API Gateway | Exposes HTTPS endpoints and invokes Lambda. |
| Amazon DynamoDB | Stores and retrieves application data. |
| AWS IAM | Grants Lambda only the permissions it needs. |
| Amazon CloudWatch | Receives Lambda execution logs and monitoring data. |
| Terraform | Provisions and manages the infrastructure. |

## Request Flow

1. A client sends an HTTP request to API Gateway.
2. API Gateway invokes the configured Lambda function.
3. Lambda runs the Python handler and, once implemented, uses the AWS SDK for Python (Boto3) to access DynamoDB.
4. DynamoDB processes the operation and returns data to Lambda.
5. Lambda returns an HTTP response through API Gateway to the client.

## Infrastructure Components

### AWS Lambda

Terraform will package the Python handler and configure the Lambda function's name, runtime, handler, execution role, deployment artifact, and any required environment variables.

### IAM permissions

The Lambda execution role will follow least privilege. It will have the CloudWatch logging permissions it needs and only the DynamoDB actions required for the application on the designated table.

### Amazon DynamoDB

The existing Terraform-managed DynamoDB table is the backend's data store. The Lambda function will access it through Boto3 and its execution role; AWS credentials should not be embedded in the code.

### Amazon API Gateway

API Gateway will provide the HTTPS interface and route requests to Lambda. The API endpoint URL will be documented after deployment.

## Technologies

- AWS Lambda
- Amazon API Gateway
- Amazon DynamoDB
- AWS IAM
- Amazon CloudWatch
- Terraform
- Python
- Boto3
- Git and GitHub

## Repository Layout

The following reflects the repository's current layout and the planned Terraform addition:

```text
Serverless-AWS-Personal-Knowledge-Hub/
├── lambda/
│   └── app.py              # CRUD handler for notes, goals, and resources
├── tests/
│   └── test_app.py
├── requirements-dev.txt
├── terraform/
│   ├── dynamodb.tf
│   ├── providers.tf
│   ├── variables.tf
│   └── lambda.tf       # planned
├── backend/
├── frontend/
├── .gitignore
└── README.md
```

The layout may evolve as the implementation grows. Terraform state, `.terraform/`, virtual environments, generated deployment archives, and credentials must remain out of Git.

## Prerequisites

- An AWS account and AWS CLI configured with appropriate permissions.
- Terraform installed.
- Python installed for local development and testing.
- The existing Lambda handler in `lambda/app.py`.

## Implementation and Deployment Plan

1. Add and test the Lambda application logic.
2. Add Terraform for the Lambda execution role, scoped permissions, log group, and function package.
3. Run `terraform fmt`, `terraform validate`, and `terraform plan` from `terraform/`; review the plan before applying.
4. Add API Gateway integration and Lambda invoke permissions.
5. Apply the reviewed plan, test the deployed HTTPS endpoint, and document its URL and supported operations.

The handler now implements health-check and CRUD routes for notes, goals, and resources, with local unit tests. The handler uses the existing DynamoDB table's `PK`/`SK` key schema. Lambda, its IAM role, API Gateway, and deployment wiring are still planned and are not yet provisioned. The API has no authentication yet and must not be exposed publicly until access control is implemented. Do not apply Terraform until the plan has been reviewed.
