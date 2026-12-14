
import boto3

# ==========================================
# 1. CONNECT TO AWS
# ==========================================

session = boto3.Session(profile_name="nova-dr-controller")

# Primary region: North Virginia
ec2 = session.client("ec2", region_name="us-east-1")

# Recovery region: Sydney
sydney = session.client("ec2", region_name="ap-southeast-2")


# ==========================================
# 2. PROJECT CONFIGURATION
# ==========================================

# Primary EC2
primary_instance_id = "i-074bdca229f9d7ad8"

# Recovery EC2 configuration
ami_id = "ami-0b987af074c2b722b"
subnet_id = "subnet-0035f8c8f5415f685"
security_group_id = "sg-0569ec3c7786dc61b"
instance_type = "t3.micro"
recovery_name = "nova-recovery"
key_name = "nova-recovery-key"
instance_profile_name = "Nova-DR-Recovery-S3-Read-Policy"


# S3 replica bucket
replica_bucket = "nova-website-replica-20261210-1234"


# ==========================================
# 3. PRIMARY EC2 FAILURE DETECTION
# ==========================================

response = ec2.describe_instances(
    InstanceIds=[primary_instance_id]
)

instance = response["Reservations"][0]["Instances"][0]
state = instance["State"]["Name"]

print("\n========== PRIMARY EC2 STATUS ==========")
print("Instance ID:", primary_instance_id)
print("State:", state)

if state == "running":
    print("STATUS: Primary EC2 is running.")

elif state == "stopped":
    print("ALERT: Primary EC2 is unavailable!")

elif state == "terminated":
    print("CRITICAL: Primary EC2 has been terminated!")

else:
    print("WARNING: Primary EC2 is changing state:", state)



# ==========================================
# 4. RECOVERY EC2 USER DATA
# ==========================================

user_data_script = """#!/bin/bash

set -eux

# Update Ubuntu packages
apt-get update -y

# Install Nginx and AWS CLI
apt-get install -y nginx awscli

# Enable and start Nginx
systemctl enable nginx
systemctl start nginx

# Restore website from Sydney S3 replica
aws s3 cp s3://nova-website-replica-20261210-1234/ /var/www/html/ --recursive --region ap-southeast-2

# Set website file ownership
chown -R www-data:www-data /var/www/html/

# Verify website files exist
test -f /var/www/html/index.html
test -f /var/www/html/style.css

# Restart Nginx
systemctl restart nginx

echo "NOVA WEBSITE RECOVERY COMPLETED"
"""

# ==========================================
# 5. RECOVERY EC2 LAUNCH FUNCTION
# ==========================================

def launch_recovery_instance():

    print("\n========== LAUNCHING RECOVERY EC2 ==========")

    response = sydney.run_instances(

        # Ubuntu AMI
        ImageId=ami_id,

        # Instance type
        InstanceType=instance_type,

        # Launch exactly one instance
        MinCount=1,
        MaxCount=1,

        # Sydney key pair
        KeyName=key_name,

        # Network configuration
        NetworkInterfaces=[
            {
                "DeviceIndex": 0,
                "SubnetId": subnet_id,
                "Groups": [security_group_id],
                "AssociatePublicIpAddress": True
            }
        ],

        # Attach recovery IAM instance profile
        IamInstanceProfile={
            "Name": instance_profile_name
        },

        # Automatically configure Nginx and restore website
        UserData=user_data_script,

        # Tag the recovery instance
        TagSpecifications=[
            {
                "ResourceType": "instance",
                "Tags": [
                    {
                        "Key": "Name",
                        "Value": recovery_name
                    },
                    {
                        "Key": "Project",
                        "Value": "Nova-Disaster-Recovery"
                    }
                ]
            }
        ]
    )

    recovery_instance = response["Instances"][0]

    recovery_instance_id = recovery_instance["InstanceId"]

    print("\nRecovery EC2 launched successfully!")
    print("Recovery Instance ID:", recovery_instance_id)
    print("Instance State:", recovery_instance["State"]["Name"])

    return recovery_instance_id


# ==========================================
# 6. RECOVERY TRIGGER
# ==========================================

if state in ["stopped", "terminated"]:

    print("\nPrimary EC2 failure detected. Checking for existing recovery EC2...")

    existing_recovery = sydney.describe_instances(
        Filters=[
            {
                "Name": "tag:Name",
                "Values": [recovery_name]
            },
            {
                "Name": "instance-state-name",
                "Values": ["pending", "running", "stopping", "stopped"]
            }
        ]
    )

    recovery_instances = [
        instance
        for reservation in existing_recovery["Reservations"]
        for instance in reservation["Instances"]
    ]

    if recovery_instances:

        print("Recovery EC2 already exists.")
        for recovery in recovery_instances:
            print(
                "Instance ID:", recovery["InstanceId"],
                "| State:", recovery["State"]["Name"]
            )

    else:

        print("No existing recovery EC2 found.")
        launch_recovery_instance()

else:

    print("\nPrimary EC2 is not in a failed state. No recovery required.")
