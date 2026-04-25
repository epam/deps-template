from .create_version import *
from .delete_files import *
from .get_tenants import *
from .implement_auto_markup import *
from .perform_template_extraction import *
from .preprocess_reference_page import *

__all__ = (
    preprocess_reference_page.__all__
    + delete_files.__all__
    + perform_template_extraction.__all__
    + create_version.__all__
    + get_tenants.__all__
    + implement_auto_markup.__all__
)
