import pulumi
import pulumi_aws as aws

class VpcSetup:
    """
    Una clase para manejar la configuración de red.
    Obtiene la VPC por defecto, subredes y crea nuestro Security Group.
    """
    def __init__(self, name_prefix: str):
        
        # 1. Obtener VPC y Subredes por defecto
        default_vpc = aws.ec2.get_vpc(default=True)
        default_subnets = aws.ec2.get_subnets(
            filters=[aws.ec2.GetSubnetsFilterArgs(
                name="vpc-id",
                values=[default_vpc.id],
            )]
        )
        
        # 2. Crear el Security Group
        self.security_group = aws.ec2.SecurityGroup(f"{name_prefix}-sg",
            vpc_id=default_vpc.id,
            description="Permite trafico web y SSH",
            ingress=[
                aws.ec2.SecurityGroupIngressArgs(
                    protocol="tcp",
                    from_port=80,
                    to_port=80,
                    cidr_blocks=["0.0.0.0/0"],
                ),
                aws.ec2.SecurityGroupIngressArgs(
                    protocol="tcp",
                    from_port=22,
                    to_port=22,
                    cidr_blocks=["0.0.0.0/0"],
                ),
            ],
            egress=[
                aws.ec2.SecurityGroupEgressArgs(
                    protocol="-1",
                    from_port=0,
                    to_port=0,
                    cidr_blocks=["0.0.0.0/0"],
                ),
            ]
        )
        
        # 3. Guardamos los IDs de las subredes para usarlos después
        self.subnet_ids = default_subnets.ids