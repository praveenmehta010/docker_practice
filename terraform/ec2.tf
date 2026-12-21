# EC2 configuration
resource "aws_instance" "jenkins_server" {
  ami                    = "ami-07a348a62693d5f3f"
  instance_type          = var.instance_type
  subnet_id              = var.subnet_id
  vpc_security_group_ids = [aws_security_group.jenkins_sg.id]
  key_name               = var.key_name

  iam_instance_profile = aws_iam_instance_profile.jenkins_profile.name

  associate_public_ip_address = true

  root_block_device {
    volume_size           = 20
    volume_type           = "gp3"
    encrypted             = true
    delete_on_termination = true
  }

  metadata_options {
    http_tokens = "required"
  }

  tags = {
    Name    = "jenkins-server"
    Project = "devOps_practice"
    Role    = "Jenkins-Controller"
  }
}
