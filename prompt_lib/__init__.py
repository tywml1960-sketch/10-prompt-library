"""prompt_lib — مكتبة برومبتات محلية: خزّن، ابحث، واملأ المتغيرات."""

from .store import PromptStore, render, variables

__all__ = ["PromptStore", "render", "variables"]
__version__ = "1.0.0"
