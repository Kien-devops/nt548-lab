# NT548 Lab 2: Terraform + GitHub Actions, CloudFormation + CodePipeline, Microservices + Jenkins

Thư mục `lab2/` chứa mã nguồn cho cả 3 phần của bài tập thực hành 02 môn Công nghệ DevOps và Ứng dụng (NT548).

## Cấu trúc thư mục

```text
.github/workflows/
└── lab2-terraform.yml

lab2/
├── README.md
├── terraform/
│   ├── backend.tf
│   ├── .checkov.yml
│   ├── bootstrap/github-oidc-role.yaml
│   ├── main.tf, providers.tf, variables.tf, outputs.tf
│   ├── modules/ (vpc, nat_gateway, route_tables, security_groups, ec2)
│   └── tests/
├── cloudformation/
│   ├── main.yaml
│   ├── parameters.json
│   ├── .taskcat.yml
│   ├── buildspec.yml
│   ├── pipeline.yaml
│   ├── modules/ (vpc, nat-gateway, route-tables, security-groups, ec2)
│   └── tests/test.sh
├── microservices/
│   ├── catalog-service/
│   ├── order-service/
│   ├── gateway-service/
│   ├── docker-compose.yml
│   ├── sonar-project.properties
│   └── k8s/
└── jenkins/
    ├── Dockerfile.jenkins
    ├── docker-compose.yml
    └── Jenkinsfile
```

---

## Phần 1: Terraform, Checkov và GitHub Actions

### 1. Kiểm tra cục bộ

```bash
cd lab2/terraform
terraform fmt -check -recursive
terraform init -backend=false
terraform validate
terraform test
```

Chạy Checkov (nếu đã cài `checkov`):

```bash
checkov -d . --config-file .checkov.yml
```

### 2. Cấu hình GitHub Actions OIDC

Triển khai stack tạo IAM Role `nt548-lab2-github-actions-role` tại region `ap-southeast-1`:

```bash
aws cloudformation deploy \
  --template-file lab2/terraform/bootstrap/github-oidc-role.yaml \
  --stack-name nt548-lab2-github-oidc \
  --capabilities CAPABILITY_NAMED_IAM \
  --region ap-southeast-1
```

Lấy `RoleArn` từ output của stack và lưu vào GitHub Repository Variables với tên `AWS_GITHUB_ROLE_ARN`.

### 3. Chạy workflow

- Push lên nhánh `main` hoặc mở Pull Request: tự động chạy `terraform fmt`, `terraform validate`, `terraform test`, `checkov` và `terraform plan`.
- Chạy `workflow_dispatch` trên tab Actions của GitHub với input `action = apply` hoặc `destroy`, nhập `allowed_ssh_cidr` dạng `<YOUR_IP>/32`.

---

## Phần 2: CloudFormation, cfn-lint, Taskcat và AWS CodePipeline

### 1. Kiểm tra template cục bộ

```bash
cd lab2/cloudformation
chmod +x tests/test.sh
./tests/test.sh
```

### 2. Triển khai CodePipeline

```bash
aws cloudformation deploy \
  --template-file lab2/cloudformation/pipeline.yaml \
  --stack-name nt548-lab2-cfn-pipeline \
  --capabilities CAPABILITY_NAMED_IAM \
  --region ap-southeast-1 \
  --parameter-overrides \
    SourceType=CodeCommit \
    AllowedSshCidr=<YOUR_IP>/32
```

Ghi chú: Nếu tài khoản AWS không cho phép tạo repository CodeCommit mới, đổi `SourceType=GitHub` và truyền `GitHubConnectionArn` hợp lệ.

### 3. Dọn dẹp sau khi kiểm thử

```bash
aws cloudformation delete-stack --stack-name nt548-lab2-infra --region ap-southeast-1
aws cloudformation delete-stack --stack-name nt548-lab2-cfn-pipeline --region ap-southeast-1
```

---

## Phần 3: Microservices trên Docker, Kubernetes với Jenkins, SonarQube và Trivy

### 1. Chạy unit tests cục bộ

```bash
cd lab2/microservices
uv run --with fastapi --with httpx --with pytest --with pytest-cov pytest catalog-service/tests
uv run --with fastapi --with httpx --with pytest --with pytest-cov pytest order-service/tests
uv run --with fastapi --with httpx --with pytest --with pytest-cov pytest gateway-service/tests
```

### 2. Khởi chạy Jenkins và SonarQube

```bash
cd lab2/jenkins
cp .env.example .env
# Cập nhật SONAR_DB_PASSWORD trong .env trước khi chạy
docker compose up -d --build
```

- Jenkins chạy tại `http://localhost:8080`.
- SonarQube chạy tại `http://localhost:9000` (tạo token và lưu vào Jenkins Credentials với ID `sonarqube-token`).

### 3. Triển khai Microservices lên Kubernetes

```bash
cd lab2/microservices
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/configmap.yaml
kubectl apply -f k8s/catalog-deployment.yaml
kubectl apply -f k8s/order-deployment.yaml
kubectl apply -f k8s/gateway-deployment.yaml
kubectl -n nt548-lab2 get pods,svc
```
