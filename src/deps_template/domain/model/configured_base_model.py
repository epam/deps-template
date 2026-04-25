from pydantic import BaseModel, ConfigDict

__all__ = ["ConfiguredBaseModel"]


class ConfiguredBaseModel(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
        populate_by_name=True,
    )
