# from celery import Celery
# from api.api import kubeHandler
# from api.api import restApp
# from kubernetes import client
# from kubernetes.client.rest import ApiException
# from kubernetes.watch import Watch
# from kubernetes.stream import stream
# from pprint import pprint
# from collections import Counter

# from api.utils import current_milli_time, get_timestamp_from_date_str, DEFAULT_DATETIME_FORMAT, setRunTimeConfig
# from tempfile import TemporaryFile, NamedTemporaryFile

# from api.enums.dockerfarm_test_status import DFTestStatus

# import time
# import logging
# import json
# import tarfile
# import requests
# import os
# import datetime as dt
# import sys
# import traceback

# logger = logging.getLogger(__name__)

# # Follow the docker image contract
# DEFAULT_TEST_ROOT_DIR_IN_CONTAINER = "/sysdbtests"
# DEFAULT_TEST_PARAMETERS_FILE_NAME = "test_properties.json"
# DEFAULT_TEST_KV_PARAMETERS_FILE_NAME = "test.properties"
# DEFAULT_PRE_ACTION_FILE_NAME = "pre_action.sh"
# DEFAULT_POST_ACTION_FILE_NAME = "post_action.sh"
# DEFAULT_CHANGE_ALLURE_METADATA_SCRIPT = "change_allure_metadata.py"
# DEFAULT_RUNTIME_LOG_LIB = "frontail-linux"
# DEFAULT_K8S_NAMESPACE = 'default'

# DEFAULT_DOCKER_CONTAINER_START_RETRY_TIMES = 24
# DEFAULT_POD_TIMEOUT_IN_SECONDS = 180

# DEFAULT_SP_DEPLOY_TIMEOUT = 90*1000  # 90 seconds

# DEFAULT_TEST_EXECUTOR_NODE_SELECTOR = {"pool": "cst-test-executor"}

# FINAL_REPORT_STATUS = "GENERATED"

# DEFAULT_ALLURE_STATUS = ["failed", "broken", "passed", "skipped", "unknown"]

# DEFAULT_BROKER_TIMEOUT_IN_SECONDS = 60*60*10  # 10 hours

# CELERY_BROKER = "amqp://cstrmq:cstrmq@{}:12567/cstvhost".format(
#     restApp.config["TAAS_DOMAIN"])


# # df_celery_app = Celery("df_celery_app", broker='redis://100.96.243.122:13001/0',
# #                        backend='redis://100.96.243.122:13001/0')

# # Known issue use redis as broker, if set a future eta more than 1 hour, the task will be requeued and multiple same tasks would be triggered
# df_celery_app = Celery("df_celery_app", broker=CELERY_BROKER,
#                        backend='redis://cst.oraclecorp.com:13001/0')
# # df_celery_app.conf.update(
# #     broker_transport_options={
# #         "visibility_timeout": DEFAULT_BROKER_TIMEOUT_IN_SECONDS
# #     },
# #     result_backend_transport_options={
# #         'visibility_timeout': DEFAULT_BROKER_TIMEOUT_IN_SECONDS
# #     }
# # )


# DF_TEST_PORT_MAPPING = {
#     22: "ssh",
#     5900: "vncserver",
#     6900: "novnc",
#     9909: "frontlog"
# }


# ST_SP_PORT_MAPPING = {
#     22: "ssh",
#     5000: "app"
# }


# @df_celery_app.task
# def stop_df_test(execution_id, cst_env):
#     setRunTimeConfig(restApp, cst_env)
#     name_prefix = "df-exec"
#     pod_name = "{}-pod-{}".format(name_prefix, execution_id)
#     service_name = "{}-svc-{}".format(name_prefix, execution_id)

#     from api.database.mondb import MonDBHandler
#     from api.daos.dfTestDAO import DfTestDAO
#     df_dao = DfTestDAO(db_client=MonDBHandler(restApp))
#     aApiClient = kubeHandler.get_kube_client_inst()
#     api_instance = client.CoreV1Api(aApiClient)
#     app_api_instance = client.AppsV1Api(aApiClient)
#     stop_pod_and_service(api_instance, app_api_instance, execution_id,
#                          service_name, pod_name, is_terminate=True, df_dao=df_dao)


# def stop_pod_and_service(api_instance, app_api_instance, execution_id, service_name, pod_name, is_terminate=False, df_dao=None):
#     # Delete Service
#     try:
#         api_instance.delete_namespaced_service(
#             service_name, DEFAULT_K8S_NAMESPACE)
#     except ApiException as e:
#         logger.error(
#             "There is no service in k8s named as [{}]".format(service_name))

#     # Delete Deployment
#     try:
#         app_api_instance.delete_namespaced_deployment(
#             pod_name, DEFAULT_K8S_NAMESPACE)
#     except ApiException as e:
#         logger.error(
#             "There is no deployment in k8s named as [{}]".format(pod_name))

#     if is_terminate and df_dao:
#         logger.info(
#             "[exec_id:{}] The execution(docker farm test or short-term sp) will be killed".format(execution_id))
#         # df_dao.setTestStatus(execution_id, DFTestStatus.KILLED)
#         df_dao.upsertOneResource({
#             "test_status": DFTestStatus.KILLED.name,
#             "container_info.status": "Recycled"

