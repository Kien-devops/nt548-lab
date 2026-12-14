# NT548 - Bài tập Thực hành 03: Giám sát Microservices trên Kubernetes

Thư mục `lab3/` triển khai hệ thống giám sát cho ứng dụng microservices trên Kubernetes (`k3s` + Cilium CNI) dùng Prometheus, Grafana, Alertmanager và `cert-manager`.

## Cấu trúc thư mục

```text
lab3/
├── README.md
├── infra/
│   └── ec2-k8s.yaml
├── microservices/
│   ├── catalog-service/
│   ├── order-service/
│   ├── gateway-service/
│   └── k8s/
├── monitoring/
│   ├── cilium-values.yaml
│   ├── values.yaml
│   ├── servicemonitor-app.yaml
│   ├── prometheus-rules.yaml
│   ├── alertmanager-config.yaml
│   └── alertmanager-secret.yaml.example
├── ingress/
│   ├── cluster-issuer.yaml
│   └── monitoring-ingress.yaml
└── dashboards/
    ├── k8s-namespace-dashboard.json
    ├── app-microservices-dashboard.json
    └── dashboards-configmap.yaml
```

---

## 1. Chuẩn bị môi trường Kubernetes và Cilium trên EC2

Triển khai stack tạo 1 EC2 `t3.xlarge` (`k3s` tắt Flannel/Traefik, cài sẵn Docker, Helm, Cilium CLI):

```bash
aws ec2 create-key-pair --key-name nt548-lab3-key --region ap-southeast-1 --query 'KeyMaterial' --output text > /tmp/nt548-lab3-key.pem
chmod 400 /tmp/nt548-lab3-key.pem

aws cloudformation deploy \
  --template-file lab3/infra/ec2-k8s.yaml \
  --stack-name nt548-lab3-k8s \
  --region ap-southeast-1 \
  --parameter-overrides AllowedCidr=<YOUR_IP>/32 KeyName=nt548-lab3-key
```

SSH vào EC2, cài Cilium CNI và Cilium Ingress Controller:

```bash
helm repo add cilium https://helm.cilium.io/
helm install cilium cilium/cilium --version 1.16.5 -n kube-system -f lab3/monitoring/cilium-values.yaml
cilium status --wait
```

---

## 2. Triển khai kube-prometheus-stack (Câu 1)

Tạo namespace `monitoring`, Secret cho Grafana admin, và cài `kube-prometheus-stack` phiên bản `69.8.2`:

```bash
kubectl create namespace monitoring
kubectl -n monitoring create secret generic grafana-admin-secret \
  --from-literal=admin-user=admin \
  --from-literal=admin-password='<GRAFANA_PASSWORD>'

helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm repo update
helm install kube-prometheus-stack prometheus-community/kube-prometheus-stack \
  --version 69.8.2 \
  -n monitoring \
  -f lab3/monitoring/values.yaml
```

---

## 3. Cài cert-manager và Ingress TLS qua Cilium (Câu 2)

```bash
helm repo add jetstack https://charts.jetstack.io
helm install cert-manager jetstack/cert-manager \
  --namespace cert-manager \
  --create-namespace \
  --version v1.16.3 \
  --set crds.enabled=true

kubectl apply -f lab3/ingress/cluster-issuer.yaml
sed "s/REPLACE_WITH_EC2_IP/<EC2_PUBLIC_IP>/g" lab3/ingress/monitoring-ingress.yaml | kubectl apply -f -
```

Truy cập qua HTTPS:
- `https://prometheus.<EC2_PUBLIC_IP>.nip.io`
- `https://alertmanager.<EC2_PUBLIC_IP>.nip.io`
- `https://grafana.<EC2_PUBLIC_IP>.nip.io`

---

## 4. Triển khai Microservices và ServiceMonitor (Câu 3)

Build 3 Docker images trên EC2 và triển khai vào namespace `nt548-app`:

```bash
cd lab3/microservices
docker build -t nt548-lab3/catalog-service:1.0.0 ./catalog-service
docker build -t nt548-lab3/order-service:1.0.0 ./order-service
docker build -t nt548-lab3/gateway-service:1.0.0 ./gateway-service

kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/configmap.yaml
kubectl apply -f k8s/catalog-deployment.yaml
kubectl apply -f k8s/order-deployment.yaml
kubectl apply -f k8s/gateway-deployment.yaml
kubectl apply -f ../monitoring/servicemonitor-app.yaml
```

Kiểm tra mục **Targets** trên giao diện Prometheus, các endpoint của `nt548-microservices-monitor` phải ở trạng thái `UP`.

---

## 5. PrometheusRule, Alertmanager Slack/Email và Dashboards (Câu 4 & Câu 5)

Nạp Secret chứa Slack Webhook URL và SMTP password, sau đó áp dụng `PrometheusRule`, `AlertmanagerConfig` và ConfigMap chứa 2 dashboard JSON:

```bash
kubectl -n monitoring create secret generic alertmanager-nt548-secret \
  --from-literal=slack-webhook-url='<SLACK_WEBHOOK_URL>' \
  --from-literal=smtp-password='<SMTP_APP_PASSWORD>'

kubectl apply -f lab3/monitoring/prometheus-rules.yaml
kubectl apply -f lab3/monitoring/alertmanager-config.yaml
kubectl apply -f lab3/dashboards/dashboards-configmap.yaml
```

### Kiểm thử kích hoạt cảnh báo (Firing)

- Scale `gateway-service` về `0` để kích hoạt `Nt548AppDown`, hoặc gửi nhiều request tới `/simulate-error` để kích hoạt `Nt548AppHighErrorRate`:

```bash
kubectl -n nt548-app scale deployment/gateway-service --replicas=0
```

---

## 6. Dọn dẹp tài nguyên AWS

```bash
aws cloudformation delete-stack --stack-name nt548-lab3-k8s --region ap-southeast-1
aws ec2 delete-key-pair --key-name nt548-lab3-key --region ap-southeast-1
```
