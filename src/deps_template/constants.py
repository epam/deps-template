from enum import Enum

PROJECT_NAME = "template"
DESCRIPTION = "Template service used to manage Template aggregates"
V1_PREFIX = "/v1"
BASE_API_PREFIX = "/api/template"
API_PREFIX = BASE_API_PREFIX + V1_PREFIX
SWAGGER_DOC_URL = "/docs"

TEMPLATE_AGGREGATION = "Template"
TEMPLATE_COMMANDS = "TemplateCommands"
QUEUE = "template"
COMMANDS_QUEUE = "template-commands"
TENANT_COMMANDS = "TenantCommands"
TENANT_COMMANDS_REPLIES = "TenantCommandsReplies"
DOCUMENTS_AGGREGATION = "Documents"
WORKFLOW_MANAGER_COMMANDS = "WorkflowManagerCommands"
DOCUMENT_TYPE_EXCHANGER = "DocumentType"

DEFAULT_GROUP_NAME = "Default"
GROUP_AGGREGATION = "Group"
EXTRACTOR_AGGREGATION = "Extractor"


class TemplateMatcher(str, Enum):
    FIRST_CONCURRENCE_MATCHER = "first_concurrence_matcher"
    ORDERING_MATCHER = "ordering_matcher"