#         }, {
#             "execution_id": execution_id
#         })

#         # Need to revoke celery task

#         celery_task_id = terminate_celery_task_by_id(
#             api_instance, execution_id)

#         if celery_task_id:
#             logger.info(
#                 "[exec_id:{}] The pod, docker container and celery task {} have been recycled/revoked".format(execution_id, celery_task_id))
#         else:
#             logger.error(
#                 "[exec_id:{}] There would be some issues when terminating celery task".format(execution_id))
#     else:
#         logger.info(
#             "[exec_id:{}] The pod and docker container is recycled".format(execution_id))

#         if df_dao:
#             df_dao.upsertOneResource({
#                 "container_info.status": "Recycled"
#             }, {
#                 "execution_id": execution_id
#             })


# def terminate_celery_task_by_id(api_instance, execution_id):
#     celery_worker_pod_list = api_instance.list_namespaced_pod(
#         DEFAULT_K8S_NAMESPACE, label_selector="component=celery-worker")

#     dockerfarm_celery_worker = list(
#         filter(lambda item: "dockerfarm" in item.metadata.name, celery_worker_pod_list.items))

#     if not dockerfarm_celery_worker or len(dockerfarm_celery_worker) <= 0:
#         logger.error(
#             "[exec_id:{}] When kill celery task, the dockerfarm test celery worker is not running in k8s".format(execution_id))
#         return None

#     celery_worker_pod_name = dockerfarm_celery_worker[0].metadata.name

#     res = kubeHandler.execute_pod_cmd_post(celery_worker_pod_name, [
#         "/bin/bash", "-c", "cd /celery_ws/taas-backend && celery inspect active -j"])

#     try:
#         res.index("{")
#     except ValueError:
#         logger.info("There is no any celery tasks running in k8s")
#         return None

#     # json_res = json.loads(res[(res.index("{")):].strip())
#     # Due to the celery upgrade and change to use rabbitmq, the response content format changed with command celery inspect active -j
#     json_res = json.loads(res[res.index("{"):(res.rindex("}")+1)].strip())

#     celery_worker_name = "celery@{}".format(celery_worker_pod_name)

#     celery_task_id = None

#     if celery_worker_name in json_res and json_res[celery_worker_name]:
#         for t in json_res[celery_worker_name]:
#             if "start_test_at_df" in t["name"] and execution_id in t["args"]:
#                 celery_task_id = t["id"]
#                 break

#     if not celery_task_id:
#         logger.info(
#             "There is no celery task is associated with exec_id: {}".format(execution_id))
#     else:
#         logger.info("The celery task[{}] is associated with exec_id: [{}]".format(
#             celery_task_id, execution_id))
#         res = kubeHandler.execute_pod_cmd_post(celery_worker_pod_name, [
#             "/bin/bash", "-c", "cd /celery_ws/taas-backend && celery control terminate SIGKILL {}".format(celery_task_id)])

#         if "terminate: {}".format(celery_task_id) in res:
#             logger.info("[exec_id: {}] The celery task {} has been terminated".format(
#                 execution_id, celery_task_id))
#         else:
#             logger.error("[exec_id: {}] The celery task {} hasn't been terminated successfully".format(
#                 execution_id, celery_task_id))

#     return celery_task_id


# @df_celery_app.task(acks_late=True)
# def start_test_at_df(svc, execution_id, payload, workflow_exec_id=None, task_name=None, src_from_new=True):
#     cst_env = payload["docker_config"]["env"]["CST_ENV"] if "CST_ENV" in payload["docker_config"][
#         "env"] and payload["docker_config"]["env"]["CST_ENV"] else "development"
#     setRunTimeConfig(restApp, cst_env)

#     logger.info("[exec_id: {}]The request is from {}".format(
#         execution_id, cst_env))
#     need_pre_install = True if not src_from_new else payload["docker_config"].get(
#         "need_pre_install", True)
#     logger.info(
#         "[exec_id: {}]Need to pre-install: {}".format(execution_id, need_pre_install))
#     pre_action_script = "/{}/{}{}".format(
#         restApp.config["ROOT_DIR_IN_CONTAINER"], "" if need_pre_install else "nsob_", DEFAULT_PRE_ACTION_FILE_NAME)
#     post_action_script = "/{}/{}{}".format(
#         restApp.config["ROOT_DIR_IN_CONTAINER"], "" if need_pre_install else "nsob_", DEFAULT_POST_ACTION_FILE_NAME)
#     logger.info(
#         "[exec_id: {}]The pre-install action file is: {}".format(execution_id, pre_action_script))

#     name_prefix = "df-st-sp" if payload["action"]["type"] == "RESTFUL" else "df-exec"
#     pod_name = "{}-pod-{}".format(name_prefix, execution_id)
#     container_name = "{}-con-{}".format(name_prefix, execution_id)
#     # deployment_name = "{}-deploy-{}".format(name_prefix, execution_id)
#     # service_name = "{}-svc-{}".format(name_prefix, execution_id)

