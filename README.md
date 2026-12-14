# Nova – AWS Multi-Region Disaster Recovery Automation


## Problem Statement

Financial services and fintech platforms, particularly payment systems, rely on high availability to support uninterrupted transactions and critical business operations. An outage or disruption affecting the primary infrastructure can lead to service interruptions and impact business continuity.

Disaster recovery strategies address this risk by maintaining backup resources in a separate AWS region. However, restoring services during an incident requires timely provisioning and recovery of application resources. Automating this process can reduce manual intervention and help accelerate service restoration.

## Project Overview

This project demonstrates a multi-region AWS Disaster Recovery prototype designed around the availability requirements of fintech and payment-oriented applications.

It uses Amazon S3 Cross-Region Replication to maintain a secondary copy of website files and a Python Boto3 automation script to detect the unavailability of the primary EC2 instance. Upon detecting a stopped or terminated primary instance, the script provisions a recovery EC2 instance in the secondary AWS region.

The recovery instance uses EC2 User Data to install Nginx and automatically restore the website from the replicated S3 bucket. The disaster recovery workflow was successfully tested by simulating primary instance unavailability and verifying that the website could be accessed from the secondary region.

**Primary Region:** US East (N. Virginia) – `us-east-1`  
**Recovery Region:** Asia Pacific (Sydney) – `ap-southeast-2`


### Architecture Diagram

```mermaid
flowchart TD
    A["Primary EC2<br/>Nginx Website<br/>us-east-1"] --> B["Primary S3 Backup Bucket"]
    B -->|"Cross-Region Replication"| C["Replica S3 Bucket<br/>ap-southeast-2"]
    D["Local Python Boto3 Controller"] -->|"Check EC2 State"| A
    D -->|"Launch Recovery Instance"| E["Recovery EC2<br/>ap-southeast-2"]
    C -->|"Restore Website Files"| E
    E --> F["Nginx Web Server"]
    F --> G["Recovered Nova Website"]

```


## AWS Services and Technologies

| Technology | Purpose |
|---|---|
| Amazon EC2 | Hosts the primary and recovery website instances |
| Amazon S3 | Stores website backup files |
| S3 Cross-Region Replication (CRR) | Replicates backup files to the secondary region |
| AWS IAM | Manages permissions for the controller and EC2 instances |
| Python Boto3 | Automates EC2 status checks and recovery instance provisioning |
| EC2 User Data | Automates Nginx installation and website restoration |
| Nginx | Serves the static website |
| Ubuntu Linux | Operating system for EC2 instances |

## Disaster Recovery Workflow

1. **Primary Website Hosting:** The Nova static website is hosted on an Ubuntu EC2 instance running Nginx in the primary AWS region.

2. **S3 Backup:** Website files are stored in an S3 bucket in the primary region.

3. **Cross-Region Replication:** S3 Cross-Region Replication automatically replicates website objects to a secondary bucket in Sydney.

4. **Failure Detection:** A locally executed Python Boto3 controller checks the state of the primary EC2 instance.

5. **Recovery Check:** If the primary instance is stopped or terminated, the controller checks whether a recovery EC2 instance already exists in Sydney.

6. **EC2 Provisioning:** If no existing recovery instance is found, Boto3 launches a new EC2 instance in the secondary region.

7. **IAM Authentication:** The recovery EC2 instance uses its attached IAM role to access the replicated S3 bucket.

8. **Automated Website Restoration:** EC2 User Data installs Nginx and AWS CLI, then downloads the website files from the Sydney S3 replica.

9. **Recovery Validation:** The restored website is accessed through the public IP address of the recovery EC2 instance.

## IAM and Security

- **Controller IAM User:** Allows the local Boto3 script to check EC2 status and launch recovery infrastructure.
- **Primary EC2 IAM Role:** Provides access to the primary S3 backup bucket.
- **Recovery EC2 IAM Role:** Allows the recovery instance to read website files from the replicated S3 bucket.
- **S3 Replication Role:** Allows S3 to replicate objects between regions.

IAM roles are used to grant AWS resources the permissions they need without embedding access keys in the application.


## Testing and Results

The disaster recovery workflow was tested by simulating the unavailability of the primary EC2 instance.

The following were successfully verified:

- Primary EC2 state detection using Boto3.
- Cross-Region Replication of website files to Sydney.
- Automated provisioning of a recovery EC2 instance.
- IAM role attachment and S3 access.
- Automatic Nginx installation and website restoration using EC2 User Data.
- Successful access to the recovered Nova website through the recovery instance's public IP.

## Screenshots

### Primary Infrastructure

![Primary EC2](screenshots/01-primary-ec2-running.png)

![Primary Website](screenshots/02-primary-website.png)

### S3 Backup and Replication

![Primary S3 Backup](screenshots/03-primary-s3-backup.png)

![Sydney S3 Replica](screenshots/04-sydney-s3-replica.png)

![S3 Cross-Region Replication](screenshots/05-s3-crr-configuration.png)

### Disaster Recovery

![Primary Failure Simulation](screenshots/06-primary-failure-simulated.png)

![Boto3 Failure Detection](screenshots/07-boto3-failure-detection.png)

![Recovery EC2](screenshots/08-recovery-ec2-running.png)

![Recovery IAM Role](screenshots/09-recovery-iam-role.png)

![Recovered Nova Website](screenshots/10-recovered-nova-website.png)

## Future Improvements

This project demonstrates a working multi-region disaster recovery prototype. For a production environment, the following improvements could be implemented:

- **Application Health Monitoring:** Implement HTTP health checks to detect application failures, not just EC2 instance state changes.
- **Automated Traffic Failover:** Integrate Route 53 health checks and DNS failover to redirect users to the recovery region.
- **Infrastructure as Code:** Use Terraform or AWS CloudFormation to automate infrastructure provisioning.
- **Monitoring and Alerting:** Integrate Amazon CloudWatch for infrastructure monitoring, recovery events, and operational alerts.
- **RTO and RPO Measurement:** Establish and measure recovery time and data recovery objectives through repeated disaster recovery tests.
- **Automated Recovery Validation:** Verify Nginx service health and website availability before considering recovery successful.
- **Failback Strategy:** Implement a controlled process to restore services to the primary region after the failure is resolved.

## Author

**Talha Khan**  
Aspiring DevOps Engineer
