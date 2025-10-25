# IaC Pulumi & Python

Un proyecto de Pulumi para desplegar una arquitectura de autoescalado elástica en AWS usando Python.

## Descripción General

Este proyecto despliega una infraestructura de AWS completa para demostrar el autoescalado basado en la utilización de CPU. A diferencia de una plantilla mínima, este proyecto crea un grupo de servidores web detrás de un balanceador de carga que ajusta dinámicamente su capacidad según la demanda.

Aprovisiona los siguientes recursos:

  * Un **Application Load Balancer (ALB)** para distribuir el tráfico.
  * Un **Auto Scaling Group (ASG)** para gestionar las instancias EC2.
  * Una **Launch Template** para definir la configuración de cada instancia.
  * Una **Política de Escalado** para añadir/quitar instancias basada en un 50% de uso de CPU.
  * Un **Security Group** para permitir el tráfico web (HTTP) y de administración (SSH).

Este proyecto está preconfigurado para ejecutarse en el entorno **AWS Academy Sandbox**, utilizando recursos predefinidos como el par de claves `vockey` y el perfil IAM `LabInstanceProfile`.

## Prerrequisitos

  * Acceso a un entorno **AWS Academy Sandbox** (o una cuenta de AWS estándar, pero requerirá modificar la configuración).
  * Credenciales de AWS configuradas en tu entorno (a través de variables de entorno).
  * Python 3.7 o superior instalado.
  * Pulumi CLI instalado e iniciado (`pulumi login`).

## Cómo Empezar

1.  **Clonar o crear los archivos del proyecto**
    Asegúrate de tener la estructura de archivos modular (`__main__.py`, `compute.py`, `networking.py`, `config.py`, `user_data.sh`).

2.  **Configurar el Entorno de Python**
    Se recomienda crear un entorno virtual:

    ```bash
    python -m venv venv
    source venv/bin/activate  # En Windows: venv\Scripts\activate
    ```

3.  **Instalar Dependencias**

    ```bash
    pip install -r requirements.txt
    ```

4.  **Configurar las Credenciales del Sandbox**
    Exporta las credenciales temporales proporcionadas por el laboratorio:

    ```bash
    export AWS_ACCESS_KEY_ID="TU_ACCESS_KEY"
    export AWS_SECRET_ACCESS_KEY="TU_SECRET_KEY"
    export AWS_REGION="us-east-1"
    ```

5.  **Previsualizar los Cambios**
    Revisa la infraestructura que se creará:

    ```bash
    pulumi preview
    ```

6.  **Desplegar la Infraestructura**
    Confirma y despliega los recursos:

    ```bash
    pulumi up
    ```

    (Espera unos minutos, ya que el ALB puede tardar en aprovisionarse).

7.  **Probar el Autoescalado**
    a. Obtén la URL de tu balanceador de carga:

    ```bash
    pulumi stack output alb_dns
    ```

    (Pégala en un navegador para ver la página de Nginx).

    b. Conéctate a tu instancia inicial vía SSH:

      * Obtén la IP pública de la instancia desde la consola de EC2.
      * Usa la llave `.pem` descargada del laboratorio (`labsuser.pem`).

    <!-- end list -->

    ```bash
    ssh -i /ruta/a/labsuser.pem ec2-user@<IP_PUBLICA_DE_LA_INSTANCIA>
    ```

    c. Genera carga de CPU (el script `user_data.sh` ya instaló `stress`):

    ```bash
    stress --cpu 2 --timeout 300s
    ```

    d. **Observa la magia:** Ve a la consola de AWS -\> EC2 -\> Auto Scaling Groups. En la pestaña "Activity", verás cómo el ASG lanza nuevas instancias (scale-out) para manejar la carga. Una vez que el test termine, las instancias se terminarán (scale-in).

8.  **Limpiar**
    Destruye todos los recursos para evitar costos (aunque el Sandbox lo hace automáticamente):

    ```bash
    pulumi destroy
    ```

## Estructura del Proyecto

Este proyecto utiliza una estructura modular para separar responsabilidades:

```
├── __main__.py         # Punto de entrada: coordina los módulos
├── compute.py      # Lógica del ALB, Launch Template, y ASG
├── config.py       # Carga y expone los valores de configuración
├── networking.py   # Lógica de la VPC y el Security Group
├── user_data.sh    # Script de inicio para instalar Nginx y 'stress'
├── Pulumi.yaml         # Metadatos del proyecto
├── Pulumi.dev.yaml # Configuración específica del stack (ej. 'dev')
└── requirements.txt    # Dependencias de Python (pulumi, pulumi_aws)
```

## Configuración

El stack se configura a través del archivo `Pulumi.dev.yaml`.

  * `aws:region` (string)
    La región de AWS donde se despliegan los recursos. **Debe ser `us-east-1` para el Sandbox.**
  * `cloud_iac:instance_type` (string)
    Tipo de instancia EC2 a usar. Default: `t2.micro` (permitido en el Sandbox).
  * `cloud_iac:key_name` (string)
    Nombre del par de claves EC2 a usar. Default: `vockey` (requerido por el Sandbox).
  * `cloud_iac:iam_profile_name` (string)
    Nombre del perfil de instancia IAM. Default: `LabInstanceProfile` (requerido por el Sandbox).
  * `cloud_iac:asg_min_size` (number)
    Número mínimo de instancias. Default: `1`.
  * `cloud_iac:asg_max_size` (number)
    Número máximo de instancias. Default: `4`.
  * `cloud_iac:cpu_target_percent` (number)
    Porcentaje de CPU objetivo para disparar el escalado. Default: `50.0`.