#     from api.database.mondb import MonDBHandler
#     from api.daos.dfTestDAO import DfTestDAO

#     df_dao = DfTestDAO(db_client=MonDBHandler(restApp))

#     # record = df_dao.findAllResources({"execution_id": execution_id})
#     # logger.info(record)

#     aApiClient = kubeHandler.get_kube_client_inst()
#     api_instance = client.CoreV1Api(aApiClient)
#     app_api_instance = client.AppsV1Api(aApiClient)
#     using_lt_sp = False
#     service_name = None
#     real_pod_name = None
#     dict_ports = None

#     try:
#         if payload["action"]["type"] == "RESTFUL":
#             # If long-term SP is running and avaliable, will use long-term service instead of short-term one
#             svc_name = svc["service_name"] if src_from_new else svc["service_provider_name"]
#             res = api_instance.list_namespaced_service(DEFAULT_K8S_NAMESPACE)
#             long_term_sp_svc = list(
#                 filter(lambda item: item.metadata.name == "cst-lt-sp-svc-{}".format(svc_name.lower()), res.items))

#             if long_term_sp_svc and len(long_term_sp_svc) > 0:
#                 svc["host"] = restApp.config["TAAS_DOMAIN"]
#                 #svc["port"] = long_term_sp_svc[0].spec.ports[0].node_port
#                 p = [cp for cp in long_term_sp_svc[0].spec.ports if cp.port ==
#                      5000 and cp.node_port]
#                 svc["port"] = p[0].node_port if p and len(p) > 0 else -1
#                 using_lt_sp = True
#             else:
#                 (real_pod_name, dict_ports, service_name) = deploy_pod_and_service(api_instance,
#                                                                                    app_api_instance,
#                                                                                    execution_id,
#                                                                                    payload,
#                                                                                    pod_name,
#                                                                                    container_name,
#                                                                                    name_prefix,
#                                                                                    df_dao, None)
#                 using_lt_sp = False
#         else:
#             (real_pod_name, dict_ports, service_name) = deploy_pod_and_service(api_instance,
#                                                                                app_api_instance,
#                                                                                execution_id,
#                                                                                payload,
#                                                                                pod_name,
#                                                                                container_name,
#                                                                                name_prefix,
#                                                                                df_dao,
#                                                                                workflow_exec_id,
#                                                                                src_from_new,
#                                                                                need_pre_install)
#             using_lt_sp = False

#         if payload["action"]["type"] == "RESTFUL":
#             res = None
#             df_dao.setTestStatus(execution_id, DFTestStatus.TEST_IN_PROGRESS)
#             raw_method = payload["endpoint"].split()[0].lower()
#             endpoint = payload["endpoint"].split()[1]

#             if using_lt_sp:
#                 test_url = "http://{}:{}{}".format(
#                     svc["host"], svc["port"], endpoint)
#             else:
#                 nodes = api_instance.list_node(
#                     label_selector="pool=cst-test-executor")
#                 node_ip = list(filter(lambda x: x.type == 'InternalIP',
#                                       nodes.items[0].status.addresses))[0].address

#                 if raw_method.upper() not in ("GET", "POST", "DELETE", "PUT"):
#                     logger.error("The dockerfarm only accept GET|POST|DELETE")
#                     assert raw_method.upper() in (
#                         "GET", "POST", "DELETE", "PUT"), "The dockerfarm only accept GET|POST|DELETE"

#                 assert check_short_term_sp_deploy_status(
#                     api_instance, real_pod_name) is True, "The short term sp cannot be deployed with in 90 secondsF"

#                 test_url = "http://{}:{}{}".format(
#                     node_ip, dict_ports["5000"], endpoint)

#             if raw_method in ('delete', 'get'):
#                 res = getattr(requests, raw_method)(test_url)
#             elif raw_method in ('post', 'put'):
#                 header = payload["payload"]["header"] if "header" in payload["payload"] and payload["payload"]["header"] else {
#                 }

#                 header["Content-Type"] = "application/json"

#                 res = getattr(requests, raw_method)(test_url,
#                                                     headers=header,
#                                                     data=json.dumps(payload["payload"]))
#             ret_contents = res.content

#             ret_contents = ret_contents.decode(
#                 "utf-8") if ret_contents and isinstance(ret_contents, (bytes, bytearray)) else ret_contents

#             try:
#                 ret_contents = {
#                     "status": res.status_code,
#                     "details": json.loads(ret_contents)
#                 }
#             except Exception as e:
#                 ret_contents = {
#                     "status": res.status_code,
#                     "details": {"response_msg": ret_contents}
#                 }

#             logger.info("[exec_id:{}] The response of SP call is: {}".format(
#                 execution_id, ret_contents))

#             df_dao.upsertOneResource(
#                 {
#                     "test_status": DFTestStatus.ALL_COMPLETED.name,
#                     "sp_response": ret_contents
#                 },
#                 {"execution_id": execution_id})
#             return ret_contents
#         else:
#             # Start pre action
#             logger.info(
#                 "[exec_id:{}] The pre-action is started".format(execution_id))

