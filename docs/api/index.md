# Overview

Source: [https://docs.dreadnode.io/api/](https://docs.dreadnode.io/api/)

<a id="_top"></a>

<a id="overview"></a>

## API 0.1.0

Information

- OpenAPI version: `3.1.0`

<a id="operations"></a>

## Operations

GET

[/api/v1/](operations/root/index.md)

GET

[/api/v1/config](operations/get_config/index.md)

GET

[/api/v1/health](operations/health_check/index.md)

GET

[/api/v1/third-party-notices](operations/get_third_party_notices/index.md)

POST

[/api/v1/auth/account-setup](operations/account_setup/index.md)

POST

[/api/v1/auth/device/code](operations/generate_device_code/index.md)

GET

[/api/v1/auth/device/code/{device\_code}](operations/get_device_code/index.md)

POST

[/api/v1/auth/device/token](operations/exchange_device_code/index.md)

POST

[/api/v1/auth/device/verify/{user\_code}](operations/verify_user_code/index.md)

POST

[/api/v1/auth/email/resend-verification](operations/resend_verification_by_email/index.md)

POST

[/api/v1/auth/email/send-verification](operations/send_verification_email/index.md)

GET

[/api/v1/auth/email/verify](operations/verify_email/index.md)

POST

[/api/v1/auth/forgot-password](operations/forgot_password/index.md)

POST

[/api/v1/auth/login](operations/login/index.md)

POST

[/api/v1/auth/logout](operations/logout/index.md)

GET

[/api/v1/auth/mfa](operations/get_mfa_status/index.md)

GET

[/api/v1/auth/mfa/audit](operations/list_my_mfa_audit_events/index.md)

POST

[/api/v1/auth/mfa/challenge](operations/complete_mfa_challenge/index.md)

POST

[/api/v1/auth/mfa/disable](operations/disable_mfa/index.md)

POST

[/api/v1/auth/mfa/enroll](operations/start_mfa_enrollment/index.md)

POST

[/api/v1/auth/mfa/enroll/verify](operations/verify_mfa_enrollment/index.md)

GET

[/api/v1/auth/providers](operations/get_providers/index.md)

POST

[/api/v1/auth/refresh](operations/refresh_token/index.md)

POST

[/api/v1/auth/reset-password](operations/reset_password/index.md)

POST

[/api/v1/auth/signup](operations/signup/index.md)

GET

[/api/v1/auth/signup/consent](operations/get_signup_consent_treatment/index.md)

POST

[/api/v1/feedback](operations/submit_feedback/index.md)

GET

[/api/v1/inference](operations/list_system_models/index.md)

GET

[/api/v1/inference/catalog](operations/list_catalog_models/index.md)

GET

[/api/v1/inference/catalog/{provider}/{model\_id}](operations/get_catalog_model/index.md)

POST

[/api/v1/inference/validate](operations/validate_model/index.md)

POST

[/api/v1/org/{org}/inference/keys](operations/provision_inference_key/index.md)

GET

[/api/v1/invitations/me](operations/list_my_pending_invitations/index.md)

GET

[/api/v1/invitations/{invitation\_id}](operations/get_invitation_details/index.md)

POST

[/api/v1/invitations/{invitation\_id}/respond](operations/respond_to_invitation/index.md)

GET

[/api/v1/org/{org}](operations/get_org/index.md)

PATCH

[/api/v1/org/{org}](operations/update_org/index.md)

GET

[/api/v1/org/{org}/avatar](operations/get_org_avatar/index.md)

POST

[/api/v1/org/{org}/avatar](operations/upload_org_avatar/index.md)

DELETE

[/api/v1/org/{org}/avatar](operations/delete_org_avatar/index.md)

GET

[/api/v1/org/{org}/invitations](operations/list_organization_invitations/index.md)

POST

[/api/v1/org/{org}/invitations](operations/invite_to_organization/index.md)

DELETE

[/api/v1/org/{org}/invitations/{invitation\_id}](operations/cancel_organization_invitation/index.md)

GET

[/api/v1/org/{org}/members](operations/list_organization_members/index.md)

PUT

[/api/v1/org/{org}/members/{user\_id}](operations/update_organization_member/index.md)

DELETE

[/api/v1/org/{org}/members/{user\_id}](operations/remove_organization_member/index.md)

GET

[/api/v1/org/{org}/members/{user\_id}/model-access](operations/get_organization_member_model_access/index.md)

PUT

[/api/v1/org/{org}/members/{user\_id}/model-access](operations/update_organization_member_model_access/index.md)

GET

[/api/v1/org/{org}/model-access/available-models](operations/list_available_member_model_access_models/index.md)

GET

[/api/v1/org/{org}/teams](operations/list_organization_teams/index.md)

GET

[/api/v1/org/{org}/ws](operations/list_organization_workspaces/index.md)

GET

[/api/v1/org/{org}/builds](operations/list_builds/index.md)

POST

[/api/v1/org/{org}/builds](operations/create_build/index.md)

GET

[/api/v1/org/{org}/builds/{build\_id}](operations/get_build/index.md)

DELETE

[/api/v1/org/{org}/builds/{build\_id}](operations/delete_build/index.md)

PATCH

[/api/v1/org/{org}/builds/{build\_id}](operations/update_build/index.md)

GET

[/api/v1/org/{org}/capabilities](operations/list_artifacts/index.md)

GET

[/api/v1/org/{org}/capabilities/facets](operations/get_capability_facets/index.md)

GET

[/api/v1/org/{org}/capabilities/{name}](operations/get_artifact_latest/index.md)

GET

[/api/v1/org/{org}/capabilities/{name}/readme](operations/get_artifact_readme_latest/index.md)

GET

[/api/v1/org/{org}/capabilities/{name}/versions](operations/list_versions/index.md)

PATCH

[/api/v1/org/{org}/capabilities/{name}/visibility](operations/update_capability_visibility/index.md)

GET

[/api/v1/org/{org}/capabilities/{name}/{version}](operations/get_artifact_detail/index.md)

DELETE

[/api/v1/org/{org}/capabilities/{name}/{version}](operations/delete_artifact/index.md)

GET

[/api/v1/org/{org}/capabilities/{name}/{version}/bundle](operations/get_artifact_bundle/index.md)

GET

[/api/v1/org/{org}/capabilities/{name}/{version}/files/{file\_path}](operations/get_artifact_file/index.md)

GET

[/api/v1/org/{org}/capabilities/{name}/{version}/readme](operations/get_artifact_readme/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/runtimes/{runtime\_id}/capabilities](operations/list_runtime_capabilities/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/runtimes/{runtime\_id}/capabilities](operations/install_runtime_capability/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/runtimes/{runtime\_id}/capabilities/resolved](operations/get_resolved_runtime_capabilities/index.md)

DELETE

[/api/v1/org/{org}/ws/{workspace}/runtimes/{runtime\_id}/capabilities/{binding\_id}](operations/remove_runtime_capability/index.md)

PATCH

[/api/v1/org/{org}/ws/{workspace}/runtimes/{runtime\_id}/capabilities/{binding\_id}](operations/update_runtime_capability/index.md)

GET

[/api/v1/org/{org}/credits](operations/get_credit_balance/index.md)

GET

[/api/v1/org/{org}/credits/auto-refill](operations/get_auto_refill_config/index.md)

PUT

[/api/v1/org/{org}/credits/auto-refill](operations/configure_auto_refill/index.md)

DELETE

[/api/v1/org/{org}/credits/auto-refill](operations/disable_auto_refill/index.md)

POST

[/api/v1/org/{org}/credits/checkout](operations/create_checkout_session/index.md)

GET

[/api/v1/org/{org}/credits/inference-usage](operations/get_inference_usage/index.md)

GET

[/api/v1/org/{org}/credits/member-cap](operations/get_member_credit_cap/index.md)

PUT

[/api/v1/org/{org}/credits/member-cap](operations/set_member_credit_cap/index.md)

DELETE

[/api/v1/org/{org}/credits/member-cap](operations/remove_member_credit_cap/index.md)

GET

[/api/v1/org/{org}/credits/member-limits](operations/list_member_limits/index.md)

PUT

[/api/v1/org/{org}/credits/member-limits/{user\_id}](operations/set_member_limit/index.md)

DELETE

[/api/v1/org/{org}/credits/member-limits/{user\_id}](operations/remove_member_limit/index.md)

GET

[/api/v1/org/{org}/credits/payment-method](operations/get_payment_method/index.md)

GET

[/api/v1/org/{org}/credits/price](operations/get_credits_price/index.md)

GET

[/api/v1/org/{org}/credits/transactions](operations/list_credit_transactions/index.md)

GET

[/api/v1/org/{org}/credits/transactions/{transaction\_id}/receipt](operations/get_credit_transaction_receipt/index.md)

GET

[/api/v1/org/{org}/credits/usage](operations/get_usage_breakdown/index.md)

GET

[/api/v1/org/{org}/credits/web-search-usage](operations/get_web_search_usage/index.md)

GET

[/api/v1/org/{org}/datasets](operations/list_datasets/index.md)

GET

[/api/v1/org/{org}/datasets/activity](operations/list_dataset_activity/index.md)

GET

[/api/v1/org/{org}/datasets/facets](operations/get_dataset_facets/index.md)

GET

[/api/v1/org/{org}/datasets/{name}](operations/get_dataset_latest/index.md)

GET

[/api/v1/org/{org}/datasets/{name}/versions](operations/list_dataset_versions/index.md)

PATCH

[/api/v1/org/{org}/datasets/{name}/visibility](operations/update_dataset_visibility/index.md)

GET

[/api/v1/org/{org}/datasets/{name}/{version}](operations/get_dataset_detail/index.md)

DELETE

[/api/v1/org/{org}/datasets/{name}/{version}](operations/delete_dataset/index.md)

POST

[/api/v1/org/{org}/datasets/{name}/{version}/download](operations/initiate_download/index.md)

GET

[/api/v1/org/{org}/downloads/{download\_id}](operations/get_download_status/index.md)

GET

[/api/v1/org/{org}/downloads/models/{download\_id}](operations/get_model_download_status/index.md)

GET

[/api/v1/org/{org}/models](operations/list_models/index.md)

GET

[/api/v1/org/{org}/models/activity](operations/list_model_activity/index.md)

GET

[/api/v1/org/{org}/models/facets](operations/get_model_facets/index.md)

GET

[/api/v1/org/{org}/models/{name}](operations/get_model_latest/index.md)

GET

[/api/v1/org/{org}/models/{name}/compare](operations/compare_model_versions/index.md)

GET

[/api/v1/org/{org}/models/{name}/versions](operations/list_model_versions/index.md)

PATCH

[/api/v1/org/{org}/models/{name}/visibility](operations/update_model_visibility/index.md)

GET

[/api/v1/org/{org}/models/{name}/{version}](operations/get_model_detail/index.md)

DELETE

[/api/v1/org/{org}/models/{name}/{version}](operations/delete_model/index.md)

POST

[/api/v1/org/{org}/models/{name}/{version}/aliases](operations/set_model_alias/index.md)

DELETE

[/api/v1/org/{org}/models/{name}/{version}/aliases/{alias}](operations/remove_model_alias/index.md)

POST

[/api/v1/org/{org}/models/{name}/{version}/download](operations/initiate_model_download/index.md)

PUT

[/api/v1/org/{org}/models/{name}/{version}/metrics](operations/update_model_metrics/index.md)

GET

[/api/v1/org/{org}/integrations/actions](operations/list_org_actions/index.md)

GET

[/api/v1/org/{org}/integrations/connections](operations/list_connections/index.md)

POST

[/api/v1/org/{org}/integrations/connections](operations/create_connection/index.md)

GET

[/api/v1/org/{org}/integrations/connections/{connection\_id}](operations/get_connection/index.md)

PUT

[/api/v1/org/{org}/integrations/connections/{connection\_id}](operations/update_connection/index.md)

DELETE

[/api/v1/org/{org}/integrations/connections/{connection\_id}](operations/delete_connection/index.md)

POST

[/api/v1/org/{org}/integrations/connections/{connection\_id}/test](operations/test_connection/index.md)

GET

[/api/v1/org/{org}/integrations/submissions](operations/list_org_submission_audit/index.md)

GET

[/api/v1/org/{org}/integrations/submissions/{submission\_id}](operations/get_org_submission_audit/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/projects/{project}/item-submission-actions](operations/list_actions/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/projects/{project}/item-submission-actions](operations/create_action/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/projects/{project}/item-submission-actions/{action\_id}](operations/get_action/index.md)

PUT

[/api/v1/org/{org}/ws/{workspace}/projects/{project}/item-submission-actions/{action\_id}](operations/update_action/index.md)

DELETE

[/api/v1/org/{org}/ws/{workspace}/projects/{project}/item-submission-actions/{action\_id}](operations/delete_action/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/projects/{project}/item-submission-stages](operations/list_stages/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/projects/{project}/item-submission-stages/bulk/preview](operations/bulk_preview_submissions/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/projects/{project}/item-submission-stages/bulk/submit](operations/bulk_execute_submissions/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/projects/{project}/item-submission-stages/{stage\_id}](operations/get_stage/index.md)

PATCH

[/api/v1/org/{org}/ws/{workspace}/projects/{project}/item-submission-stages/{stage\_id}](operations/update_stage/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/projects/{project}/item-submission-stages/{stage\_id}/dismiss](operations/dismiss_stage/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/projects/{project}/items/{item\_id}/submission-stages](operations/create_stage/index.md)

GET

[/api/v1/org/{org}/integrations/slack](operations/get_slack_connection/index.md)

PUT

[/api/v1/org/{org}/integrations/slack](operations/connect_slack/index.md)

DELETE

[/api/v1/org/{org}/integrations/slack](operations/disconnect_slack/index.md)

GET

[/api/v1/org/{org}/integrations/slack/manifest](operations/get_slack_manifest/index.md)

PUT

[/api/v1/org/{org}/integrations/slack/settings](operations/update_slack_settings/index.md)

GET

[/api/v1/org/{org}/integrations/slack/users](operations/list_slack_users/index.md)

GET

[/api/v1/org/{org}/item-types](operations/list_organization_item_types/index.md)

GET

[/api/v1/org/{org}/item-types/{identifier}](operations/get_organization_item_type/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/projects/{project}/item-types](operations/list_project_item_types/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/projects/{project}/item-types/{identifier}](operations/get_project_item_type/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/projects/{project}/item-types/{identifier}/versions/{version\_id}](operations/get_project_item_type_version/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/projects/{project}/items](operations/list_items/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/projects/{project}/items](operations/create_item/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/projects/{project}/items/access](operations/get_item_access/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/projects/{project}/items/bulk-update](operations/bulk_update_items/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/projects/{project}/items/export](operations/export_items/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/projects/{project}/items/facets](operations/get_item_facets/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/projects/{project}/items/rebuild](operations/rebuild_items/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/projects/{project}/items/schemas](operations/item_schemas/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/projects/{project}/items/summary](operations/item_summary/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/projects/{project}/items/types](operations/list_item_types/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/projects/{project}/items/{item\_id}](operations/get_item/index.md)

DELETE

[/api/v1/org/{org}/ws/{workspace}/projects/{project}/items/{item\_id}](operations/delete_item/index.md)

PATCH

[/api/v1/org/{org}/ws/{workspace}/projects/{project}/items/{item\_id}](operations/update_item/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/projects/{project}/items/{item\_id}/events](operations/list_item_events/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/projects/{project}/items/{item\_id}/links](operations/list_item_links/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/projects/{project}/items/{item\_id}/links](operations/create_item_link/index.md)

DELETE

[/api/v1/org/{org}/ws/{workspace}/projects/{project}/items/{item\_id}/links/{link\_id}](operations/delete_item_link/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/projects/{project}/items/{item\_id}/submissions](operations/list_submissions/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/projects/{project}/items/{item\_id}/submissions/{action\_id}/execute](operations/execute_submission/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/projects/{project}/items/{item\_id}/submissions/{action\_id}/preview](operations/preview_submission/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/projects/{project}/items/{item\_id}/submissions/{submission\_id}](operations/get_submission/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/sessions/{session\_id}/items](operations/list_session_items/index.md)

POST

[/api/v1/org/{org}/otel/traces](operations/push_traces/index.md)

GET

[/api/v1/org/{org}/projects](operations/list_organization_projects/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/projects](operations/list_projects/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/projects](operations/create_project/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/projects/{project}](operations/get_org_project/index.md)

DELETE

[/api/v1/org/{org}/ws/{workspace}/projects/{project}](operations/delete_org_project/index.md)

PATCH

[/api/v1/org/{org}/ws/{workspace}/projects/{project}](operations/update_org_project/index.md)

GET

[/api/v1/org/{org}/sandboxes](operations/list_sandboxes/index.md)

GET

[/api/v1/org/{org}/sandboxes/facets](operations/get_sandbox_facets/index.md)

GET

[/api/v1/org/{org}/sandboxes/usage](operations/get_usage/index.md)

GET

[/api/v1/org/{org}/sandboxes/{sandbox\_id}](operations/get_sandbox/index.md)

DELETE

[/api/v1/org/{org}/sandboxes/{sandbox\_id}](operations/delete_sandbox/index.md)

GET

[/api/v1/org/{org}/sandboxes/{sandbox\_id}/logs](operations/get_sandbox_logs/index.md)

GET

[/api/v1/org/{org}/task-sets](operations/list_task_sets/index.md)

POST

[/api/v1/org/{org}/task-sets](operations/create_task_set/index.md)

GET

[/api/v1/org/{org}/task-sets/facets](operations/get_task_set_facets/index.md)

GET

[/api/v1/org/{org}/task-sets/{name}](operations/get_task_set/index.md)

PUT

[/api/v1/org/{org}/task-sets/{name}](operations/update_task_set/index.md)

DELETE

[/api/v1/org/{org}/task-sets/{name}](operations/delete_task_set/index.md)

PATCH

[/api/v1/org/{org}/task-sets/{name}/visibility](operations/update_task_set_visibility/index.md)

GET

[/api/v1/org/{org}/tasks](operations/list_tasks/index.md)

GET

[/api/v1/org/{org}/tasks/facets](operations/get_task_facets/index.md)

GET

[/api/v1/org/{org}/tasks/{name}](operations/get_task/index.md)

GET

[/api/v1/org/{org}/tasks/{name}/files](operations/list_task_files/index.md)

GET

[/api/v1/org/{org}/tasks/{name}/files/{file\_path}](operations/get_task_file/index.md)

GET

[/api/v1/org/{org}/tasks/{name}/instruction](operations/get_task_instruction/index.md)

GET

[/api/v1/org/{org}/tasks/{name}/readme](operations/get_task_readme/index.md)

GET

[/api/v1/org/{org}/tasks/{name}/versions](operations/list_task_versions/index.md)

PATCH

[/api/v1/org/{org}/tasks/{name}/visibility](operations/update_task_visibility/index.md)

GET

[/api/v1/org/{org}/tasks/{name}/{version}](operations/get_task_version/index.md)

DELETE

[/api/v1/org/{org}/tasks/{name}/{version}](operations/delete_task_version/index.md)

POST

[/api/v1/org/{org}/tools/search](operations/search/index.md)

GET

[/api/v1/tools](operations/list_tools/index.md)

GET

[/api/v1/tools/{tool\_id}](operations/get_tool/index.md)

POST

[/api/v1/org/{org}/ws](operations/create_workspace/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}](operations/get_org_workspace/index.md)

