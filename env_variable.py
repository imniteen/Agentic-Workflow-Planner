#write a class and function to load environment variables from a .env file
import os
from dotenv import load_dotenv, dotenv_values
class EnvVariable:
    def __init__(self, env_file_path=None):
        """
        Initialize the EnvVariable class.
        
        :param env_file_path: Optional path to the .env file. If
        not provided, it defaults to the current working directory.
        """
        if env_file_path:
            self.env_file_path = env_file_path
        else:
            self.env_file_path = os.path.join(os.getcwd(), '.env')
        self.load_env_variables()
        self.env_vars = dotenv_values(self.env_file_path)
        self.api_key = self.env_vars.get("AZURE_OPENAI_API_KEY")
        self.api_version = self.env_vars.get("AZURE_OPENAI_API_VERSION")
        self.azure_endpoint = self.env_vars.get("AZURE_OPENAI_ENDPOINT")
        self.deployment_name = self.env_vars.get("AZURE_DEPLOYMENT_NAME")
    def load_env_variables(self):
        """
        Load environment variables from the specified .env file.
        If the file does not exist, it raises a FileNotFoundError.
        """
        if not os.path.exists(self.env_file_path):
            raise FileNotFoundError(f".env file not found at {self.env_file_path}")
        load_dotenv(self.env_file_path)
    def get_env_variable(self, key):
        """
        Get the value of an environment variable by key.
        :param key: The name of the environment variable.
        :return: The value of the environment variable or None if not found.
        """
        return os.getenv(key, None)
    def get_all_env_variables(self):
        """
        Get all environment variables as a dictionary.
        :return: A dictionary containing all environment variables.
        """
        return {key: os.getenv(key) for key in os.environ.keys()}
    def __str__(self):
        """
        Return a string representation of the loaded environment variables.
        :return: A string containing all environment variables.
        """
        return str(self.env_vars)
    def __repr__(self):
        """
        Return a string representation of the EnvVariable object.
        :return: A string containing the class name and loaded environment variables.
        """
        return f"EnvVariable(env_vars={self.env_vars})"
# Example usage:
# env = EnvVariable()
# print(env.get_env_variable("AZURE_OPENAI_API_KEY"))
# print(env.get_all_env_variables())
# print(env)
# print(env)  # This will print the loaded environment variables
# print(repr(env))  # This will print the representation of the EnvVariable object