#             pre_action_response = kubeHandler.execute_pod_cmd_post(
#                 real_pod_name, ["/bin/bash", "-c", "chmod +x {pcs} && sh {pcs} /{rootdir}".format(pcs=pre_action_script, rootdir=restApp.config["ROOT_DIR_IN_CONTAINER"])]) if src_from_new else kubeHandler.execute_pod_cmd_post(
#                 real_pod_name, ["/bin/bash", "-c", "chmod +x /sysdbtests/pre_action.sh && sh /sysdbtests/pre_action.sh"])

#             logger.info(
#                 "[exec_id:{}] Complete the pre actions with Response: \n{}".format(execution_id, pre_action_response))

#             time.sleep(10)

#             df_dao.setTestStatus(execution_id, DFTestStatus.TEST_IN_PROGRESS)

#             exec_command = payload["exec_cmd"].split() if "exec_cmd" in payload and payload["exec_cmd"] else [
#                 "/bin/bash", "-c", "chmod +x /sysdbtests/kick-off-test && sh /sysdbtests/kick-off-test >> /sysdbtests/testing.log"]

#             logger.info(
#                 "[exec_id:{}] The testing is started, and the command [\"{}\"] is running".format(execution_id, "\",\"".join(exec_command)))
#             exec_response = kubeHandler.execute_pod_cmd_post(
#                 real_pod_name, exec_command)

#             logger.info("[exec_id:{}] The testing response is {}".format(
#                 execution_id, exec_response))

#             logger.info(
#                 "[exec_id:{}] The testing is completed".format(execution_id))

#         workflow_exec_id = workflow_exec_id if workflow_exec_id else execution_id

#         # 1. generate tar.gz and upload to <wf_execution_id>/execution_id.tar.gz
#         # 2. user the restful api to generate report

#         post_action_command = [
#             "/bin/bash",
#             "-c",
#             "chmod +x {pac} && sh {pac} {oss} {wfid} {execid} {tkname} {wf_ep}".format(
#                 pac=post_action_script if src_from_new else "/sysdbtests/post_action.sh",
#                 oss=restApp.config["GENERIC_OSS_STORAGE_UPLOAD_ENDPOINT"],
#                 wfid=workflow_exec_id,
#                 execid=execution_id,
#                 tkname=task_name if task_name else "NULL",
#                 wf_ep=restApp.config["CST_TEST_ORCHESTRATION_ENDPOINT"])
#         ]

#         logger.info(
#             "[exec_id:{}] The metadata uploading is started, and the command [\"{}\"] is running".format(execution_id, "\",\"".join(post_action_command)))

#         post_action_response = kubeHandler.execute_pod_cmd_post(
#             real_pod_name, post_action_command)
#         logger.info("[exec_id:{}] The response of post action is {}".format(
#             execution_id, post_action_response))

#         test_result = {
#             "test_result.{}".format(s): 0 for s in DEFAULT_ALLURE_STATUS
#         }
#         test_result["test_result.total"] = 0

#         if restApp.config["CST_TEST_EVIDENCE_SYBOL"] not in post_action_response:
#             logger.info(
#                 "[exec_id:{}] There is no evidences generated inside container".format(execution_id))
#         else:
#             test_result_list = json.loads(post_action_response.split(
#                 restApp.config["CST_TEST_EVIDENCE_SYBOL"])[1])

#             cnt = Counter()
#             for r in test_result_list:
#                 cnt[r["status"]] += 1

#             test_result = {
#                 "test_result.{}".format(s): cnt[s] if s in cnt and cnt[s] else 0 for s in DEFAULT_ALLURE_STATUS
#             }
#             test_result["test_result.total"] = len(test_result_list)

#         (result, report_url) = generate_and_set_report(
#             df_dao, payload, workflow_exec_id, execution_id)

#         postSetTest(df_dao, workflow_exec_id,
#                     execution_id, test_result, report_url)

#     except Exception as e:
#         logger.error(
#             "[exec_id:{}] Exception when testing is in progress: {}\n".format(execution_id, e))

#         print(
#             "************* Traceback [exec_id: {}] *************".format(execution_id))
#         exc_type, exc_value, exc_traceback = sys.exc_info()
#         tb = traceback.format_exception(
#             exc_type, exc_value, exc_traceback)

#         tb_details = repr(tb)

#         print("[exec_id: {}] ".format(execution_id) +
#               "[exec_id: {}] ".format(execution_id).join(tb))

#         df_dao.upsertOneResource({
#             "test_status": DFTestStatus.ERROR.name,
#             "logs.details": tb_details if tb_details else str(e)
#         }, {
#             "execution_id": execution_id
#         })
#     finally:
#         if using_lt_sp is False and service_name:
#             df_test = df_dao.findAllResources(
#                 {"execution_id": execution_id})[0]
#             test_start_ms = df_test["createdInMS"]
#             exec_timeout = df_test["exec_timeout"]*60*1000

#             remaining_time = test_start_ms+exec_timeout-current_milli_time()

#             while remaining_time > 0:
#                 logger.info("[exec_id:{}] The pod will be recycled within {} ms".format(
#                     execution_id, remaining_time))
#                 time.sleep(10)
#                 remaining_time = test_start_ms+exec_timeout-current_milli_time()