PUT

[/api/v1/org/{org}/ws/{workspace}](operations/update_workspace/index.md)

DELETE

[/api/v1/org/{org}/ws/{workspace}](operations/delete_workspace/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/storage/credentials](operations/get_storage_credentials/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/users](operations/list_workspace_users/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/users](operations/add_user_to_workspace/index.md)

PUT

[/api/v1/org/{org}/ws/{workspace}/users/{user\_id}](operations/update_workspace_user_permission/index.md)

DELETE

[/api/v1/org/{org}/ws/{workspace}/users/{user\_id}](operations/remove_workspace_user/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/activity](operations/get_workspace_activity/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/airt/assessments](operations/list_assessments/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/airt/assessments](operations/create_assessment/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/airt/assessments/{assessment\_id}](operations/get_assessment/index.md)

DELETE

[/api/v1/org/{org}/ws/{workspace}/airt/assessments/{assessment\_id}](operations/delete_assessment/index.md)

PATCH

[/api/v1/org/{org}/ws/{workspace}/airt/assessments/{assessment\_id}](operations/update_assessment/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/airt/assessments/{assessment\_id}/analytics](operations/get_analytics/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/airt/assessments/{assessment\_id}/reports](operations/list_reports/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/airt/assessments/{assessment\_id}/reports](operations/create_report/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/airt/assessments/{assessment\_id}/reports/{report\_id}](operations/get_report/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/airt/assessments/{assessment\_id}/sandbox](operations/get_assessment_sandbox/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/airt/assessments/{assessment\_id}/traces](operations/get_airt_trace_stats/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/airt/assessments/{assessment\_id}/traces/attacks](operations/get_airt_attack_spans/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/airt/assessments/{assessment\_id}/traces/trials](operations/get_airt_trial_spans/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/airt/catalog](operations/get_airt_run_catalog/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/airt/findings/{finding\_id}](operations/get_finding/index.md)

