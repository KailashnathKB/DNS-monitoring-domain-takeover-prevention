import boto3
from botocore.exceptions import ClientError, BotoCoreError

class Aws(object):
    def __init__(self, access_key, secret_key):
        """
        Initialize AWS Route53 client with credentials
        
        Args:
            access_key: AWS Access Key ID
            secret_key: AWS Secret Access Key
        """
        try:
            self.client = boto3.client(
                'route53',
                aws_access_key_id=access_key,
                aws_secret_access_key=secret_key,
            )
        except Exception as e:
            raise Exception(f"Failed to initialize AWS client: {str(e)}")

    def _list_zones(self):
        """
        List all hosted zones in Route53
        
        Returns:
            dict: Response containing all hosted zones
        
        Raises:
            Exception: If API call fails
        """
        try:
            return self.client.list_hosted_zones()
        except ClientError as e:
            error_code = e.response['Error']['Code']
            error_message = e.response['Error']['Message']
            raise Exception(f"AWS API Error ({error_code}): {error_message}")
        except BotoCoreError as e:
            raise Exception(f"AWS Connection Error: {str(e)}")
        except Exception as e:
            raise Exception(f"Failed to list hosted zones: {str(e)}")

    def _get_zone_id(self, zone_name):
        """
        Get the hosted zone ID for a given domain name
        
        Args:
            zone_name: Domain name (with or without trailing dot)
        
        Returns:
            str: Hosted zone ID
        
        Raises:
            Exception: If zone not found or API call fails
        """
        hosted_zones = self._list_zones()
        response_metadata = hosted_zones.get('ResponseMetadata', {})
        
        if response_metadata.get('HTTPStatusCode') != 200:
            raise Exception(f"Unexpected response code: {response_metadata.get('HTTPStatusCode')} {hosted_zones}")
        
        # Normalize zone name (ensure it ends with a dot)
        if not zone_name.endswith('.'):
            zone_name = zone_name + '.'
        
        for zone in hosted_zones.get('HostedZones', []):
            if zone.get('Name') == zone_name:
                return zone.get('Id')
        
        raise Exception(f"No hosted zone with name '{zone_name}' found in AWS Route53")

    def get_zone_info(self, zone_name):
        """
        Get detailed information about a hosted zone
        
        Args:
            zone_name: Domain name
        
        Returns:
            dict: Zone information including delegation set
        
        Raises:
            Exception: If zone not found or API call fails
        """
        try:
            zone_id = self._get_zone_id(zone_name)
            zone = self.client.get_hosted_zone(Id=zone_id)
            return zone
        except ClientError as e:
            error_code = e.response['Error']['Code']
            error_message = e.response['Error']['Message']
            raise Exception(f"AWS API Error ({error_code}): {error_message}")
        except Exception as e:
            raise Exception(f"Failed to get zone info: {str(e)}")

    def get_nameservers(self, zone_name):
        """
        Get nameservers for a specific domain from AWS Route53
        
        Args:
            zone_name: Domain name
        
        Returns:
            list: List of nameserver addresses
        
        Raises:
            Exception: If zone not found or nameservers not available
        """
        try:
            zone_info = self.get_zone_info(zone_name)
            
            # Extract nameservers from delegation set
            delegation_set = zone_info.get('DelegationSet', {})
            nameservers = delegation_set.get('NameServers', [])
            
            if not nameservers:
                raise Exception(f"No nameservers found for zone '{zone_name}'")
            
            return nameservers
        except Exception as e:
            raise Exception(f"Failed to get nameservers from AWS: {str(e)}")
