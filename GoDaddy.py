import requests
from requests.exceptions import RequestException, HTTPError, Timeout, ConnectionError

class GoDaddy(object):
    def __init__(self, api_key, api_secret=None):
        """
        Initialize GoDaddy API client
        
        Args:
            api_key: GoDaddy API Key (format: key:secret or just key)
            api_secret: GoDaddy API Secret (optional if api_key contains both)
        """
        # Handle both formats: separate key/secret or combined key:secret
        if api_secret:
            auth_string = f"{api_key}:{api_secret}"
        elif ':' in api_key:
            auth_string = api_key
        else:
            raise Exception("Invalid GoDaddy API credentials format. Expected 'key:secret' or separate key and secret")
        
        self.headers = {
            "Authorization": f"sso-key {auth_string}",
            "Accept": "application/json"
        }
        self.godaddy_api_url = "https://api.godaddy.com/v1"

    def get_domain_info(self, domain_name):
        """
        Get domain information from GoDaddy
        
        Args:
            domain_name: Domain name to query
        
        Returns:
            dict: Domain information including nameservers
        
        Raises:
            Exception: If API call fails
        """
        domain_url = f"{self.godaddy_api_url}/domains/{domain_name}"
        
        try:
            response = requests.get(domain_url, headers=self.headers, timeout=30)
            
            # Check for specific HTTP errors
            if response.status_code == 401:
                raise Exception("GoDaddy API authentication failed. Please check your API key and secret.")
            elif response.status_code == 403:
                raise Exception("GoDaddy API access forbidden. Please verify your API key permissions.")
            elif response.status_code == 404:
                raise Exception(f"Domain '{domain_name}' not found in your GoDaddy account.")
            elif response.status_code == 429:
                raise Exception("GoDaddy API rate limit exceeded. Please try again later.")
            
            response.raise_for_status()
            return response.json()
            
        except Timeout:
            raise Exception("GoDaddy API request timed out. Please try again.")
        except ConnectionError:
            raise Exception("Failed to connect to GoDaddy API. Please check your internet connection.")
        except HTTPError as e:
            raise Exception(f"GoDaddy API HTTP Error: {response.status_code} - {response.text}")
        except RequestException as e:
            raise Exception(f"GoDaddy API Request Error: {str(e)}")
        except Exception as e:
            raise Exception(f"Failed to fetch domain info from GoDaddy: {str(e)}")

    def get_nameservers(self, domain_name):
        """
        Get nameservers for a domain from GoDaddy
        
        Args:
            domain_name: Domain name to query
        
        Returns:
            list: List of nameserver addresses
        
        Raises:
            Exception: If domain not found or API call fails
        """
        try:
            domain_info = self.get_domain_info(domain_name)
            nameservers = domain_info.get("nameServers", [])
            
            if not nameservers:
                raise Exception(f"No nameservers found for domain '{domain_name}'")
            
            return nameservers
        except Exception as e:
            raise Exception(f"Failed to get nameservers from GoDaddy: {str(e)}")

    # Keep backward compatibility
    def extract_domain_ns(self, domain_name):
        """
        Legacy method - use get_nameservers instead
        """
        return self.get_nameservers(domain_name)
