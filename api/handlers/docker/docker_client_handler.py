import docker
from docker.tls import TLSConfig
from docker.errors import ImageNotFound
import logging
import os
from config import Config

logger = logging.getLogger(__name__)


class DockerClientHandler:
    def __init__(self):
        logger.info("Initializing Docker Handler")
        running_env = os.environ.get("DEMO_RUN_ENV", "local")

        if running_env in ("ssl_remote"):
            self.docker_config = Config.DOCKER_EXECUTOR_CONFIG
            self.tls_config = TLSConfig(ca_cert=self.docker_config["ca_cert"],
                                        client_cert=self.docker_config["client_cert"])
            self.client = docker.DockerClient(
                base_url=self.docker_config["docker_host"],
                tls=self.tls_config
            )

            self.api_client = docker.APIClient(
                base_url=self.docker_config["docker_host"],
                tls=self.tls_config
            )
        else:
            self.client = docker.DockerClient()
            self.api_client = docker.APIClient()

    def checkImageExisting1(self, name_or_id):
        images = self.api_client.images(filters={"reference": name_or_id})
        return True if images and len(images) > 0 else False

    def checkImageExisting2(self, name_or_id):

        return any(True for _ in filter(lambda i: name_or_id in (i["RepoTags"] or []), self.api_client.images()))

    def checkImageExisting3(self, name):
        try:
            self.client.images.get(name)
            return True
        except ImageNotFound as INF_EXP:
            return False
