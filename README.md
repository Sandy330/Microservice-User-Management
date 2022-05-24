# How to use
Change all XXX_DOMAIN in yaml under base
change the BACKEND_DOMAIN's value with YOUR_IP_ADDRESS
```bash
vim base/ui/ui-deployment.yaml
```
change the ZTGG_DOMAIN's value with YOUR_IP_ADDRESS
```bash
vim base/backend/backend-deployment.yaml
```



Kustomization merged yaml file into ztggdemo.yaml
```bash
kubectl kustomize base > ztggdemo.yaml
```

Apply all resources with ztggdemo.yaml
```bash
kubectl apply -f ztggdemo.yaml
```