PATCH

[/api/v1/org/{org}/ws/{workspace}/airt/findings/{finding\_id}](operations/update_finding/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/airt/projects/{project}/branding/logo](operations/upload_inline_branding_logo/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/airt/projects/{project}/findings](operations/get_project_findings/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/airt/projects/{project}/findings/export](operations/export_project_findings/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/airt/projects/{project}/reports/build](operations/build_report/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/airt/projects/{project}/reports/build/{job\_id}](operations/get_build_job/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/airt/projects/{project}/reports/generate](operations/generate_project_report/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/airt/projects/{project}/reports/preflight](operations/preflight_report/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/airt/projects/{project}/summary](operations/get_project_summary/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/airt/projects/{project}/templates](operations/list_report_templates/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/airt/projects/{project}/templates](operations/create_report_template/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/airt/projects/{project}/templates/{template\_id}](operations/get_report_template/index.md)

DELETE

[/api/v1/org/{org}/ws/{workspace}/airt/projects/{project}/templates/{template\_id}](operations/delete_report_template/index.md)

PATCH

[/api/v1/org/{org}/ws/{workspace}/airt/projects/{project}/templates/{template\_id}](operations/update_report_template/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/airt/projects/{project}/templates/{template\_id}/branding/logo](operations/download_template_branding_logo/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/airt/projects/{project}/templates/{template\_id}/branding/logo](operations/upload_template_branding_logo/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/airt/runs](operations/list_airt_runs/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/airt/runs](operations/create_airt_run/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/airt/runs/{run\_id}](operations/get_airt_run/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/airt/runs/{run\_id}/cancel](operations/cancel_airt_run/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/airt/runs/{run\_id}/progress](operations/record_airt_run_progress/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/environments](operations/list_environments/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/environments](operations/create_environment/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/environments/{environment\_id}](operations/get_environment/index.md)

