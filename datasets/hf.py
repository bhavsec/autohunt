"""HuggingFace datasets integration utilities."""

from __future__ import annotations

import importlib.util
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import datasets
    import pyarrow as pa


def require_datasets() -> None:
    """Raise ModuleNotFoundError if datasets package is not installed."""
    if importlib.util.find_spec("datasets") is None:
        raise ModuleNotFoundError(
            "The 'datasets' package is required for HuggingFace integration. "
            "It is part of the base dreadnode install, so this environment has an "
            "incomplete one — reinstall the dreadnode package from wherever you "
            "installed it."
        )


def arrow_to_hf(table: pa.Table) -> datasets.Dataset:
    """Convert PyArrow Table to HuggingFace Dataset.

    This is a zero-copy operation when possible, as HuggingFace
    datasets are backed by Arrow tables internally.

    Args:
        table: PyArrow Table to convert.

    Returns:
        HuggingFace Dataset wrapping the table.
    """
    require_datasets()
    import datasets

    return datasets.Dataset(table)


def hf_to_arrow(hf_dataset: datasets.Dataset) -> pa.Table:
    """Get the underlying PyArrow Table from a HuggingFace Dataset.

    Args:
        hf_dataset: HuggingFace Dataset to convert.

    Returns:
        The underlying PyArrow Table.
    """
    return hf_dataset.data.table


def infer_schema(hf_dataset: datasets.Dataset) -> dict[str, str]:
    """Extract schema from HuggingFace Dataset in manifest format.

    Args:
        hf_dataset: HuggingFace Dataset to extract schema from.

    Returns:
        Dictionary mapping column names to type strings.
    """
    schema = {}
    for name, feature in hf_dataset.features.items():
        schema[name] = str(feature)
    return schema


def card_metadata(hf_path: str) -> dict:
    """Best-effort HuggingFace dataset-card metadata for attribution/discovery.

    Returns a dict with any of ``license``, ``tags``, ``language``,
    ``task_categories``, ``pretty_name``, ``size_category``. Returns ``{}`` on any
    failure (offline, no card, private) so a push never breaks over missing
    metadata.
    """
    try:
        from huggingface_hub import dataset_info

        info = dataset_info(hf_path)
        card = getattr(info, "card_data", None)
        raw = (
            card.to_dict()
            if card is not None and hasattr(card, "to_dict")
            else (dict(card) if card else {})
        )
    except Exception:
        return {}

    def as_list(value: object) -> list[str] | None:
        if value is None:
            return None
        return [str(v) for v in value] if isinstance(value, list) else [str(value)]

    out: dict = {}
    license_ = raw.get("license")
    if isinstance(license_, list):
        license_ = license_[0] if license_ else None
    if license_:
        out["license"] = str(license_)
    if raw.get("tags"):
        out["tags"] = as_list(raw["tags"])
    if raw.get("language"):
        out["language"] = as_list(raw["language"])
    if raw.get("task_categories"):
        out["task_categories"] = as_list(raw["task_categories"])
    if raw.get("pretty_name"):
        out["pretty_name"] = str(raw["pretty_name"])
    size = raw.get("size_categories")
    if size:
        out["size_category"] = str(size[0] if isinstance(size, list) else size)
    return out