#             stop_pod_and_service(api_instance, app_api_instance,
#                                  execution_id, service_name, pod_name, False, df_dao)
#             # # Delete Service
#             # try:
#             #     api_instance.delete_namespaced_service(
#             #         service_name, DEFAULT_K8S_NAMESPACE)
#             # except ApiException as e:
#             #     print("There is no service named as [{}]".format(service_name))

#             # # Delete Deployment
#             # try:
#             #     app_api_instance.delete_namespaced_deployment(
#             #         pod_name, DEFAULT_K8S_NAMESPACE)
#             # except ApiException as e:
#             #     print("There is no deployment named as [{}]".format(pod_name))

#             # logger.info(
#             #     "[exec_id:{}] The pod and docker container is recycled".format(execution_id))
#         else:
#             logger.info("[exec_id:{}] This call is served by long-term service provider".format(
#                 execution_id))
#     return "[exec_id:{}] Done".format(execution_id)


# def postSetTest(df_dao, workflow_exec_id, execution_id, test_result, report_url=None):
#     selector = {"execution_id": execution_id}
#     start_time = df_dao.findAllResources(selector)[0]["duration"]["start_time"]
#     end_time = dt.datetime.utcnow().strftime(DEFAULT_DATETIME_FORMAT)

#     start_time_in_ms = get_timestamp_from_date_str(start_time)
#     end_time_in_ms = get_timestamp_from_date_str(end_time)

#     # Check the result files uner
#     updator = {
#         "test_status": DFTestStatus.ALL_COMPLETED.name,
#         "report_url": report_url if report_url else "http://{}/service/reportgen/api/v1/reportId/{}".format(restApp.config["CST_REPORT_GEN_ENDPOINT"], workflow_exec_id),
#         "duration.end_time": end_time,
#         "duration.elapsed": (end_time_in_ms-start_time_in_ms),
#         "logs.stdout_path": "{}/df_testing_log/{}/{}/testing.log".format(restApp.config["GENERIC_OSS_STORAGE_DOWNLOAD_ENDPOINT"], workflow_exec_id, execution_id)
#     }

#     if test_result and len(test_result) > 0:
#         updator.update(test_result)

#         failed_cnt = test_result["test_result.failed"] if test_result["test_result.failed"] else 0
#         skipped_cnt = test_result["test_result.skipped"] if test_result["test_result.skipped"] else 0

#         if (failed_cnt and failed_cnt > 0) or (skipped_cnt and skipped_cnt > 0):
#             updator.update(
#                 {"logs.details": "The testing is completed, but with {} failed cases and {} skipped cases".format(failed_cnt, skipped_cnt)})
#     df_dao.upsertOneResource(updator, selector)

#     if workflow_exec_id:
#         pass
#         # update wf test_list
#         # update_testlist_result_payload = {
#         #     "wf_id": workflow_exec_id,
#         #     "test_exec_id": execution_id,
#         #     "test_result": test_result
#         # }
#         # update_testlist_result_url = '{}/cst-wf-api/v1/task/set_testresult'.format(
#         #     restApp.config["CST_TEST_ORCHESTRATION_ENDPOINT"])
#         # update_res = requests.post(update_testlist_result_url, headers={"Content-Type": "application/json"},
#         #                            data=json.dumps(update_testlist_result_payload))
#         # logger.info("[exec_id:{}] The test result has been set in wf's test_list[{}]".format(
#         #     execution_id, workflow_exec_id))


# def generate_and_set_report(df_dao, payload, workflow_exec_id, execution_id):
#     error_msg = None
#     generate_successfully = False
#     report_url = None
#     try:
#         if payload["action"]["type"] == "RESTFUL":
#             logger.info(
#                 "[exec_id:{}] Action to SP, will not generate report".format(execution_id))
#         else:
#             logger.info(
#                 "[exec_id:{}] Sending request to generate report".format(execution_id))
#             if "HTTP_PROXY" in os.environ:
#                 del os.environ['HTTP_PROXY']
#             if "http_proxy" in os.environ:
#                 del os.environ['http_proxy']
#             if "HTTPS_PROXY" in os.environ:
#                 del os.environ['HTTPS_PROXY']
#             if "https_proxy" in os.environ:
#                 del os.environ['https_proxy']

#             reportgen_url = "http://{}/service/reportgen/api/v1/reportgen".format(
#                 restApp.config["CST_REPORT_GEN_ENDPOINT"])

#             reportgen_payload = {
#                 "workflow_id": workflow_exec_id,
#                 "execution_id": execution_id
#             }

#             reportgen_res = requests.post(reportgen_url, headers={"Content-Type": "application/json"},
#                                           data=json.dumps(reportgen_payload))

#             if b'successfully' not in reportgen_res.content:
#                 error_msg = "[exec_id:{}] The report cannot complete the generate request at this time with response {}".format(execution_id,
#                                                                                                                                 reportgen_res.content)
#             else:
#                 check_report_url = "{}?reportId={}".format(
#                     reportgen_url, workflow_exec_id)

