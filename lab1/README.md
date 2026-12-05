# NT548 - Bài tập Thực hành 01: Terraform & CloudFormation trên AWS

Triển khai hạ tầng AWS theo dạng module với **Terraform** và **AWS CloudFormation**, bao gồm:
1. **VPC**: Public Subnet, Private Subnet, Internet Gateway, Default Security Group.
2. **NAT Gateway**: Elastic IP + NAT Gateway đặt trong Public Subnet.
3. **Route Tables**: Public Route Table (qua Internet Gateway) & Private Route Table (qua NAT Gateway).
4. **Security Groups**:
   - Public EC2 SG: chỉ mở SSH (port 22) từ IP cụ thể (`allowed_ssh_cidr` / `AllowedSshCidr`, chặn `0.0.0.0/0`).
   - Private EC2 SG: chỉ nhận kết nối từ Public EC2 SG (port 22 hoặc các port cấu hình thêm).
5. **EC2**: Public EC2 (có Public IP) và Private EC2 (không có Public IP, truy cập qua bastion/Public EC2).

> Xem thêm giải thích từng dòng code tại [REPORT.md](./REPORT.md) và sơ đồ kiến trúc 4 tầng tại [terraform-flow.drawio](./terraform-flow.drawio).

---

## Luồng chạy chi tiết (Execution Flow)

### 1. Luồng phụ thuộc khởi tạo hạ tầng (IaC DAG Flow)
Terraform và CloudFormation tự động sắp xếp thứ tự chạy dựa trên tham chiếu giữa các module (không chạy tuần tự theo thứ tự dòng code):

```mermaid
flowchart LR
    VPC["1. VPC<br/>(VPC, Subnets, IGW, Default SG)"] --> NAT["2a. NAT Gateway<br/>(EIP + NAT GW)"]
    VPC --> SG["2b. Security Groups<br/>(Public SG + Private SG)"]
    VPC --> RT["3. Route Tables"]
    NAT --> RT
    SG --> EC2["4. EC2<br/>(Public EC2 + Private EC2)"]
    RT --> EC2
```

### 2. Luồng truyền dữ liệu Terraform (Behind the Scenes)
1. **Nạp & kiểm tra biến đầu vào:**
   - `terraform.tfvars` (copy từ `terraform.tfvars.example`) được Terraform tự đọc và đối chiếu với khai báo kiểu + `validation` trong `variables.tf` ở Root (chặn `0.0.0.0/0` ở `allowed_ssh_cidr`).
   - Giá trị hợp lệ ghi đè lên `default` và nằm trong **RAM của Root (`var.*`)** (không sửa ngược lại file `.tfvars`). Nếu thiếu `tfvars`, biến có `default` tự lấy mặc định, biến không có `default` sẽ hỏi nhập tay trên terminal.
2. **Nộp biến & nối Output giữa các Module (`main.tf`):**
   - Mỗi module con (`modules/*`) có vùng nhớ `var` **cô lập riêng**. Root `main.tf` sao chép dữ liệu từ RAM Root (`var.*`) hoặc từ `output` của module trước (`module.<tên>.<output>`) nộp vào `modules/<tên>/variables.tf`.
   - Module tạo resource AWS qua Provider $\rightarrow$ xuất ID/IP ra `modules/<tên>/outputs.tf` $\rightarrow$ Root nhận và truyền tiếp cho module sau, cuối cùng tổng hợp ra `outputs.tf` ở Root.
3. **Lưu trạng thái (`terraform.tfstate`):**
   - Sau `terraform apply`, toàn bộ ID/IP thật trên AWS được lưu vào `terraform.tfstate`. Các lần chạy sau sẽ so sánh **Code mới $\leftrightarrow$ State hiện tại** để chỉ sửa đúng phần thay đổi, và khi `terraform destroy` sẽ xóa ngược từ EC2 $\rightarrow$ Route Tables/SG $\rightarrow$ NAT $\rightarrow$ VPC.

### 3. Luồng chạy Test Cases (`terraform test`)
- Tự quét các file `*.tftest.hcl` trong `lab1/terraform/tests/`.
- Dùng `mock_provider "aws" {}` để giả lập AWS offline ở bước `command = plan` (không cần AWS credentials, không tốn phí).
- **Positive test (`assert`)**: Kiểm tra `condition` trả về `true` (ví dụ: Public EC2 có Public IP, Private EC2 không có Public IP).
- **Negative test (`expect_failures`)**: Cố tình truyền input sai (`internet_gateway_id = ""`, `allowed_ssh_cidr = "0.0.0.0/0"`) để kiểm chứng `precondition` và `validation` chặn đúng.

### 4. Luồng chạy & Thành phần CloudFormation (Behind the Scenes)
1. **Đóng gói lên S3 (`aws cloudformation package`):**
   - Dịch vụ CloudFormation chạy trên AWS nên không tự đọc được `./modules/*.yaml` ở máy local. Lệnh `package` sẽ upload 5 file trong `modules/` lên S3 bucket và sinh ra `packaged.yaml` trỏ tới link S3.