DELETE

[/api/v1/org/{org}/ws/{workspace}/environments/{environment\_id}](operations/delete_environment/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/environments/{environment\_id}/execute](operations/execute_in_environment/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/environments/{environment\_id}/logs](operations/get_environment_logs/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/environments/{environment\_id}/status](operations/get_environment_status/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/evaluation](operations/create_evaluation/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/evaluation/{evaluation\_id}](operations/get_evaluation_job/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/evaluation/{evaluation\_id}/analytics](operations/get_evaluation_analytics/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/evaluation/{evaluation\_id}/cancel](operations/cancel_evaluation/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/evaluation/{evaluation\_id}/events](operations/stream_evaluation_events/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/evaluation/{evaluation\_id}/items](operations/list_evaluation_items/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/evaluation/{evaluation\_id}/items/search](operations/search_evaluation_items/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/evaluation/{evaluation\_id}/items/{item\_id}](operations/get_evaluation_item/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/evaluation/{evaluation\_id}/items/{item\_id}/trajectory](operations/get_evaluation_item_trajectory/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/evaluation/{evaluation\_id}/items/{item\_id}/transcript](operations/get_evaluation_item_transcript/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/evaluation/{evaluation\_id}/retry-failed](operations/retry_failed_evaluation_items/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/evaluation/{evaluation\_id}/traces](operations/get_evaluation_trace_stats/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/evaluation/{evaluation\_id}/traces/items](operations/list_evaluation_item_traces/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/evaluation/{evaluation\_id}/trajectories](operations/download_evaluation_trajectories/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/evaluation/{evaluation\_id}/usage](operations/get_evaluation_usage/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/evaluations](operations/list_evaluation_jobs/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/exports](operations/list_export_jobs/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/exports](operations/create_export_job/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/exports/{job\_id}](operations/get_workspace_export_job_status/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/objects/resolve](operations/resolve_object_uris/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/query](operations/execute_workspace_query/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/traces](operations/list_workspace_traces/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/traces/{trace\_id}](operations/get_workspace_trace/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/traces/{trace\_id}/artifacts/{oid}](operations/get_trace_artifact/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/traces/{trace\_id}/export](operations/export_trace_parquet/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/traces/{trace\_id}/export-async](operations/export_trace_to_s3/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/traces/{trace\_id}/spans](operations/get_trace_spans_paginated/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/traces/{trace\_id}/stats](operations/get_trace_stats/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/optimization/jobs](operations/list_optimization_jobs/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/optimization/jobs](operations/create_optimization_job/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/optimization/jobs/{job\_id}](operations/get_optimization_job/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/optimization/jobs/{job\_id}/artifacts](operations/get_optimization_job_artifacts/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/optimization/jobs/{job\_id}/cancel](operations/cancel_optimization_job/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/optimization/jobs/{job\_id}/events](operations/stream_optimization_job_events/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/optimization/jobs/{job\_id}/logs](operations/list_optimization_job_logs/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/optimization/jobs/{job\_id}/progress](operations/record_optimization_job_progress/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/optimization/jobs/{job\_id}/promote](operations/promote_optimization_job/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/optimization/jobs/{job\_id}/retry](operations/retry_optimization_job/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/projects/{project}/project-memory/bulk-close](operations/bulk_close_project_memories/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/projects/{project}/project-memory/bulk-reopen](operations/bulk_reopen_project_memories/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/projects/{project}/project-memory/close](operations/close_project_memory/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/projects/{project}/project-memory/get](operations/get_project_memory/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/projects/{project}/project-memory/history](operations/get_project_memory_history/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/projects/{project}/project-memory/list](operations/list_project_memories/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/projects/{project}/project-memory/save](operations/save_project_memory/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/runtimes](operations/list_runtimes/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/runtimes](operations/create_runtime/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/runtimes/{runtime\_id}](operations/get_runtime/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/runtimes/{runtime\_id}/config](operations/get_runtime_config/index.md)