#                 report_check_res = json.loads(
#                     requests.get(check_report_url).content)

#                 if report_check_res and "status" in report_check_res and FINAL_REPORT_STATUS in report_check_res["status"]:
#                     logger.info(
#                         "[exec_id:{}] The report is generated successfully".format(execution_id))
#                     generate_successfully = True
#                     report_url = report_check_res["report_url"] if "report_url" in report_check_res and report_check_res["report_url"] else None
#                     # return report_check_res["report_url"] if "report_url" in report_check_res and report_check_res["report_url"] else None
#                 else:
#                     error_msg = "[exec_id:{}] The report is not really ready on server".format(
#                         execution_id)
#     except Exception as e:
#         error_msg = "[exec_id:{}] Hit some issue/s when generating report with: {}\n".format(
#             execution_id, e)
#     finally:
#         if not generate_successfully and error_msg:
#             logger.error(error_msg)
#             df_dao.upsertOneResource({
#                 "logs.details": error_msg
#             }, {
#                 "execution_id": execution_id
#             })
#         return (generate_successfully, report_url)


# def deploy_pod_and_service(api_instance, app_api_instance, execution_id, payload, pod_name, container_name, name_prefix, df_dao, workflow_exec_id=None, src_from_new=False, need_pre_install=True):
#     default_labels = {"df-test-executor": pod_name}
#     default_label_selector = "df-test-executor={}".format(pod_name)
#     deployment = create_deployment_object(
#         pod_name,
#         container_name,
#         payload["docker_config"]["docker_image"],
#         payload["docker_config"]["env"] if "env" in payload["docker_config"] and payload["docker_config"]["env"] else [],
#         src_from_new,
#         need_pre_install,
#         payload["action"],
#         labels=default_labels)

#     # Create k8s Deployment
#     logger.info(
#         "[exec_id:{}] Start to create deployment in k8s".format(execution_id))
#     deploy_resp = app_api_instance.create_namespaced_deployment(
#         body=deployment, namespace=DEFAULT_K8S_NAMESPACE)
#     # logger.debug("[exec_id:{}] The deployment created successfully with response {}".format(
#     #     execution_id, deploy_resp))

#     (podIsReady, real_pod_name, container_ports, container_host_ip) = check_pod_status(
#         api_instance, execution_id, pod_name, default_label_selector)

#     if not podIsReady:
#         err_msg = "[exec_id:{}] Cannot get the pod ready in running state within {} secs".format(
#             execution_id, DEFAULT_POD_TIMEOUT_IN_SECONDS)
#         logger.error(err_msg)
#         raise Exception(err_msg)

#     # Create Service for exposing the containerPorts
#     service_name = "{}-svc-{}".format(name_prefix, execution_id)
#     svc_ports, dict_ports = create_service_with_ports(
#         api_instance, execution_id, name_prefix, service_name, container_ports, default_labels)

#     update_container_info(df_dao, payload, execution_id,
#                           svc_ports, dict_ports, container_host_ip)
#     if workflow_exec_id:
#         set_runtime_url_payload = {
#             "wf_id": workflow_exec_id,
#             "test_exec_id": execution_id,
#             "runtime_log_url": "{}://{}:{}".format(("https" if "IS_SECURE" in restApp.config and restApp.config["IS_SECURE"] else "http"), restApp.config["TAAS_DOMAIN"], dict_ports["9909"])
#         }

#         set_log_url = '{}/cst-wf-api/v1/task/log'.format(
#             restApp.config["CST_TEST_ORCHESTRATION_ENDPOINT"])

#         res = requests.post(
#             set_log_url,
#             headers={"Content-Type": "application/json"},
#             data=json.dumps(set_runtime_url_payload))
#         logger.info("[exec_id:{}] Task's runtime_log has been set with response {}".format(
#             execution_id, res.content))

#     # Copy params into pod container
#     kv_params = payload["payload"]["kv_params"] if "kv_params" in payload[
#         "payload"] and payload["payload"]["kv_params"] else None

#     copy_params_to_docker(api_instance,
#                           execution_id,
#                           real_pod_name,
#                           test_params=payload["payload"],
#                           kv_params=kv_params,
#                           need_pre_install=need_pre_install)

#     return (real_pod_name, dict_ports, service_name)


# def check_short_term_sp_deploy_status(api_instance, real_pod_name):
#     watch = Watch()
#     start_time = current_milli_time()

#     for line in watch.stream(func=api_instance.read_namespaced_pod_log,
#                              name=real_pod_name,
#                              namespace=DEFAULT_K8S_NAMESPACE,
#                              follow=True):
#         if "* Running on" in line and current_milli_time() < start_time+DEFAULT_SP_DEPLOY_TIMEOUT:
#             return True

#     return False


# def update_container_info(df_dao, payload, execution_id, ports, dict_ports, container_host_ip):
#     action = payload["action"]
#     transformed_dict_port = {
#         ST_SP_PORT_MAPPING[int(k)]: v for k, v in dict_ports.items()
#     } if action["type"] == "RESTFUL" else {
#         DF_TEST_PORT_MAPPING[int(k)]: v for k, v in dict_ports.items()
#     }

