from api.handlers.docker.docker_client_handler import DockerClientHandler
from api.handlers.kubernetes.kube_client_handler import KubeClientHandler
image_name = "dockerdemo:1.0"
docker_handler = DockerClientHandler()
for i in range(1, 4):
    check_method = getattr(docker_handler, "checkImageExisting{}".format(i))
    print(check_method(image_name))


image = docker_handler.client.images.get(image_name)

# Default run docker image -> CMD as default params
log = docker_handler.client.containers.run(image)

# Default run docker image with cus parameters
log = docker_handler.client.containers.run(
    image, command=[ "10", "20"])


print(log.decode("utf-8"))

k8s_handler = KubeClientHandler()