PUT

[/api/v1/org/{org}/ws/{workspace}/runtimes/{runtime\_id}/config](operations/update_runtime_config/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/runtimes/{runtime\_id}/keepalive](operations/keepalive_runtime/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/runtimes/{runtime\_id}/pause](operations/pause_runtime/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/runtimes/{runtime\_id}/reconnect](operations/reconnect_runtime/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/runtimes/{runtime\_id}/reset](operations/reset_runtime/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/runtimes/{runtime\_id}/resume](operations/resume_runtime/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/runtimes/{runtime\_id}/start](operations/start_runtime/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/runtimes/{runtime\_id}/start/stream](operations/stream_start_runtime/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/sessions](operations/list_sessions/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/sessions](operations/save_session/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/sessions/bulk-archive](operations/bulk_archive_sessions/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/sessions/bulk-delete](operations/bulk_delete_sessions/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/sessions/bulk-freeze](operations/bulk_freeze_sessions/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/sessions/bulk-share](operations/bulk_share_sessions/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/sessions/bulk-unarchive](operations/bulk_unarchive_sessions/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/sessions/facets](operations/get_session_facets/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/sessions/grouped](operations/list_grouped_sessions/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/sessions/groups](operations/list_session_groups/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/sessions/groups](operations/create_session_group/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/sessions/groups/{group\_id}](operations/get_session_group/index.md)

