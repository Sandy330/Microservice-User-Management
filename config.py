import os


class Config:
    DOCKER_EXECUTOR_CONFIG = {
        "docker_host": 'tcp://{}:2376'.format("remote_machine_ip/name"),
        "ca_cert": os.path.abspath(os.path.join('certs', 'ca.pem')),
        "client_cert": (os.path.abspath(os.path.join('certs', 'cert.pem')), os.path.abspath(os.path.join('certs', 'key.pem')))
    }
