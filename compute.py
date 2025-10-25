import pulumi
import pulumi_aws as aws
import base64
import config  # Importamos nuestra propia configuración

class AutoscalingSetup:
    """
    Crea el ALB, Launch Template y Auto Scaling Group.
    """
    def __init__(self, name_prefix: str, vpc_setup, ami_id):
        
        # 1. Leer el script de user_data desde el archivo
        with open("user_data.sh", "r") as f:
            user_data_script = f.read()
            
        # 2. Crear la Launch Template
        self.launch_template = aws.ec2.LaunchTemplate(f"{name_prefix}-lt",
            image_id=ami_id,
            instance_type=config.instance_type,
            key_name=config.key_name,
            # Codificamos el script leído del archivo
            user_data=base64.b64encode(user_data_script.encode("utf-8")).decode("ascii"),
            vpc_security_group_ids=[vpc_setup.security_group.id],
            iam_instance_profile=aws.ec2.LaunchTemplateIamInstanceProfileArgs(
                name=config.iam_profile_name
            ),
        )

        # 3. Crear el Load Balancer (ALB)
        self.alb = aws.lb.LoadBalancer(f"{name_prefix}-alb",
            internal=False,
            load_balancer_type="application",
            security_groups=[vpc_setup.security_group.id],
            subnets=vpc_setup.subnet_ids,
        )

        self.target_group = aws.lb.TargetGroup(f"{name_prefix}-tg",
            port=80,
            protocol="HTTP",
            vpc_id=vpc_setup.security_group.vpc_id,
            target_type="instance",
        )

        self.listener = aws.lb.Listener(f"{name_prefix}-listener",
            load_balancer_arn=self.alb.arn,
            port=80,
            default_actions=[aws.lb.ListenerDefaultActionArgs(
                type="forward",
                target_group_arn=self.target_group.arn,
            )],
        )

        # 4. Crear el Auto Scaling Group (ASG)
        self.asg = aws.autoscaling.Group(f"{name_prefix}-asg",
            vpc_zone_identifiers=vpc_setup.subnet_ids,
            min_size=config.asg_min_size,
            max_size=config.asg_max_size,
            desired_capacity=config.asg_min_size,
            target_group_arns=[self.target_group.arn],
            launch_template=aws.autoscaling.GroupLaunchTemplateArgs(
                id=self.launch_template.id,
                version="$Latest",
            ),
            health_check_type="ELB",
            health_check_grace_period=300,
        )

        # 5. Crear la Política de Escalado
        self.scaling_policy = aws.autoscaling.Policy(f"{name_prefix}-scaling-policy",
            autoscaling_group_name=self.asg.name,
            policy_type="TargetTrackingScaling",
            estimated_instance_warmup=300,
            target_tracking_configuration=aws.autoscaling.PolicyTargetTrackingConfigurationArgs(
                predefined_metric_specification=aws.autoscaling.PolicyTargetTrackingConfigurationPredefinedMetricSpecificationArgs(
                    predefined_metric_type="ASGAverageCPUUtilization",
                ),
                target_value=config.cpu_target_percent,
            ),
        )

        # 6. Guardamos el DNS del ALB para exportarlo
        self.alb_dns = self.alb.dns_name