PATCH

[/api/v1/org/{org}/ws/{workspace}/sessions/groups/{group\_id}](operations/update_session_group/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/sessions/{session\_id}](operations/get_session/index.md)

DELETE

[/api/v1/org/{org}/ws/{workspace}/sessions/{session\_id}](operations/delete_session/index.md)

PATCH

[/api/v1/org/{org}/ws/{workspace}/sessions/{session\_id}](operations/update_session/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/sessions/{session\_id}/archive](operations/archive_session/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/sessions/{session\_id}/events](operations/get_session_with_events/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/sessions/{session\_id}/freeze](operations/freeze_session/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/sessions/{session\_id}/media](operations/get_session_media/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/sessions/{session\_id}/messages/search](operations/search_messages/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/sessions/{session\_id}/pin](operations/pin_session/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/sessions/{session\_id}/rewind](operations/rewind_transcript/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/sessions/{session\_id}/trajectory](operations/get_trajectory/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/sessions/{session\_id}/transcript](operations/get_transcript/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/sessions/{session\_id}/transcript](operations/append_transcript/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/sessions/{session\_id}/transcript/compact](operations/compact_transcript/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/sessions/{session\_id}/unarchive](operations/unarchive_session/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/sessions/{session\_id}/unpin](operations/unpin_session/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/training/jobs](operations/list_training_jobs/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/training/jobs](operations/create_training_job/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/training/jobs/{job\_id}](operations/get_training_job/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/training/jobs/{job\_id}/artifacts](operations/get_training_job_artifacts/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/training/jobs/{job\_id}/cancel](operations/cancel_training_job/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/training/jobs/{job\_id}/events](operations/stream_training_job_events/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/training/jobs/{job\_id}/logs](operations/list_training_job_logs/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/training/jobs/{job\_id}/retry](operations/retry_training_job/index.md)

