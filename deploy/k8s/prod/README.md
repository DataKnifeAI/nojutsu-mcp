# nprd/prd apply for Nojutsu MCP. ClusterIP only.

Copy the Harbor pull secret (do not commit it):

```
kubectl --context nprd-apps -n hermes get secret harbor-registry-secret -o json \
  | python3 -c 'import json,sys; d=json.load(sys.stdin); d["metadata"]={"name":"harbor-registry-secret","namespace":"mcp-servers"}; d.pop("resourceVersion",None); d.pop("uid",None); d.pop("creationTimestamp",None); print(json.dumps(d))' \
  | kubectl --context nprd-apps apply -f -
kubectl --context nprd-apps apply -f deploy/k8s/prod/nojutsu-mcp.yaml
```

Then set the image to the Harbor 8-hex from GitLab publish.
