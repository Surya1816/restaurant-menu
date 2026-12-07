# 1. Provider: Connects Terraform to AWS in your region
provider "aws" {
  region = "ap-south-1" # Change to us-east-1 if you used that in aws configure
}

# 2. Data Source: Automatically looks up the latest official Ubuntu 24.04 AMI
data "aws_ami" "ubuntu" {
  most_recent = true
  owners      = ["099720109477"] # Canonical (Ubuntu's official AWS account ID)

  filter {
    name   = "name"
    values = ["ubuntu/images/hvm-ssd-gp3/ubuntu-noble-24.04-amd64-server-*"]
  }
}

# 3. Resource (Security Group): Opens the 3 ports we need on the firewall
resource "aws_security_group" "jenkins_docker_sg" {
  name        = "jenkins-docker-sg"
  description = "Allow SSH (22), Jenkins (8080), and Restaurant Website (8081)"

  ingress {
    description = "SSH Access"
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  ingress {
    description = "Jenkins Web UI"
    from_port   = 8080
    to_port     = 8080
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  ingress {
    description = "Restaurant Menu Website"
    from_port   = 8081
    to_port     = 8081
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

# 4. Resource (EC2 Instance): Creates the Ubuntu virtual server
resource "aws_instance" "app_server" {
  ami                    = data.aws_ami.ubuntu.id
  instance_type          = "t3.small" # 2GB RAM so Jenkins + Docker run without freezing
  key_name               = "restaurant-key"
  vpc_security_group_ids = [aws_security_group.jenkins_docker_sg.id]

  root_block_device {
    volume_size = 20 # 20 GB disk space
    volume_type = "gp3"
  }

  tags = {
    Name = "jenkins-docker-server"
  }
}

# 5. Outputs: Prints the server IP and links in your terminal once created
output "ec2_public_ip" {
  value = aws_instance.app_server.public_ip
}

output "jenkins_url" {
  value = "http://${aws_instance.app_server.public_ip}:8080"
}

output "website_url" {
  value = "http://${aws_instance.app_server.public_ip}:8081"
}
