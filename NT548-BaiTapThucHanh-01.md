# BÀI TẬP THỰC HÀNH 01: Dùng Terraform và CloudFormation để quản lý và triển khai hạ tầng AWS

- **Trường:** Trường Đại học Công nghệ Thông tin
- **Khoa:** Khoa Mạng máy tính và Truyền thông
- **Môn học:** Công nghệ DevOps và Ứng dụng
- **Mã MH:** NT548
- **Giảng viên hướng dẫn:** ThS. Lê Anh Tuấn

---

## A. YÊU CẦU THỰC HÀNH

Dùng Terraform và CloudFormation để quản lý và triển khai tự động hạ tầng AWS.

### 1. Các dịch vụ cần triển khai

- **VPC:** Tạo một VPC chứa các thành phần sau **(3 điểm)**:
  - **Subnets:** Bao gồm cả Public Subnet (kết nối với Internet Gateway) và Private Subnet (sử dụng NAT Gateway để kết nối ra ngoài).
  - **Internet Gateway:** Kết nối với Public Subnet để cho phép các tài nguyên bên trong có thể truy cập Internet.
  - **Default Security Group:** Tạo Security Group mặc định cho VPC.
- **Route Tables:** Tạo Route Tables cho Public và Private Subnet **(2 điểm)**:
  - **Public Route Table:** Định tuyến lưu lượng Internet thông qua Internet Gateway.
  - **Private Route Table:** Định tuyến lưu lượng Internet thông qua NAT Gateway.
- **NAT Gateway:** Cho phép các tài nguyên trong Private Subnet có thể kết nối Internet mà vẫn bảo đảm tính bảo mật **(1 điểm)**.
- **EC2:** Tạo các instance trong Public và Private Subnet, đảm bảo Public instance có thể truy cập từ Internet, còn Private instance chỉ có thể truy cập từ Public instance thông qua SSH hoặc các phương thức bảo mật khác **(2 điểm)**.
- **Security Groups:** Tạo các Security Groups để kiểm soát lưu lượng vào/ra của EC2 instances **(2 điểm)**:
  - **Public EC2 Security Group:** Chỉ cho phép kết nối SSH (port 22) từ một IP cụ thể (hoặc IP của người dùng).
  - **Private EC2 Security Group:** Cho phép kết nối từ Public EC2 instance thông qua port cần thiết (SSH hoặc các port khác nếu có nhu cầu).

### 2. Yêu cầu

- Các dịch vụ phải được viết dưới dạng module.
- Phải đảm bảo an toàn bảo mật cho EC2 (thiết lập Security Groups).
- **Kết quả:**
  - Báo cáo Word (theo mẫu đi kèm ở dưới).
  - Link GitHub (source code và file README hướng dẫn cách chạy mã nguồn).

### 3. Lưu ý

- Sinh viên cần thường xuyên cập nhật mã nguồn lên GitHub.
- Phải có các test cases để kiểm tra từng dịch vụ được triển khai thành công.

---

## MẪU BÁO CÁO THỰC HÀNH 01

**Đề tài:** Dùng Terraform và CloudFormation để quản lý và triển khai hạ tầng AWS  
**Môn học:** Công nghệ DevOps và ứng dụng  
**Lớp:** `<Mã lớp>`

### THÀNH VIÊN THỰC HIỆN (Nhóm XX)

| STT | Họ và tên | MSSV | Điểm tự đánh giá |
| --- | --- | --- | --- |
| 1 | Nguyễn Văn A | | |
| 2 | | | |
| 3 | | | |

### ĐÁNH GIÁ KHÁC

- Tổng thời gian thực hiện:
- Phân chia công việc:
- Ý kiến (nếu có):
  - Khó khăn:
  - Đề xuất, kiến nghị:

> Phần bên dưới của báo cáo này là báo cáo chi tiết của nhóm thực hiện.

## B. BÁO CÁO CHI TIẾT

1. Câu 1
   1.1. Mục 1.1
2. Câu 2
   2.1. Mục 2.1
3. Câu 3
   3.1. Mục 3.1
