"""
Keycloak Admin API Service
Handles realm and role creation/management for Keycloak
"""

import requests
import logging
import os
from typing import Dict, Optional
import time

logger = logging.getLogger(__name__)

class KeycloakAdminService:
    def __init__(self):
        self.keycloak_url = os.getenv("KEYCLOAK_URL", "http://localhost:8080")
        self.admin_username = os.getenv("KEYCLOAK_ADMIN", "admin")
        self.admin_password = os.getenv("KEYCLOAK_ADMIN_PASSWORD", "admin123")
        self.realm_name = os.getenv("KEYCLOAK_REALM", "recipe-finder")
        self.client_id = os.getenv("KEYCLOAK_CLIENT_ID", "recipe-finder-client")
        self.client_secret = os.getenv("KEYCLOAK_CLIENT_SECRET", "your-client-secret")
        
        self.admin_token = None
        self.token_expires_at = 0

    async def _get_admin_token(self) -> str:
        """Get admin access token for Keycloak Admin API"""
        try:
            # Check if token is still valid
            if self.admin_token and time.time() < self.token_expires_at:
                return self.admin_token

            # Get new token
            token_url = f"{self.keycloak_url}/realms/master/protocol/openid-connect/token"
            data = {
                "grant_type": "password",
                "client_id": "admin-cli",
                "username": self.admin_username,
                "password": self.admin_password
            }

            response = requests.post(
                token_url,
                data=data,
                headers={"Content-Type": "application/x-www-form-urlencoded"},
                timeout=10
            )

            if response.status_code != 200:
                logger.error(f"Failed to get admin token: {response.status_code} - {response.text}")
                raise Exception(f"Admin token request failed: {response.status_code}")

            token_data = response.json()
            self.admin_token = token_data["access_token"]
            # Set expiration time (subtract 60 seconds for safety)
            expires_in = token_data.get("expires_in", 300)
            self.token_expires_at = time.time() + expires_in - 60

            logger.info("Successfully obtained Keycloak admin token")
            return self.admin_token

        except Exception as e:
            logger.error(f"Error getting admin token: {e}")
            raise

    def _make_admin_request(self, method: str, url: str, data: Optional[Dict] = None) -> requests.Response:
        """Make authenticated request to Keycloak Admin API"""
        try:
            headers = {
                "Authorization": f"Bearer {self.admin_token}",
                "Content-Type": "application/json"
            }

            if method.upper() == "GET":
                response = requests.get(url, headers=headers, timeout=10)
            elif method.upper() == "POST":
                response = requests.post(url, headers=headers, json=data, timeout=10)
            elif method.upper() == "PUT":
                response = requests.put(url, headers=headers, json=data, timeout=10)
            elif method.upper() == "DELETE":
                response = requests.delete(url, headers=headers, timeout=10)
            else:
                raise ValueError(f"Unsupported HTTP method: {method}")

            return response

        except Exception as e:
            logger.error(f"Error making admin request: {e}")
            raise

    async def wait_for_keycloak(self, max_retries: int = 30, delay: int = 2) -> bool:
        """Wait for Keycloak to be ready"""
        logger.info("Waiting for Keycloak to be ready...")
        
        for attempt in range(max_retries):
            try:
                # Try to get admin token
                await self._get_admin_token()
                logger.info("Keycloak is ready!")
                return True
            except Exception as e:
                logger.info(f"Keycloak not ready yet (attempt {attempt + 1}/{max_retries}): {e}")
                if attempt < max_retries - 1:
                    time.sleep(delay)
        
        logger.error("Keycloak failed to become ready within timeout")
        return False

    async def check_realm_exists(self) -> bool:
        """Check if realm exists"""
        try:
            url = f"{self.keycloak_url}/admin/realms/{self.realm_name}"
            response = self._make_admin_request("GET", url)
            
            if response.status_code == 200:
                logger.info(f"Realm '{self.realm_name}' already exists")
                return True
            elif response.status_code == 404:
                logger.info(f"Realm '{self.realm_name}' does not exist")
                return False
            else:
                logger.error(f"Unexpected response when checking realm: {response.status_code}")
                return False

        except Exception as e:
            logger.error(f"Error checking realm existence: {e}")
            return False

    async def create_realm(self) -> bool:
        """Create the realm with basic configuration"""
        try:
            realm_config = {
                "realm": self.realm_name,
                "displayName": "Recipe Finder",
                "enabled": True,
                "sslRequired": "external",
                "registrationAllowed": False,
                "loginWithEmailAllowed": True,
                "duplicateEmailsAllowed": False,
                "resetPasswordAllowed": True,
                "editUsernameAllowed": False,
                "bruteForceProtected": True,
                "rememberMe": True,
                "verifyEmail": False,
                "loginTheme": "keycloak",
                "accountTheme": "keycloak",
                "adminTheme": "keycloak",
                "emailTheme": "keycloak",
                "accessTokenLifespan": 900,  # 15 minutes
                "accessTokenLifespanForImplicitFlow": 900,
                "ssoSessionIdleTimeout": 1800,  # 30 minutes
                "ssoSessionMaxLifespan": 36000,  # 10 hours
                "refreshTokenMaxReuse": 0,
                "accessCodeLifespan": 60,
                "accessCodeLifespanUserAction": 300,
                "accessCodeLifespanLogin": 1800,
                "actionTokenGeneratedByAdminLifespan": 43200,
                "actionTokenGeneratedByUserLifespan": 300,
                "oauth2DeviceCodeLifespan": 600,
                "oauth2DevicePollingInterval": 5,
                "internationalizationEnabled": True,
                "supportedLocales": ["en", "ru"],
                "defaultLocale": "en",
                "passwordPolicy": "length(8) and digits(1) and lowerCase(1) and upperCase(1)",
                "otpPolicyType": "totp",
                "otpPolicyAlgorithm": "HmacSHA1",
                "otpPolicyInitialCounter": 0,
                "otpPolicyDigits": 6,
                "otpPolicyLookAheadWindow": 1,
                "otpPolicyPeriod": 30,
                "otpSupportedApplications": ["FreeOTP", "Google Authenticator"],
                "browserFlow": "browser",
                "registrationFlow": "registration",
                "directGrantFlow": "direct grant",
                "resetCredentialsFlow": "reset credentials",
                "clientAuthenticationFlow": "clients",
                "dockerAuthenticationFlow": "docker auth",
                "attributes": {
                    "frontendUrl": "",
                    "adminEventsEnabled": "false",
                    "adminEventsDetailsEnabled": "false",
                    "eventsEnabled": "false",
                    "eventsListeners": "jboss-logging",
                    "enabledEventTypes": "",
                    "eventsExpiration": "0",
                    "eventsCleanupEnabled": "false"
                }
            }

            url = f"{self.keycloak_url}/admin/realms"
            response = self._make_admin_request("POST", url, realm_config)

            if response.status_code == 201:
                logger.info(f"Successfully created realm '{self.realm_name}'")
                return True
            else:
                logger.error(f"Failed to create realm: {response.status_code} - {response.text}")
                return False

        except Exception as e:
            logger.error(f"Error creating realm: {e}")
            return False

    async def check_client_exists(self) -> bool:
        """Check if client exists in the realm"""
        try:
            url = f"{self.keycloak_url}/admin/realms/{self.realm_name}/clients"
            response = self._make_admin_request("GET", url)

            if response.status_code != 200:
                logger.error(f"Failed to get clients: {response.status_code}")
                return False

            clients = response.json()
            for client in clients:
                if client.get("clientId") == self.client_id:
                    logger.info(f"Client '{self.client_id}' already exists")
                    return True

            logger.info(f"Client '{self.client_id}' does not exist")
            return False

        except Exception as e:
            logger.error(f"Error checking client existence: {e}")
            return False

    async def create_client(self) -> bool:
        """Create the client with proper configuration"""
        try:
            client_config = {
                "clientId": self.client_id,
                "name": "Recipe Finder Client",
                "description": "Client for Recipe Finder application",
                "enabled": True,
                "clientAuthenticatorType": "client-secret",
                "secret": self.client_secret,
                "standardFlowEnabled": True,
                "implicitFlowEnabled": False,
                "directAccessGrantsEnabled": True,
                "serviceAccountsEnabled": False,
                "publicClient": False,
                "frontchannelLogout": False,
                "protocol": "openid-connect",
                "attributes": {
                    "access.token.lifespan": "900",
                    "client.secret.creation.time": str(int(time.time())),
                    "display.on.consent.screen": "false",
                    "consent.screen.text": "",
                    "login_theme": "",
                    "gui.order": "",
                    "exclude.session.state.from.auth.response": "false",
                    "saml.assertion.signature": "false",
                    "saml.force.post.binding": "false",
                    "saml.multivalued.roles": "false",
                    "saml.encrypt": "false",
                    "saml.server.signature": "false",
                    "saml.server.signature.keyinfo.ext": "false",
                    "saml_force_name_id_format": "false",
                    "saml.client.signature": "false",
                    "tls.client.certificate.bound.access.tokens": "false",
                    "saml.authnstatement": "false",
                    "saml.onetimeuse.condition": "false",
                    "pkce.code.challenge.method": "",
                    "saml.artifact.binding": "false"
                },
                "redirectUris": [
                    "http://localhost:3000/*",
                    "http://frontend:80/*",
                    "http://localhost:8000/*"
                ],
                "webOrigins": [
                    "http://localhost:3000",
                    "http://frontend:80",
                    "http://localhost:8000"
                ],
                "notBefore": 0,
                "bearerOnly": False,
                "consentRequired": False,
                "fullScopeAllowed": True,
                "defaultClientScopes": [
                    "web-origins",
                    "acr", 
                    "roles",
                    "profile",
                    "email",
                    "openid"
                ]
            }

            url = f"{self.keycloak_url}/admin/realms/{self.realm_name}/clients"
            response = self._make_admin_request("POST", url, client_config)

            if response.status_code == 201:
                logger.info(f"Successfully created client '{self.client_id}'")
                return True
            else:
                logger.error(f"Failed to create client: {response.status_code} - {response.text}")
                return False

        except Exception as e:
            logger.error(f"Error creating client: {e}")
            return False

    async def check_role_exists(self, role_name: str) -> bool:
        """Check if role exists in the realm"""
        try:
            url = f"{self.keycloak_url}/admin/realms/{self.realm_name}/roles/{role_name}"
            response = self._make_admin_request("GET", url)

            if response.status_code == 200:
                logger.info(f"Role '{role_name}' already exists")
                return True
            elif response.status_code == 404:
                logger.info(f"Role '{role_name}' does not exist")
                return False
            else:
                logger.error(f"Unexpected response when checking role: {response.status_code}")
                return False

        except Exception as e:
            logger.error(f"Error checking role existence: {e}")
            return False

    async def create_role(self, role_name: str, description: str = "") -> bool:
        """Create a role in the realm"""
        try:
            role_config = {
                "name": role_name,
                "description": description,
                "composite": False,
                "clientRole": False
            }

            url = f"{self.keycloak_url}/admin/realms/{self.realm_name}/roles"
            response = self._make_admin_request("POST", url, role_config)

            if response.status_code == 201:
                logger.info(f"Successfully created role '{role_name}'")
                return True
            else:
                logger.error(f"Failed to create role '{role_name}': {response.status_code} - {response.text}")
                return False

        except Exception as e:
            logger.error(f"Error creating role '{role_name}': {e}")
            return False

    async def setup_default_roles(self) -> bool:
        """Create default roles (user, admin) if they don't exist"""
        try:
            default_roles = [
                {
                    "name": "user",
                    "description": "Basic user role for authenticated users"
                },
                {
                    "name": "admin", 
                    "description": "Administrative role for managing recipes"
                }
            ]

            success = True
            for role in default_roles:
                role_name = role["name"]
                role_description = role["description"]
                
                if not await self.check_role_exists(role_name):
                    if not await self.create_role(role_name, role_description):
                        logger.error(f"Failed to create role '{role_name}'")
                        success = False
                else:
                    logger.info(f"Role '{role_name}' already exists, skipping creation")

            return success

        except Exception as e:
            logger.error(f"Error setting up default roles: {e}")
            return False

    async def check_user_exists(self, username: str) -> bool:
        """Check if user exists in the realm"""
        try:
            url = f"{self.keycloak_url}/admin/realms/{self.realm_name}/users"
            response = self._make_admin_request("GET", url)
            
            if response.status_code != 200:
                logger.error(f"Failed to check user existence: {response.status_code}")
                return False
            
            users = response.json()
            for user in users:
                if user.get("username") == username:
                    logger.info(f"User '{username}' already exists")
                    return True
            
            logger.info(f"User '{username}' does not exist")
            return False

        except Exception as e:
            logger.error(f"Error checking user existence: {e}")
            return False

    async def create_user(self, username: str, password: str, email: str = "", first_name: str = "", last_name: str = "") -> bool:
        """Create a user in the realm"""
        try:
            user_config = {
                "username": username,
                "email": email or f"{username}@example.com",
                "firstName": first_name,
                "lastName": last_name,
                "enabled": True,
                "emailVerified": True,
                "credentials": [
                    {
                        "type": "password",
                        "value": password,
                        "temporary": False
                    }
                ]
            }

            url = f"{self.keycloak_url}/admin/realms/{self.realm_name}/users"
            response = self._make_admin_request("POST", url, user_config)

            if response.status_code == 201:
                logger.info(f"Successfully created user '{username}'")
                return True
            else:
                logger.error(f"Failed to create user '{username}': {response.status_code} - {response.text}")
                return False

        except Exception as e:
            logger.error(f"Error creating user '{username}': {e}")
            return False

    async def assign_role_to_user(self, username: str, role_name: str) -> bool:
        """Assign a role to a user"""
        try:
            # First, get the user ID
            url = f"{self.keycloak_url}/admin/realms/{self.realm_name}/users"
            response = self._make_admin_request("GET", url)
            
            if response.status_code != 200:
                logger.error(f"Failed to get user: {response.status_code}")
                return False
            
            users = response.json()
            user_id = None
            for user in users:
                if user.get("username") == username:
                    user_id = user.get("id")
                    break
            
            if not user_id:
                logger.error(f"User '{username}' not found")
                return False

            # Get the role representation
            role_url = f"{self.keycloak_url}/admin/realms/{self.realm_name}/roles/{role_name}"
            role_response = self._make_admin_request("GET", role_url)
            
            if role_response.status_code != 200:
                logger.error(f"Failed to get role '{role_name}': {role_response.status_code}")
                return False
            
            role_data = role_response.json()

            # Assign role to user
            assign_url = f"{self.keycloak_url}/admin/realms/{self.realm_name}/users/{user_id}/role-mappings/realm"
            assign_response = self._make_admin_request("POST", assign_url, [role_data])

            if assign_response.status_code == 204:
                logger.info(f"Successfully assigned role '{role_name}' to user '{username}'")
                return True
            else:
                logger.error(f"Failed to assign role '{role_name}' to user '{username}': {assign_response.status_code} - {assign_response.text}")
                return False

        except Exception as e:
            logger.error(f"Error assigning role '{role_name}' to user '{username}': {e}")
            return False

    async def setup_test_users(self) -> bool:
        """Create test users with roles"""
        try:
            test_users = [
                {
                    "username": "user1",
                    "password": "Password123!",
                    "email": "user1@example.com",
                    "first_name": "Test",
                    "last_name": "User",
                    "roles": ["user"]
                },
                {
                    "username": "admin1",
                    "password": "Password123!", 
                    "email": "admin1@example.com",
                    "first_name": "Admin",
                    "last_name": "User",
                    "roles": ["admin"]
                }
            ]

            success = True
            for user_config in test_users:
                username = user_config["username"]
                
                if not await self.check_user_exists(username):
                    # Create user
                    user_created = await self.create_user(
                        username=username,
                        password=user_config["password"],
                        email=user_config["email"],
                        first_name=user_config["first_name"],
                        last_name=user_config["last_name"]
                    )
                    
                    if user_created:
                        # Assign roles
                        for role_name in user_config["roles"]:
                            role_assigned = await self.assign_role_to_user(username, role_name)
                            if not role_assigned:
                                logger.error(f"Failed to assign role '{role_name}' to user '{username}'")
                                success = False
                    else:
                        logger.error(f"Failed to create user '{username}'")
                        success = False
                else:
                    logger.info(f"User '{username}' already exists, skipping creation")

            return success

        except Exception as e:
            logger.error(f"Error setting up test users: {e}")
            return False

    async def check_client_scope_exists(self, scope_name: str) -> bool:
        """Check if client scope exists"""
        try:
            url = f"{self.keycloak_url}/admin/realms/{self.realm_name}/client-scopes"
            response = self._make_admin_request("GET", url)
            
            if response.status_code != 200:
                logger.error(f"Failed to get client scopes: {response.status_code}")
                return False
            
            scopes = response.json()
            for scope in scopes:
                if scope.get("name") == scope_name:
                    logger.info(f"Client scope '{scope_name}' already exists")
                    return True
            
            logger.info(f"Client scope '{scope_name}' does not exist")
            return False

        except Exception as e:
            logger.error(f"Error checking client scope existence: {e}")
            return False

    async def create_client_scope(self, scope_name: str, description: str = "") -> bool:
        """Create a client scope"""
        try:
            scope_config = {
                "name": scope_name,
                "description": description,
                "protocol": "openid-connect",
                "attributes": {
                    "include.in.token.scope": "true",
                    "display.on.consent.screen": "true",
                    "consent.screen.text": description
                }
            }

            url = f"{self.keycloak_url}/admin/realms/{self.realm_name}/client-scopes"
            response = self._make_admin_request("POST", url, scope_config)

            if response.status_code == 201:
                logger.info(f"Successfully created client scope '{scope_name}'")
                return True
            else:
                logger.error(f"Failed to create client scope '{scope_name}': {response.status_code} - {response.text}")
                return False

        except Exception as e:
            logger.error(f"Error creating client scope '{scope_name}': {e}")
            return False

    async def add_protocol_mapper(self, scope_name: str, mapper_config: dict) -> bool:
        """Add protocol mapper to client scope"""
        try:
            # First, get the client scope ID
            url = f"{self.keycloak_url}/admin/realms/{self.realm_name}/client-scopes"
            response = self._make_admin_request("GET", url)
            
            if response.status_code != 200:
                logger.error(f"Failed to get client scopes: {response.status_code}")
                return False
            
            scopes = response.json()
            scope_id = None
            for scope in scopes:
                if scope.get("name") == scope_name:
                    scope_id = scope.get("id")
                    break
            
            if not scope_id:
                logger.error(f"Client scope '{scope_name}' not found")
                return False

            # Add protocol mapper
            mapper_url = f"{self.keycloak_url}/admin/realms/{self.realm_name}/client-scopes/{scope_id}/protocol-mappers/models"
            mapper_response = self._make_admin_request("POST", mapper_url, mapper_config)

            if mapper_response.status_code == 201:
                logger.info(f"Successfully added protocol mapper '{mapper_config['name']}' to scope '{scope_name}'")
                return True
            else:
                logger.error(f"Failed to add protocol mapper: {mapper_response.status_code} - {mapper_response.text}")
                return False

        except Exception as e:
            logger.error(f"Error adding protocol mapper: {e}")
            return False

    async def setup_client_scopes(self) -> bool:
        """Create client scopes with protocol mappers"""
        try:
            scope_name = "recipe-finder-scope"
            
            if not await self.check_client_scope_exists(scope_name):
                # Create client scope
                if not await self.create_client_scope(scope_name, "Recipe Finder Scope"):
                    return False

            # Protocol mappers
            mappers = [
                {
                    "name": "username",
                    "protocol": "openid-connect",
                    "protocolMapper": "oidc-usermodel-property-mapper",
                    "config": {
                        "userinfo.token.claim": "true",
                        "user.attribute": "username",
                        "id.token.claim": "true",
                        "access.token.claim": "true",
                        "claim.name": "preferred_username",
                        "jsonType.label": "String"
                    }
                },
                {
                    "name": "email",
                    "protocol": "openid-connect",
                    "protocolMapper": "oidc-usermodel-property-mapper",
                    "config": {
                        "userinfo.token.claim": "true",
                        "user.attribute": "email",
                        "id.token.claim": "true",
                        "access.token.claim": "true",
                        "claim.name": "email",
                        "jsonType.label": "String"
                    }
                },
                {
                    "name": "roles",
                    "protocol": "openid-connect",
                    "protocolMapper": "oidc-usermodel-realm-role-mapper",
                    "config": {
                        "userinfo.token.claim": "true",
                        "multivalued": "true",
                        "id.token.claim": "true",
                        "access.token.claim": "true",
                        "claim.name": "realm_access.roles",
                        "jsonType.label": "String"
                    }
                }
            ]

            success = True
            for mapper in mappers:
                if not await self.add_protocol_mapper(scope_name, mapper):
                    logger.error(f"Failed to add mapper '{mapper['name']}'")
                    success = False

            return success

        except Exception as e:
            logger.error(f"Error setting up client scopes: {e}")
            return False

    async def initialize_keycloak_setup(self) -> bool:
        """Initialize Keycloak with realm, client, roles, users, and scopes"""
        try:
            logger.info("Starting Keycloak initialization...")

            # Wait for Keycloak to be ready
            if not await self.wait_for_keycloak():
                logger.error("Keycloak is not ready, aborting initialization")
                return False

            # Get admin token
            await self._get_admin_token()

            # Check and create realm
            if not await self.check_realm_exists():
                logger.info(f"Creating realm '{self.realm_name}'...")
                if not await self.create_realm():
                    logger.error("Failed to create realm")
                    return False
            else:
                logger.info(f"Realm '{self.realm_name}' already exists")

            # Check and create client
            if not await self.check_client_exists():
                logger.info(f"Creating client '{self.client_id}'...")
                if not await self.create_client():
                    logger.error("Failed to create client")
                    return False
            else:
                logger.info(f"Client '{self.client_id}' already exists")

            # Setup default roles
            logger.info("Setting up default roles...")
            if not await self.setup_default_roles():
                logger.error("Failed to setup default roles")
                return False

            # Setup client scopes and protocol mappers
            logger.info("Setting up client scopes...")
            if not await self.setup_client_scopes():
                logger.error("Failed to setup client scopes")
                return False

            # Setup test users
            logger.info("Setting up test users...")
            if not await self.setup_test_users():
                logger.error("Failed to setup test users")
                return False

            logger.info("Keycloak initialization completed successfully!")
            logger.info("🎉 Keycloak setup includes:")
            logger.info("   ✅ Realm: recipe-finder")
            logger.info("   ✅ Client: recipe-finder-client")
            logger.info("   ✅ Roles: user, admin")
            logger.info("   ✅ Client Scopes: recipe-finder-scope")
            logger.info("   ✅ Protocol Mappers: username, email, roles")
            logger.info("   ✅ Test Users: user1 (user role), admin1 (admin role)")
            return True

        except Exception as e:
            logger.error(f"Error during Keycloak initialization: {e}")
            return False


# Global instance
keycloak_admin_service = KeycloakAdminService()
