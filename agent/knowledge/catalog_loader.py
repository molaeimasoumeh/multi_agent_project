from pathlib import Path
from typing import Any

import yaml


PROJECT_ROOT = Path(__file__).resolve().parents[2]
KNOWLEDGE_DIR = PROJECT_ROOT / "knowledge"

KNOWLEDGE_FILES = {
    "data_catalog": "data_catalog.yaml",
    "data_dictionary": "data_dictionary.yaml",
    "business_glossary": "business_glossary.yaml",
    "business_to_technical_mapping": "business_to_technical_mapping.yaml",
    "ontology": "ontology.yaml",
    "semantic_layer": "semantic_layer.yaml",
    "verified_queries": "verified_queries.yaml",
}


class CatalogLoader:

    def __init__(self, knowledge_dir: Path = KNOWLEDGE_DIR):
        self.knowledge_dir = Path(knowledge_dir)
        self.catalog: dict[str, Any] = {}

    def load_file(self, file_name: str) -> dict[str, Any]:

        file_path = self.knowledge_dir / file_name

        if not file_path.exists():
            raise FileNotFoundError(
                f"Knowledge file not found: {file_path}"
            )

        try:
            with file_path.open("r", encoding="utf-8") as file:
                content = yaml.safe_load(file)

        except yaml.YAMLError as error:
            raise ValueError(
                f"Invalid YAML file: {file_name}"
            ) from error

        if not isinstance(content, dict):
            raise ValueError(
                f"YAML file must contain a mapping: {file_name}"
            )

        return content

    def load_all(self) -> dict[str, Any]:

        loaded_catalog = {}

        for key, file_name in KNOWLEDGE_FILES.items():

            loaded_catalog[key] = self.load_file(file_name)

        self.catalog = loaded_catalog

        return self.catalog

    def get(self, key: str) -> dict[str, Any]:

        if not self.catalog:
            raise RuntimeError(
                "Knowledge catalog has not been loaded. "
                "Call load_all() first."
            )

        if key not in self.catalog:
            raise KeyError(
                f"Unknown knowledge file: {key}"
            )

        return self.catalog[key]

    def get_all(self) -> dict[str, Any]:

        if not self.catalog:
            raise RuntimeError(
                "Knowledge catalog has not been loaded. "
                "Call load_all() first."
            )

        return self.catalog


def load_knowledge_base() -> CatalogLoader:

    loader = CatalogLoader()
    loader.load_all()

    return loader