GET

[/api/v1/training/catalog](operations/list_training_catalog_endpoint/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/workflows/approvals](operations/list_approvals/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/workflows/approvals/{approval\_id}/decision](operations/decide_approval/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/workflows/definitions](operations/list_definitions/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/workflows/definitions/{definition\_id}](operations/get_definition/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/workflows/definitions/{definition\_id}/items](operations/list_definition_items/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/workflows/runs](operations/list_runs/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/workflows/runs](operations/create_run/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/workflows/runs/{run\_id}](operations/get_run/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/workflows/runs/{run\_id}/cancel](operations/cancel_run/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/workflows/runs/{run\_id}/claim](operations/claim_run/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/workflows/runs/{run\_id}/facts](operations/append_facts/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/workflows/runs/{run\_id}/heartbeat](operations/heartbeat/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/workflows/runs/{run\_id}/items](operations/list_run_items/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/workflows/runs/{run\_id}/rebuild-projection](operations/rebuild_projection/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/worlds/jobs](operations/list_world_jobs/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/worlds/jobs/{job\_id}](operations/get_world_job/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/worlds/jobs/{job\_id}/cancel](operations/cancel_world_job/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/worlds/manifests](operations/list_world_manifests/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/worlds/manifests](operations/create_world_manifest/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/worlds/manifests/{manifest\_id}](operations/get_world_manifest/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/worlds/manifests/{manifest\_id}/commands](operations/list_world_manifest_commands/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/worlds/manifests/{manifest\_id}/graph/edges](operations/get_world_manifest_graph_edges/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/worlds/manifests/{manifest\_id}/graph/nodes](operations/get_world_manifest_graph_nodes/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/worlds/manifests/{manifest\_id}/graph/overview](operations/get_world_manifest_graph_overview/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/worlds/manifests/{manifest\_id}/graph/subgraph](operations/get_world_manifest_subgraph/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/worlds/manifests/{manifest\_id}/hosts/{host\_id}](operations/get_world_manifest_host/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/worlds/manifests/{manifest\_id}/hosts/{host\_id}/details](operations/get_world_manifest_host_details/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/worlds/manifests/{manifest\_id}/principals/search](operations/search_world_manifest_principals/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/worlds/manifests/{manifest\_id}/principals/{principal\_id}](operations/get_world_manifest_principal/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/worlds/manifests/{manifest\_id}/principals/{principal\_id}/details](operations/get_world_manifest_principal_details/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/worlds/manifests/{manifest\_id}/trajectories](operations/list_world_manifest_trajectories/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/worlds/trajectories](operations/list_world_trajectories/index.md)

