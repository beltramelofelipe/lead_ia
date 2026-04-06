import hashlib
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

import yaml


@dataclass
class PromptVersion:
    name: str
    version: str
    template: str
    model: str = "llama-3.3-70b-versatile"
    temperature: float = 0.1
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    metadata: dict = field(default_factory=dict)

    @property
    def hash(self) -> str:
        return hashlib.md5(self.template.encode()).hexdigest()[:8]


class PromptRegistry:
    def __init__(self, templates_dir: str = "src/prompts/templates"):
        self.templates_dir = Path(templates_dir)
        self.prompts: dict[str, list[PromptVersion]] = {}
        self._load_templates()

    def _load_templates(self):
        if not self.templates_dir.exists():
            return
        for file in sorted(self.templates_dir.glob("*.yaml")):
            with open(file) as f:
                data = yaml.safe_load(f)
            prompt = PromptVersion(**data)
            self.register(prompt)

    def register(self, prompt: PromptVersion):
        if prompt.name not in self.prompts:
            self.prompts[prompt.name] = []
        self.prompts[prompt.name].append(prompt)

    def get_latest(self, name: str) -> PromptVersion:
        if name not in self.prompts:
            raise KeyError(f"Prompt '{name}' not found")
        return self.prompts[name][-1]

    def get_version(self, name: str, version: str) -> PromptVersion:
        for p in self.prompts.get(name, []):
            if p.version == version:
                return p
        raise KeyError(f"Version '{version}' not found")

    def list_all(self) -> dict:
        return {
            name: [
                {"version": p.version, "hash": p.hash, "created": p.created_at}
                for p in versions
            ]
            for name, versions in self.prompts.items()
        }
