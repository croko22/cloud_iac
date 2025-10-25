import pulumi
import pulumi_aws as aws
import config       
import networking   
import compute      


NAME_PREFIX = "lab-autoscaling"


ami = aws.ec2.get_ami(
    most_recent=True,
    owners=config.ami_owners,
    filters=config.ami_filters,
)


vpc_stack = networking.VpcSetup(name_prefix=NAME_PREFIX)



compute_stack = compute.AutoscalingSetup(
    name_prefix=NAME_PREFIX,
    vpc_setup=vpc_stack,
    ami_id=ami.id
)


pulumi.export("alb_dns", compute_stack.alb_dns)