#     container_info = {
#         # "container_ip": container_host_ip,
#         # Replace the Real IP with cst.oraclecorp.com
#         "container_ip": restApp.config["TAAS_DOMAIN"],
#         "ports": ports if ports and len(ports) > 0 else [],
#         "dict_ports": transformed_dict_port if transformed_dict_port else {},
#         "ssh_credential": "root/oracle",
#         "status": "Running"
#     }

#     protocol = "https" if "IS_SECURE" in restApp.config and restApp.config[
#         "IS_SECURE"] else "http"

#     updator = {"container_info": container_info} if action["type"] == 'RESTFUL' else {
#         "container_info": container_info,
#         "runtime_log_url": "{}://{}:{}".format(protocol, restApp.config["TAAS_DOMAIN"], dict_ports["9909"])
#     }

#     df_dao.upsertOneResource(
#         updator,
#         {"execution_id": execution_id}
#     )


# def create_service_with_ports(api_instance, execution_id, name_prefix, service_name, container_ports, labels):
#     try:
#         ports = [client.V1ServicePort(
#             name="{}-port-{}-{}".format(name_prefix,
#                                         execution_id, p.container_port),
#             port=p.container_port,
#             target_port=p.container_port
#         ) for p in container_ports]

#         create_svc_response = api_instance.create_namespaced_service(
#             DEFAULT_K8S_NAMESPACE,
#             body=client.V1Service(
#                 api_version="v1",
#                 kind="Service",
#                 metadata=client.V1ObjectMeta(name=service_name),
#                 spec=client.V1ServiceSpec(
#                     type="NodePort", ports=ports, selector=labels)
#             ))

#         ret_ports = ["{}:{}/{}".format(np.node_port, np.target_port, np.protocol)
#                      for np in create_svc_response.spec.ports]

#         logger.info(
#             "[exec_id:{}] The k8s service is created".format(execution_id))
#         return ret_ports, {str(np.target_port): np.node_port for np in create_svc_response.spec.ports}
#     except ApiException as e:
#         logger.error(
#             "Exception when calling CoreV1Api->get_namespaced_pod_exec: %s\n" % e)


# def check_pod_status(api_instance, execution_id, pod_name, label_selector):
#     start_time = current_milli_time()
#     watch = Watch()
#     real_pod_name = None

#     i = 1
#     for event in watch.stream(func=api_instance.list_namespaced_pod,
#                               namespace=DEFAULT_K8S_NAMESPACE,
#                               label_selector=label_selector,
#                               timeout_seconds=DEFAULT_POD_TIMEOUT_IN_SECONDS):

#         real_pod_name = event["object"].metadata.name

#         time.sleep(5)

#         logger.info("This is {} time to check pod status in [{}]".format(
#             i, event["object"].status.phase))

#         container_statuses = event["object"].status.container_statuses
#         if event["object"].status.phase == "Running" and container_statuses and isinstance(container_statuses, list) and len(container_statuses) > 0 and container_statuses[0] and container_statuses[0].ready:
#             watch.stop()
#             logger.info("[exec_id:{}] Spinning up your docker container elapsed {}ms".format(
#                 execution_id,
#                 (current_milli_time()-start_time)))
#             return True, real_pod_name, event["object"].spec.containers[0].ports, event["object"].status.host_ip
#         i += 1

#     return False, real_pod_name, [], None


# def copy_params_to_docker(api_instance, executionId, pod_name, namespace=DEFAULT_K8S_NAMESPACE, test_params=None, kv_params=None, need_pre_install=True):
#     logger.info(
#         "[exec_id:{}] Start copying params into container".format(executionId))
#     copy_command = ['tar', 'xvf', '-', '-C',
#                     DEFAULT_TEST_ROOT_DIR_IN_CONTAINER]
#     exec_response = stream(api_instance.connect_get_namespaced_pod_exec,
#                            pod_name,
#                            namespace,
#                            command=copy_command,
#                            stderr=True,
#                            stdin=True,
#                            stdout=True,
#                            tty=False,
#                            _preload_content=False)

#     # Copy test.properties for UI test
#     kv_params = "\n".join(kv_params) if kv_params and isinstance(
#         kv_params, list) and len(kv_params) > 0 else ""

#     with NamedTemporaryFile() as tmp_params, NamedTemporaryFile() as tmp_kv_params:
#         tmp_params.write(json.dumps(test_params).encode("utf-8"))
#         tmp_params.seek(0)

#         tmp_kv_params.write(kv_params.encode("utf-8"))
#         tmp_kv_params.seek(0)

#         with TemporaryFile() as tar_buffer:
#             with tarfile.open(fileobj=tar_buffer, mode='w') as tar:
#                 tar.add(tmp_params.name,
#                         arcname=DEFAULT_TEST_PARAMETERS_FILE_NAME)
#                 tar.add(tmp_kv_params.name,
#                         arcname=DEFAULT_TEST_KV_PARAMETERS_FILE_NAME)
#                 if need_pre_install:
#                     tar.add(DEFAULT_PRE_ACTION_FILE_NAME)
#                     tar.add(DEFAULT_POST_ACTION_FILE_NAME)
#                 tar.add(DEFAULT_CHANGE_ALLURE_METADATA_SCRIPT)
#                 # tar.add(DEFAULT_RUNTIME_LOG_LIB)