POST

[/api/v1/org/{org}/ws/{workspace}/worlds/trajectories](operations/create_world_trajectories/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/worlds/trajectories/{trajectory\_id}](operations/get_world_trajectory/index.md)

GET

[/api/v1/org/{org}/ws/{workspace}/worlds/trajectories/{trajectory\_id}/replay](operations/get_world_trajectory_replay/index.md)

GET

[/api/v1/user](operations/get_user/index.md)

DELETE

[/api/v1/user](operations/delete_user/index.md)

HEAD

[/api/v1/user](operations/check_user/index.md)

GET

[/api/v1/user/api-keys](operations/list_api_keys/index.md)

POST

[/api/v1/user/api-keys](operations/create_api_key/index.md)

GET

[/api/v1/user/api-keys/scopes](operations/list_api_key_scope_groups/index.md)

DELETE

[/api/v1/user/api-keys/self](operations/revoke_self_api_key/index.md)

DELETE

[/api/v1/user/api-keys/{key\_id}](operations/revoke_api_key/index.md)

GET

[/api/v1/user/changelog/last-seen](operations/get_changelog_last_seen/index.md)

PUT

[/api/v1/user/changelog/last-seen](operations/update_changelog_last_seen/index.md)

GET

[/api/v1/user/check-availability](operations/check_availability/index.md)

GET

[/api/v1/user/limits](operations/get_usage_limits/index.md)

GET

[/api/v1/user/new-navigation](operations/get_new_navigation_state/index.md)

PATCH

[/api/v1/user/new-navigation](operations/update_new_navigation_state/index.md)

POST

[/api/v1/user/onboarding](operations/complete_onboarding/index.md)

GET

[/api/v1/user/organizations](operations/list_my_organizations/index.md)

GET

[/api/v1/user/preferences](operations/get_user_preferences/index.md)

PATCH

[/api/v1/user/preferences](operations/update_user_preferences/index.md)

PATCH

[/api/v1/user/profile](operations/update_profile/index.md)

POST

[/api/v1/user/username](operations/change_username/index.md)

GET

[/api/v1/user/secrets](operations/list_secrets/index.md)

POST

[/api/v1/user/secrets](operations/create_secret/index.md)

POST

[/api/v1/user/secrets/preset](operations/create_secret_from_preset/index.md)

GET

[/api/v1/user/secrets/presets](operations/get_provider_presets/index.md)

GET

[/api/v1/user/secrets/{secret\_id}](operations/get_secret/index.md)

PUT

[/api/v1/user/secrets/{secret\_id}](operations/update_secret/index.md)

DELETE

[/api/v1/user/secrets/{secret\_id}](operations/delete_secret/index.md)

GET

[/login/device](operations/device_verify_page/index.md)

<a id="authentication"></a>

## Authentication

<a id="apikeycookie"></a>

### APIKeyCookie

**Security scheme type:**  apiKey

**Cookie parameter name:**  refresh\_token

<a id="apikeyheader"></a>

### APIKeyHeader

**Security scheme type:**  apiKey

**Header parameter name:**  X-API-Key

<a id="oauth2passwordbearer"></a>

### OAuth2PasswordBearer

**Security scheme type:**  oauth2

**Flow type:**  password

**Token URL:** [/api/v1/auth/login](https://docs.dreadnode.io/api/v1/auth/login)