2. **Nạp tham số & Kiểm tra (`Parameters` & `parameters.json`):**
   - `parameters.json` cung cấp giá trị thực tế cho khối `Parameters:` trong `main.yaml`.
   - `Type` kiểm tra kiểu dữ liệu (gồm cả AWS-specific types như `AWS::EC2::VPC::Id`, `AWS::SSM::Parameter::Value<AWS::EC2::Image::Id>` tự tra AMI AL2023 mới nhất).
   - `AllowedPattern` + `ConstraintDescription` kiểm tra regex CIDR và chặn `0.0.0.0/0` ở `AllowedSshCidr`.
   - Biến có `Default` (như `ProjectName`) tự lấy mặc định nếu không truyền; biến không có `Default` bắt buộc phải truyền vào (trong `main.yaml`, các ID truyền giữa stack được nối tự động từ `Outputs` của stack trước).
3. **Điều phối Nested Stacks & Hàm nội tại (`main.yaml`):**
   - `main.yaml` dùng `AWS::CloudFormation::Stack` + `DependsOn` để chạy lần lượt: `VpcStack` $\rightarrow$ (`NatGatewayStack`, `SecurityGroupsStack`) $\rightarrow$ `RouteTablesStack` $\rightarrow$ `Ec2Stack`.
   - **`!Ref`**: Lấy giá trị của `Parameter` (vd `!Ref ProjectName`) hoặc ID chính mặc định của `Resource` (vd `!Ref VPC` $\rightarrow$ `vpc-...`).
   - **`!GetAtt`**: Lấy thuộc tính phụ của `Resource` (vd `!GetAtt NatEIP.AllocationId`, `!GetAtt VPC.DefaultSecurityGroup`) hoặc `Outputs` của Nested Stack (`!GetAtt VpcStack.Outputs.PublicSubnetId`).
   - **`!Sub`**: Nối chuỗi biến (vd `!Sub "${ProjectName}-vpc"`).
   - **`Conditions` + `!If` + `AWS::NoValue`**: Trong `ec2.yaml`, `HasKeyName` kiểm tra nếu `KeyName` rỗng `""` thì bỏ qua thuộc tính `KeyName` khi tạo EC2.
4. **Quản lý State trên Cloud:**
   - Khác với Terraform dùng file `terraform.tfstate` ở máy, **AWS CloudFormation tự lưu trạng thái Stack trên Cloud** và tự xóa ngược thứ tự phụ thuộc khi chạy `delete-stack`.

### 5. Luồng mạng thực tế trên AWS (Network Traffic Flow)
- **SSH vào hệ thống:** `Máy cá nhân (allowed_ssh_cidr)` $\rightarrow$ `Internet Gateway` $\rightarrow$ `Public Route Table` $\rightarrow$ `Public Subnet (Public SG mở port 22 cho đúng IP)` $\rightarrow$ `Public EC2` $\rightarrow$ `Private Subnet (Private SG chỉ nhận port 22 từ Public SG)` $\rightarrow$ `Private EC2`.
- **Private EC2 ra Internet:** `Private EC2` $\rightarrow$ `Private Route Table (0.0.0.0/0)` $\rightarrow$ `NAT Gateway (trong Public Subnet)` $\rightarrow$ `Internet Gateway` $\rightarrow$ `Internet`.

---

## 1. Terraform (`lab1/terraform/`)

### Cấu trúc
```text
lab1/terraform/
├── main.tf
├── providers.tf
├── variables.tf
├── outputs.tf
├── terraform.tfvars.example
├── modules/
│   ├── vpc/
│   ├── nat_gateway/
│   ├── route_tables/
│   ├── security_groups/
│   └── ec2/
└── tests/
    ├── vpc.tftest.hcl
    ├── nat_gateway.tftest.hcl
    ├── route_tables.tftest.hcl
    ├── security_groups.tftest.hcl
    └── ec2.tftest.hcl
```

### Cách chạy
```bash
cd lab1/terraform

# 1. Tạo file biến từ mẫu và cập nhật IP của bạn vào allowed_ssh_cidr
cp terraform.tfvars.example terraform.tfvars

# 2. Khởi tạo, kiểm tra và triển khai
terraform init
terraform validate
terraform plan
terraform apply
```

### Chạy Test Cases (Terraform native test với mock provider)
```bash
cd lab1/terraform
terraform test
```

### Dọn dẹp tài nguyên
```bash
terraform destroy
```

---

## 2. CloudFormation (`lab1/cloudformation/`)

### Cấu trúc
```text
lab1/cloudformation/
├── main.yaml
├── parameters.json
├── modules/
│   ├── vpc.yaml
│   ├── nat-gateway.yaml
│   ├── route-tables.yaml
│   ├── security-groups.yaml
│   └── ec2.yaml
└── tests/
    └── test.sh
```

### Cách chạy
Nested stacks yêu cầu đóng gói template lên S3 trước khi deploy:

```bash
cd lab1/cloudformation

# 1. Đóng gói nested templates lên S3 bucket của bạn
aws cloudformation package \
  --template-file main.yaml \
  --s3-bucket <your-s3-bucket> \
  --output-template-file packaged.yaml

# 2. Triển khai stack (cập nhật AllowedSshCidr trong parameters.json trước)
aws cloudformation deploy \
  --template-file packaged.yaml \
  --stack-name nt548-lab1 \
  --parameter-overrides file://parameters.json \
  --region ap-southeast-1
```

### Chạy Test Cases
```bash
cd lab1/cloudformation
chmod +x tests/test.sh
./tests/test.sh
```

### Dọn dẹp tài nguyên
```bash
aws cloudformation delete-stack --stack-name nt548-lab1 --region ap-southeast-1
```
