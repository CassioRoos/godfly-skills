# Infrastructure operations

Apply [Safe Ops](../SKILL.md) to the named cluster, account, region and
namespace. Print the active context before any write (`kubectl config
current-context`, `aws sts get-caller-identity`, `gcloud config list`). A default
context is not a named target.

## Reads (L1)

Bound logs and events by time and count. `docker inspect`, `terraform show`,
`terraform state pull`, and Secret or ConfigMap YAML can expose credentials.
Select the fields you need and redact them.

## Docker

- `docker build` and `docker compose up` run code and change local state. They
  are L2 actions, not previews.
- Before a push (L3), show the image ID, tag and registry, and say whether the
  tag already exists there. Record the digest it replaces.
- `docker system prune -a` (L4) has no dry run. Show `docker system df` and list
  the stopped containers and unused images first. Adding `--volumes` deletes data.

## Kubernetes

Check whether a GitOps controller or operator owns the resource. If one does,
change its source: the controller reverts direct edits.

- **Apply (L3).** Run `kubectl diff -f <manifest>`, then
  `kubectl apply --dry-run=server -f <manifest>`. Apply, then wait on
  `kubectl rollout status`.
- **Scale (L3).** Record the current replica count. Check for an autoscaler,
  which overrides manual scaling.
- **Roll back (L3).** Read `kubectl rollout history`, then run
  `kubectl rollout undo deployment/<name> -n <namespace> --to-revision=<n>`. This
  restores the pod template only, not ConfigMaps, Secrets or data.
- **Delete (L4).** List dependents and owned objects first. The original source
  manifest is the best recovery. Without it, export a copy that can be re-applied:

  ```bash
  umask 077; mkdir -p ~/.safe-ops-backups
  BACKUP=$(mktemp -d ~/.safe-ops-backups/k8s-XXXXXX)
  kubectl get <resource> <name> -n <namespace> -o json \
    | jq 'del(.metadata.resourceVersion, .metadata.uid, .metadata.creationTimestamp,
              .metadata.generation, .metadata.managedFields, .status)' \
    > "$BACKUP/<name>.json"
  # Prove it restores before deleting. The namespace must exist.
  kubectl create --dry-run=client -f "$BACKUP/<name>.json"
  ```

  A manifest does not back up data. Check each volume claim's reclaim policy and
  confirm a tested snapshot before deleting anything stateful. Deleting a
  namespace or custom resource definition deletes everything inside it.

## Terraform

- **Plan, then apply that plan (L3).** `terraform plan -out=tfplan`, read every
  destroy and replace, then `terraform apply tfplan`. Applying without the saved
  plan can apply something nobody reviewed.
- **Destroy or replace (L4).** Preview with `terraform plan -destroy -out=tfplan`.
  Name what cannot be recreated: data, addresses, keys.
- **Roll back.** Revert the configuration in Git, then plan and apply again. Old
  state does not restore infrastructure. State only records what exists, and
  Terraform refuses to push an older version of it. `terraform state push -force`
  is L4, for repairing damaged state only.
- State and saved plans can hold secrets in plain text. Keep copies in a private
  directory outside the repository.

## Read back

Confirm the outcome from the system itself: running image digest, ready replicas,
or a new plan that shows no changes. A successful command only proves that the
request was accepted.