#             tar_buffer.seek(0)
#             commands = []
#             commands.append(tar_buffer.read())

#         while exec_response.is_open():
#             exec_response.update(timeout=1)
#             # if exec_response.peek_stdout():
#             #     logger.info("STDOUT: " .format(
#             #         exec_response.read_stdout()))
#             # if exec_response.peek_stderr():
#             #     logger.error("STDERR: " .format(
#             #         exec_response.read_stderr()))
#             if commands:
#                 c = commands.pop(0)
#                 exec_response.write_stdin(c.decode())
#             else:
#                 break
#         exec_response.close()
#     tmp_params.close()
#     logger.info(
#         "[exec_id:{}] Copied params into container".format(executionId))


# def create_deployment_object(
#         pod_name,
#         container_name,
#         docker_image,
#         docker_env,
#         src_from_new,
#         need_pre_install,
#         action,
#         labels):

#     if docker_env:
#         docker_env["NO_PROXY"] = "objectstorage.us-phoenix-1.oraclecloud.com,artifacthub-ui.oraclecorp.com,alm.oraclecorp.com,cst.oraclecorp.com,127.0.0.1"

#     container_ports = [client.V1ContainerPort(name=v, container_port=k, protocol="TCP") for k, v in ST_SP_PORT_MAPPING.items()] if action["type"] == "RESTFUL" else [
#         client.V1ContainerPort(name=v, container_port=k, protocol="TCP") for k, v in DF_TEST_PORT_MAPPING.items()]
#     # [
#     #     client.V1ContainerPort(name="ssh", container_port=22, protocol="TCP"),
#     #     client.V1ContainerPort(
#     #         name="frontlog", container_port=9909, protocol="TCP"),
#     #     client.V1ContainerPort(
#     #         name="vncserver", container_port=5900, protocol="TCP"),
#     #     client.V1ContainerPort(
#     #         name="novnc", container_port=6900, protocol="TCP")
#     # ]

#     container = client.V1Container(
#         name=container_name,
#         image=docker_image,
#         image_pull_policy="Always",
#         ports=container_ports,
#         env=[client.V1EnvVar(k, str(v))
#              for k, v in docker_env.items()] if docker_env else [],
#         resources=client.V1ResourceRequirements(
#             requests={"cpu": "500m", "memory": "2Gi"},
#             limits={"cpu": "1000m", "memory": "4Gi"}
#         ),
#         volume_mounts=[
#             client.V1VolumeMount(
#                 name="{}-tool-mount".format(pod_name),
#                 mount_path="{}/tools".format(
#                     DEFAULT_TEST_ROOT_DIR_IN_CONTAINER),
#             ),
#             client.V1VolumeMount(
#                 name="{}-mvn-mount".format(pod_name),
#                 mount_path="{}/maven/repository".format(
#                     DEFAULT_TEST_ROOT_DIR_IN_CONTAINER) if src_from_new else "{}/repository/maven".format(
#                     DEFAULT_TEST_ROOT_DIR_IN_CONTAINER),
#             ),
#             client.V1VolumeMount(
#                 name="dshm",
#                 mount_path="/dev/shm"
#             )
#         ] if need_pre_install else [
#             client.V1VolumeMount(
#                 name="{}-mvn-mount".format(pod_name),
#                 mount_path="{}/maven/repository".format(
#                     DEFAULT_TEST_ROOT_DIR_IN_CONTAINER),
#             ),
#             client.V1VolumeMount(
#                 name="dshm",
#                 mount_path="/dev/shm"
#             )
#         ]
#     )

#     pod_template = client.V1PodTemplateSpec(
#         metadata=client.V1ObjectMeta(labels=labels),
#         spec=client.V1PodSpec(
#             containers=[container],
#             volumes=[
#                 client.V1Volume(
#                     name="{}-tool-mount".format(pod_name),
#                     host_path=client.V1HostPathVolumeSource(
#                         path="/scratch/tools", type="DirectoryOrCreate")
#                 ),
#                 client.V1Volume(
#                     name="{}-mvn-mount".format(pod_name),
#                     host_path=client.V1HostPathVolumeSource(
#                         path="/scratch/repository/maven", type="DirectoryOrCreate")
#                 ),
#                 client.V1Volume(
#                     name="dshm",
#                     empty_dir=client.V1EmptyDirVolumeSource(medium="Memory")
#                 )
#             ],
#             node_selector=DEFAULT_TEST_EXECUTOR_NODE_SELECTOR)
#     )

#     deployment = client.V1Deployment(
#         api_version="apps/v1",
#         kind="Deployment",
#         metadata=client.V1ObjectMeta(name=pod_name, labels=labels),
#         spec=client.V1DeploymentSpec(
#             replicas=1,
#             template=pod_template,
#             selector={"matchLabels": {
#                 "df-test-executor": pod_name}}
#         ))

#     return deployment
