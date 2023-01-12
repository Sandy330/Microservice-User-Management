from kubernetes import client, config
from kubernetes.client.rest import ApiException
from kubernetes.stream import stream
from kubernetes.watch import Watch
from api.utils import current_milli_time

from os import path

import yaml
import logging
import time

logger = logging.getLogger(__name__)
DEFAULT_POD_TIMEOUT_IN_SECONDS = 300
DEFAULT_TEST_EXECUTOR_NODE_SELECTOR = {"pool": "cst-test-executor"}


class KubeClientHandler():
    def __init__(self, app):
        logger.info("Initializing Kube Api Handler")
        self.app = app
        self.aConfiguration = client.Configuration()
        self.aConfiguration.host = app.config["KUBE_SERVER_HOST"]
        self.aConfiguration.verify_ssl = False
        self.aConfiguration.api_key = {
            "authorization": "Bearer " + app.config["KUBE_API_TOKEN"]}
        self.apiClient = None
        self.get_kube_client_inst()
        self.namespace = app.config["KUBE_DEFAULT_NAMESPACE"]
        self.api_instance = client.CoreV1Api(self.apiClient)
        self.app_api_instance = client.AppsV1Api(self.apiClient)

    def get_kube_config(self):
        return self.aConfiguration

    def get_kube_client_inst(self):
        if self.apiClient is None:
            self.apiClient = client.ApiClient(self.aConfiguration)
        return self.apiClient

    def execute_pod_cmd_post(self, pod_name, exec_command):
        aApiClient = self.get_kube_client_inst()
        api_instance = client.CoreV1Api(aApiClient)

        exec_response = stream(self.api_instance.connect_post_namespaced_pod_exec,
                               pod_name,
                               self.namespace,
                               command=exec_command,
                               stderr=True, stdin=True,
                               stdout=True, tty=False)
        return exec_response

    def execute_pod_cmd_get(self, pod_name, exec_command):
        aApiClient = self.get_kube_client_inst()
        api_instance = client.CoreV1Api(aApiClient)

        exec_response = stream(api_instance.connect_get_namespaced_pod_exec,
                               pod_name,
                               self.namespace,
                               command=exec_command,
                               stderr=True,
                               stdin=True,
                               stdout=True,
                               tty=False,
                               _preload_content=False)

        # exec_response = stream(self.api_instance.connect_post_namespaced_pod_exec,
        #                        pod_name,
        #                        self.namespace,
        #                        command=exec_command,
        #                        stderr=True, stdin=True,
        #                        stdout=True, tty=False)
        return exec_response
    def create_deployment(self, filename):
        with open(path.join(path.dirname(__file__), filename)) as f:
            dep = yaml.safe_load(f)
            k8s_apps_v1 = client.AppsV1Api()
            resp = k8s_apps_v1.create_namespaced_deployment(
                body=dep, namespace="default")
            print("Deployment created. status='%s'" % resp.metadata.name)

    def delete_deployment(self, pod_name):
        try:
            self.app_api_instance.delete_namespaced_deployment(
                pod_name, self.namespace)
        except ApiException as e:
            logger.error(
                "There is no deployment in k8s named as [{}]".format(pod_name))

    def check_pod_status(self, label_selector, check_log_contains=None):
        start_time = current_milli_time()
        watch = Watch()
        real_pod_name = None

        i = 1
        for event in watch.stream(func=self.api_instance.list_namespaced_pod,
                                  namespace=self.namespace,
                                  label_selector=label_selector,
                                  timeout_seconds=DEFAULT_POD_TIMEOUT_IN_SECONDS):

            real_pod_name = event["object"].metadata.name

            time.sleep(5)

            logger.info("This is {} time to check pod status in [{}]".format(
                i, event["object"].status.phase))

            container_statuses = event["object"].status.container_statuses

            if event["object"].status.phase == "Running" and container_statuses and isinstance(container_statuses, list) and len(container_statuses) > 0 and container_statuses[0] and container_statuses[0].ready:
                app_started = True

                if check_log_contains:
                    logs = self.api_instance.read_namespaced_pod_log(
                        name=real_pod_name, namespace=self.namespace, tail_lines=100)
                    contained = list(
                        filter(lambda p: p in logs, check_log_contains))
                    app_started = True if contained and len(
                        contained) > 0 else False
                    logger.info(
                        "Checked the prob result [{}]".format(app_started))
                if app_started:
                    watch.stop()
                    logger.info("Pod[{}] is spinned up and elapsed {}ms".format(
                        real_pod_name, (current_milli_time()-start_time)))
                return (real_pod_name, True)
            i += 1

        return (real_pod_name, False)

    def check_pod_existing(self, label_selector):
        ps = self.api_instance.list_namespaced_pod(
            self.namespace, label_selector=label_selector)
        return True if ps and ps.items and len(ps.items) > 0 else False
