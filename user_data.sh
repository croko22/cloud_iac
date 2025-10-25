#!/bin/bash
sudo yum update -y
sudo amazon-extras install -y nginx1
sudo systemctl start nginx
sudo systemctl enable nginx
sudo amazon-linux-extras install epel -y
sudo yum install -y stress