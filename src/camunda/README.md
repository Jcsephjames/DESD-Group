# Camunda development environment

The Task 1 demo runs both workflows on Camunda 8.8.44, which includes Tasklist
and Operate. Elasticsearch 8.17.10 stores Camunda's secondary data. Python
workers use the Camunda REST API, a separate PostgreSQL marketplace database
and a mock certification service.

## Start the demo

From the repository root, with Docker running:

```sh
docker compose up -d --build camunda-deploy workers
docker compose ps --all camunda-deploy
docker compose logs --tail=100 camunda-deploy
```

This starts all workflow dependencies and deploys the two executable BPMN
files and their forms. Wait for `camunda-deploy` to show **Exited (0)** before
starting a process. If it is still running, check again in a few seconds. If
it exits with an error, check the deployment logs. The first run can take
several minutes.

Open [Tasklist](http://localhost:8088/tasklist) or
[Operate](http://localhost:8088/operate) and sign in with `demo` / `demo`.
On a fresh database, [create a demo producer](../database/README.md#demo-producer-for-f1)
and keep the numeric ID printed by the command. Both workflows use that ID.

In Tasklist, start workflows from [**Processes**](https://docs.camunda.io/docs/8.8/components/tasklist/userguide/starting-processes/).
For a follow-up task, open **Tasks**. If it is unassigned, select **Unassigned**
and click **Assign to me** before completing it.
[Camunda 8.8 task management](https://docs.camunda.io/docs/8.8/components/tasklist/userguide/managing-tasks/)

## Run F1

1. Start **New Product Submission, Validation and Publication (F1)**, process
   ID `F1_ProductSubmission`. Use this ID to distinguish it from earlier
   deployments in the same Camunda environment.
2. In **Enter Product Details**, use your demo producer ID and a new
   **Submission Key**. Enter the listing details, including a description and
   availability dates. For a basic run, leave **Organic Status** unchecked.
   To exercise the mock certificate check, select **Organic Status** and use
   `BIO-123` to pass or `ABC-123` to trigger a correction.
3. If **Correct Product Details** appears, fix the flagged fields and resubmit
   with the same submission key.
4. Open **View Publication Confirmation** to see the listing name and product
   ID. Complete the task to acknowledge publication and finish the instance.

During a certification outage, **View Pending Verification** appears while
the workflow retries every 30 seconds. You can complete the notice while the
retry continues. Once verification returns a result, the workflow closes any
open notice and continues to publication or correction.
[Certification outage walkthrough](../certification/README.md)

## Run F2 stock and seasonal updates

1. Start **Product and Seasonal Availability Management (F2)**, process
   ID `Process_F2SinglePool`.
2. In **Request Product Names (Enter Producer ID)**, enter the producer ID used
   in F1. The workflow ends at **No products** if that producer has no published
   listings.
3. In **Select Specific Product to Update from List**, choose a listing from
   **Published product**. The dropdown includes published listings across all
   stock levels and seasons.
4. In **Update Stock and Seasonal Product Information**, edit the prefilled
   **Stock quantity** and availability dates. To demonstrate the correction
   loop, submit an end date before the start date. Open **Correct Stock /
   Seasonal Details**, fix the date and resubmit.
5. In Operate, confirm that the instance reaches **Stock / Seasonal Update
   Completed**. To view the saved values in Tasklist, start F2 again and select
   the same listing.

The manually entered producer ID is for the local demo. Integrating producer
identity with marketplace accounts is Task 2 work.

## Processes and forms

The deployer uploads the BPMN files in [`deployments.txt`](deployments.txt)
and the `.form` files in [`form_files`](form_files/) and [`bpmn_files`](bpmn_files/)
in one request. Both operational workflows use one pool with Producer and
Marketplace lanes. The strategic BPMN is included in the repository for
reference. [Current and earlier BPMN diagrams](../../Task1FinalSubmission.md#bpmn-models)

When editing a form, save its `.form` export under `form_files` and use the same
form ID in the BPMN user task. After a BPMN or form change, redeploy and start a
fresh process instance. Existing instances keep their deployed process version.

```sh
docker compose run --rm camunda-deploy
```

After editing Python worker code, run `docker compose restart workers` to reload
it. Rebuild the worker image if you change its dependencies.

## Inspect and stop

```sh
docker compose ps --all camunda-deploy camunda elasticsearch database certification workers
docker compose logs --tail=100 camunda-deploy camunda workers
docker compose down
```

Use Operate to inspect workflow progress and incidents. `docker compose down`
preserves the named PostgreSQL, Camunda and Elasticsearch volumes. Adding
`--volumes` deletes the stored marketplace records and workflow history.

The REST API listens at `http://localhost:8088/v2` and gRPC at
`localhost:26500`. Container addresses are `http://camunda:8080/v2` and
`camunda:26500`. The local setup uses the demo browser account and disables API
authentication and authorization. Published ports bind to loopback.

[Camunda 8.8 Docker Compose distribution used as a reference](https://github.com/camunda/camunda-distributions/tree/80ebf43/docker-compose/versions/camunda-8.8)
