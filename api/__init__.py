from api.handlers.docker.docker_client_handler import DockerClientHandler

image_name = "javatest:3.0"
docker_handler = DockerClientHandler()
for i in range(1, 4):
    check_method = getattr(docker_handler, "checkImageExisting{}".format(i))
    print(check_method(image_name))


image = docker_handler.client.images.get(image_name)

log = docker_handler.client.containers.run(image, command=["10", "20"])

print(log.decode("utf-8"))
