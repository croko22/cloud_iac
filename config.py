import pulumi
import pulumi_aws as aws

# Cargamos la configuración del proyecto
__config = pulumi.Config()

# Leemos los valores del Pulumi.dev.yaml
instance_type = __config.require("instance_type")
key_name = __config.require("key_name")
iam_profile_name = __config.require("iam_profile_name")
asg_min_size = __config.require_int("asg_min_size")
asg_max_size = __config.require_int("asg_max_size")
cpu_target_percent = __config.require_float("cpu_target_percent")

# También podemos definir valores fijos aquí
ami_owners = ["amazon"]
ami_filters = [aws.ec2.GetAmiFilterArgs(
    name="name",
    values=["amzn2-ami-hvm-*-x86_64-gp2"],
)]