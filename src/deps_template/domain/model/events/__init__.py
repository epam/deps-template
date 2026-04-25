from .document_type_deleted import *
from .field import *
from .group_created import *
from .group_deleted import *
from .organisation_created import *
from .template_created import *
from .template_deleted import *
from .version_created import *
from .version_deleted import *

__all__ = (
    version_created.__all__
    + version_deleted.__all__
    + template_created.__all__
    + template_deleted.__all__
    + group_created.__all__
    + group_deleted.__all__
    + organisation_created.__all__
    + field.__all__
    + document_type_deleted.__all__
)
